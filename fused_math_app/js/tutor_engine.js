/**
 * tutor_engine.js — Column math v4.3.0 轻量推演引擎与 Trace Forest 记忆前端模块
 */
(function () {
  "use strict";

  const CM = (window.ColumnMath = window.ColumnMath || {});

  const MODES = [
    { key: "hint", label: "提示思路" },
    { key: "verify", label: "核验推导" },
    { key: "variant", label: "同源变式" }
  ];

  const MODE_LABEL_MAP = {
    hint: "提示思路",
    verify: "核验推导",
    variant: "同源变式"
  };

  const DW_STATUS_LABEL = {
    unknown: "未攻克",
    partially_known: "待巩固",
    known_well: "已攻克"
  };

  const OUTCOME_LABEL = {
    resolved: "已独立闭环",
    partial: "部分推进",
    unresolved: "尚存缺口",
    explored: "已记录"
  };

  const tutorState = {
    initialized: false,
    desktopAvailable: false,
    config: {
      base_url: "https://api.deepseek.com/v1",
      model: "deepseek-chat",
      memory_model: "",
      temperature: 0.2,
      has_api_key: false,
      api_key_masked: ""
    },
    memory: {
      version: 1,
      profile: {
        session_count: 0,
        weaknesses: [],
        pedagogical_reflections: []
      },
      traces: []
    },
    sessions: new Map(),
    activeAbort: null,
    activeStreamEntryId: null,
    streamRenderTimer: null,
    lastStreamRenderAt: 0
  };

  function normalizeMathDelimiters(rawText) {
    if (!rawText) return "";
    const codeStore = [];
    let text = String(rawText);

    // 保护反引号代码段，避免改写示例代码中的括号
    text = text.replace(/```[\s\S]*?```|`[^`\n]+`/g, function (blk) {
      const idx = codeStore.length;
      codeStore.push(blk);
      return "\u0000CODE_" + idx + "\u0000";
    });

    // 兼容部分模型输出的 \[...\] 与 \(...\) 定界符，统一归一为 $$...$$ 与 $...$
    text = text.replace(/\\\[([\s\S]*?)\\\]/g, function (_, tex) {
      return "$$" + tex + "$$";
    });
    text = text.replace(/\\\(([\s\S]*?)\\\)/g, function (_, tex) {
      const singleLine = String(tex).replace(/\r?\n+/g, " ").trim();
      return "$" + singleLine + "$";
    });

    return text.replace(/\u0000CODE_(\d+)\u0000/g, function (_, idxStr) {
      return codeStore[Number(idxStr)] || "";
    });
  }

  function resolveValidEntryId(rawCandidate) {
    if (!rawCandidate || !CM.state || !CM.state.entryIndex) return null;
    let cand = String(rawCandidate);
    let suffix = "";
    while (cand.length > 0 && !CM.state.entryIndex.has(cand)) {
      if (/[.)\],;:]$/.test(cand)) {
        suffix = cand.slice(-1) + suffix;
        cand = cand.slice(0, -1);
      } else {
        break;
      }
    }
    if (CM.state.entryIndex.has(cand)) {
      return { id: cand, suffix: suffix, item: CM.state.entryIndex.get(cand) };
    }
    return null;
  }

  function buildEntryRefButtonHtml(resolved) {
    const item = resolved.item;
    const titleHint = item ? (item.frameworkTitle || item.title || resolved.id) : resolved.id;
    return (
      '<button type="button" class="tutor-entry-ref-link" data-tutor-jump-entry="' +
      CM.utils.escapeHtml(resolved.id) +
      '" title="点击定位原文条目：' +
      CM.utils.escapeHtml(titleHint) +
      '">' +
      CM.utils.escapeHtml(resolved.id) +
      "</button>" +
      CM.utils.escapeHtml(resolved.suffix || "")
    );
  }

  function linkifyEntryIdsInHtml(htmlFragment) {
    if (!htmlFragment || !CM.state || !CM.state.entryIndex || CM.state.entryIndex.size === 0) {
      return htmlFragment || "";
    }
    const idPrefixRe = /\b((?:MA|AA|XIE|CHENG[123]|WANG)-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)/g;

    // 1. 先处理被反引号包裹的独立条目编号 <code>MA-CORE-x.x-xx</code>
    let html = String(htmlFragment).replace(/<code>((?:MA|AA|XIE|CHENG[123]|WANG)-[A-Za-z0-9.-]+)<\/code>/g, function (full, inner) {
      const resolved = resolveValidEntryId(inner);
      return resolved ? buildEntryRefButtonHtml(resolved) : full;
    });

    // 2. 再处理普通文本节点（严格跳过 .katex、<a>、<button>、<code>、<pre> 子树）
    const tokenRe = /(<[^>]+>|&(?:[a-zA-Z][a-zA-Z0-9]*|#\d+|#x[0-9a-fA-F]+);)/g;
    const parts = html.split(tokenRe);
    let katexDepth = 0;
    let skipDepth = 0;

    for (let i = 0; i < parts.length; i++) {
      const tok = parts[i];
      if (!tok) continue;
      if (i % 2 === 1) {
        if (tok.charAt(0) === "<") {
          const lower = tok.toLowerCase();
          if (/^<span\b/.test(lower)) {
            if (katexDepth > 0 || /\bkatex\b/.test(lower)) katexDepth++;
          } else if (/^<\/span\b/.test(lower)) {
            if (katexDepth > 0) katexDepth--;
          } else if (/^<(a|button|code|pre)\b/.test(lower) && !/\/>$/.test(lower)) {
            skipDepth++;
          } else if (/^<\/(a|button|code|pre)\b/.test(lower)) {
            if (skipDepth > 0) skipDepth--;
          }
        }
        continue;
      }
      if (katexDepth > 0 || skipDepth > 0) continue;
      parts[i] = tok.replace(idPrefixRe, function (match) {
        const resolved = resolveValidEntryId(match);
        return resolved ? buildEntryRefButtonHtml(resolved) : match;
      });
    }
    return parts.join("");
  }

  function renderTutorMathMarkdown(rawText) {
    return linkifyEntryIdsInHtml(CM.render.renderMathMarkdown(normalizeMathDelimiters(rawText), ""));
  }

  function renderTutorInlineMath(rawText) {
    return linkifyEntryIdsInHtml(CM.render.renderInlineMathText(normalizeMathDelimiters(rawText), ""));
  }

  function createEmptyMemory() {
    return {
      version: 1,
      profile: {
        session_count: 0,
        weaknesses: [],
        pedagogical_reflections: []
      },
      traces: []
    };
  }

  function normalizeMemoryShape(raw) {
    const src = raw && typeof raw === "object" ? (raw.memory && typeof raw.memory === "object" ? raw.memory : raw) : {};
    const profSrc = src.profile && typeof src.profile === "object" ? src.profile : {};
    const weaknesses = [];
    const seenDw = new Set();

    (Array.isArray(profSrc.weaknesses) ? profSrc.weaknesses : []).forEach(function (w) {
      if (!w || typeof w !== "object") return;
      const id = String(w.id || "").trim();
      const topic = String(w.topic || "").trim();
      const misconception = String(w.misconception || "").trim();
      if (!topic && !misconception) return;
      const status = w.status === "partially_known" || w.status === "known_well" ? w.status : "unknown";
      const subject = w.subject === "advanced_algebra" ? "advanced_algebra" : "math_analysis";
      const key = id || (subject + "|" + topic + "|" + misconception);
      if (seenDw.has(key)) return;
      seenDw.add(key);
      weaknesses.push({
        id: id || "dw_" + Math.random().toString(36).slice(2, 10),
        topic: topic || "未命名薄弱点",
        subject: subject,
        card_ids: Array.isArray(w.card_ids) ? Array.from(new Set(w.card_ids.map(String).filter(Boolean))) : [],
        status: status,
        misconception: misconception,
        evidence_trace_ids: Array.isArray(w.evidence_trace_ids) ? Array.from(new Set(w.evidence_trace_ids.map(String).filter(Boolean))) : [],
        resolved_streak: Math.max(0, Math.round(Number(w.resolved_streak) || 0)),
        updated_at: String(w.updated_at || "")
      });
    });

    const reflections = [];
    const seenDr = new Set();
    (Array.isArray(profSrc.pedagogical_reflections) ? profSrc.pedagogical_reflections : []).forEach(function (r) {
      if (!r) return;
      const content = typeof r === "string" ? r.trim() : String(r.content || r.rule || r.text || "").trim();
      if (!content) return;
      const norm = content.replace(/\s+/g, " ").toLowerCase();
      if (seenDr.has(norm)) return;
      seenDr.add(norm);
      reflections.push({
        id: typeof r === "object" && r.id ? String(r.id) : "dr_" + Math.random().toString(36).slice(2, 10),
        content: content,
        updated_at: typeof r === "object" && r.updated_at ? String(r.updated_at) : ""
      });
    });

    const traces = [];
    const seenTr = new Set();
    (Array.isArray(src.traces) ? src.traces : []).forEach(function (t) {
      if (!t || typeof t !== "object") return;
      const summary = String(t.session_summary || "").trim();
      const cardId = String(t.card_id || "").trim();
      if (!summary && !cardId) return;
      const id = String(t.id || "").trim() || "tr_" + Math.random().toString(36).slice(2, 10);
      if (seenTr.has(id)) return;
      seenTr.add(id);
      traces.push({
        id: id,
        card_id: cardId,
        subject: t.subject === "advanced_algebra" ? "advanced_algebra" : "math_analysis",
        session_summary: summary,
        key_steps: Array.isArray(t.key_steps) ? t.key_steps.map(String).filter(Boolean).slice(0, 8) : [],
        outcome: t.outcome || "explored",
        timestamp: String(t.timestamp || "")
      });
    });

    return {
      version: 1,
      profile: {
        session_count: Math.max(0, Math.round(Number(profSrc.session_count) || 0)),
        weaknesses: weaknesses,
        pedagogical_reflections: reflections.slice(-20)
      },
      traces: traces.slice(-500)
    };
  }

  function isLocalEndpointUrl(url) {
    try {
      const u = new URL(String(url || ""));
      return u.hostname === "127.0.0.1" || u.hostname === "localhost" || u.hostname === "::1";
    } catch (e) {
      return false;
    }
  }

  function getOrCreateSession(entryId) {
    if (!tutorState.sessions.has(entryId)) {
      tutorState.sessions.set(entryId, {
        mode: "hint",
        turns: [],
        draft: "",
        streaming: false,
        streamText: "",
        errorMsg: "",
        statusNote: "",
        archiving: false
      });
    }
    return tutorState.sessions.get(entryId);
  }

  function formatShortTime(isoStr) {
    if (!isoStr) return "";
    try {
      const d = new Date(isoStr);
      if (isNaN(d.getTime())) return String(isoStr).slice(0, 16);
      const pad = function (n) { return n < 10 ? "0" + n : String(n); };
      return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " + pad(d.getHours()) + ":" + pad(d.getMinutes());
    } catch (e) {
      return String(isoStr).slice(0, 16);
    }
  }

  function getSubjectOfItem(item) {
    if (!item) return CM.state.activeSubject || "math_analysis";
    if (item.subject === "advanced_algebra" || item.subject === "math_analysis") return item.subject;
    const eid = String(item.id || "");
    if (eid.indexOf("AA-") === 0 || eid.indexOf("WANG-") === 0) return "advanced_algebra";
    if (eid.indexOf("MA-") === 0 || eid.indexOf("XIE-") === 0 || eid.indexOf("CHENG") === 0) return "math_analysis";
    return CM.state.activeSubject || "math_analysis";
  }

  function getWeaknessBoostMap() {
    const map = {};
    const weaknesses = (tutorState.memory.profile && tutorState.memory.profile.weaknesses) || [];
    for (let i = 0; i < weaknesses.length; i++) {
      const w = weaknesses[i];
      if (!w) continue;
      const weight = w.status === "unknown" ? 2 : w.status === "partially_known" ? 1 : 0;
      const cids = Array.isArray(w.card_ids) ? w.card_ids : [];
      for (let j = 0; j < cids.length; j++) {
        const cid = cids[j];
        if (!cid) continue;
        const prev = map[cid] !== undefined ? map[cid] : 0;
        map[cid] = Math.max(prev, weight);
      }
    }
    return map;
  }

  function getEntryActiveWeaknesses(item) {
    if (!item) return [];
    const weaknesses = (tutorState.memory.profile && tutorState.memory.profile.weaknesses) || [];
    const subj = getSubjectOfItem(item);
    const pool = [
      item.title,
      item.topicTitle,
      item.topicStage,
      item.chapterTitle,
      item.sectionTitle,
      (item.tags || []).join(" ")
    ].join(" ").toLowerCase();

    return weaknesses.filter(function (w) {
      if (!w || w.status === "known_well") return false;
      if (Array.isArray(w.card_ids) && w.card_ids.indexOf(item.id) !== -1) return true;
      const t = String(w.topic || "").trim().toLowerCase();
      if (w.subject === subj && t.length >= 2 && pool.indexOf(t) !== -1) return true;
      return false;
    });
  }

  function notifyMemoryUpdated(opts) {
    const o = opts || {};
    CM.bumpProgressRev();
    if (CM.ui && typeof CM.ui.updateProgressUI === "function") {
      CM.ui.updateProgressUI();
    }
    if (!o.skipMainRender && CM.state.layerDepth === "desk" && CM.ui && typeof CM.ui.renderMainContent === "function") {
      CM.ui.renderMainContent();
    }
    if (!o.skipLayer4Render && CM.state.layer4Open && (CM.state.layer4Tab === "tutor" || CM.state.layer4Tab === "memory")) {
      CM.ui.renderLayer4Content();
    }
  }

  async function refreshConfigFromServer() {
    if (!tutorState.desktopAvailable) return null;
    try {
      const resp = await fetch("/api/ai/config", { cache: "no-store" });
      if (!resp.ok) return null;
      const data = await resp.json();
      if (data && data.ok) {
        tutorState.config = {
          base_url: data.base_url || "",
          model: data.model || "",
          memory_model: data.memory_model || "",
          temperature: typeof data.temperature === "number" ? data.temperature : 0.2,
          has_api_key: Boolean(data.has_api_key),
          api_key_masked: data.api_key_masked || ""
        };
      }
      return tutorState.config;
    } catch (e) {
      return null;
    }
  }

  async function refreshMemoryFromServer() {
    if (!tutorState.desktopAvailable) return null;
    try {
      const resp = await fetch("/api/memory", { cache: "no-store" });
      if (!resp.ok) return null;
      const data = await resp.json();
      if (data && data.ok) {
        tutorState.memory = normalizeMemoryShape(data);
        notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
      }
      return tutorState.memory;
    } catch (e) {
      return null;
    }
  }

  async function persistMemoryToServer() {
    if (!tutorState.desktopAvailable) return false;
    try {
      const resp = await fetch("/api/memory", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(tutorState.memory)
      });
      if (!resp.ok) return false;
      const data = await resp.json();
      if (data && data.ok) {
        tutorState.memory = normalizeMemoryShape(data);
      }
      return true;
    } catch (e) {
      return false;
    }
  }

  function extractChapterNumber(item) {
    const s = String((item && (item.chapterTitle || item.chapterSlug)) || "");
    const m = s.match(/(\d+)/);
    return m ? Number(m[1]) : null;
  }

  async function extractGraphNeighbors(item) {
    if (!item || !CM.graph || typeof CM.graph.ensureGraphLoaded !== "function") return [];
    let chains = [];
    try {
      chains = await CM.graph.ensureGraphLoaded();
    } catch (e) {
      return [];
    }
    if (!Array.isArray(chains) || !chains.length) return [];

    const subj = getSubjectOfItem(item);
    const results = [];
    const seenKeys = new Set();

    function collectEntries(node) {
      const list = [];
      ["core", "supp", "liyang"].forEach(function (bucket) {
        const arr = Array.isArray(node[bucket]) ? node[bucket] : [];
        for (let i = 0; i < arr.length; i++) {
          if (arr[i] && arr[i].id && arr[i].id !== item.id) {
            list.push({ id: arr[i].id, title: arr[i].title || "", type: arr[i].type || "" });
          }
        }
      });
      return list.slice(0, 3);
    }

    function pushNeighbor(chainTitle, direction, node, edgeLabel) {
      if (!node || results.length >= 12) return;
      const k = direction + "|" + node.id;
      if (seenKeys.has(k)) return;
      seenKeys.add(k);
      results.push({
        chain_title: chainTitle || "",
        direction: direction,
        node_label: node.label || "",
        edge_label: edgeLabel || "",
        entries: collectEntries(node)
      });
    }

    // 1. 精确命中节点（该条目位于节点的 core/supp/liyang 中）
    for (let ci = 0; ci < chains.length; ci++) {
      const chain = chains[ci];
      const nodeMap = {};
      (chain.nodes || []).forEach(function (n) { nodeMap[n.id] = n; });
      const matchedNodes = (chain.nodes || []).filter(function (n) {
        return ["core", "supp", "liyang"].some(function (bk) {
          return Array.isArray(n[bk]) && n[bk].some(function (ref) { return ref && ref.id === item.id; });
        });
      });

      matchedNodes.forEach(function (mn) {
        pushNeighbor(chain.title, "same_node", mn, "本条目所在逻辑节点");
        const oneHopIds = [];
        (chain.edges || []).forEach(function (edge) {
          if (edge.from === mn.id && nodeMap[edge.to]) {
            const dir = edge.type === "equiv" ? "equivalent" : "dependent";
            pushNeighbor(chain.title, dir, nodeMap[edge.to], edge.label || "");
            oneHopIds.push({ id: edge.to, dir: dir });
          } else if (edge.to === mn.id && nodeMap[edge.from]) {
            const dir = edge.type === "equiv" ? "equivalent" : "prerequisite";
            pushNeighbor(chain.title, dir, nodeMap[edge.from], edge.label || "");
            oneHopIds.push({ id: edge.from, dir: dir });
          }
        });

        // 2 跳补充（上限内）
        if (results.length < 8) {
          oneHopIds.forEach(function (hop) {
            (chain.edges || []).forEach(function (edge) {
              if (hop.dir === "prerequisite" && edge.to === hop.id && nodeMap[edge.from] && edge.from !== mn.id) {
                pushNeighbor(chain.title, "prerequisite", nodeMap[edge.from], edge.label || "");
              } else if (hop.dir === "dependent" && edge.from === hop.id && nodeMap[edge.to] && edge.to !== mn.id) {
                pushNeighbor(chain.title, "dependent", nodeMap[edge.to], edge.label || "");
              }
            });
          });
        }
      });
    }

    // 2. 若为习题或未直接挂入图谱节点，按章节与专题关键词匹配同科逻辑节点
    if (results.length === 0) {
      const chapNum = extractChapterNumber(item);
      const topicPool = String((item.topicTitle || "") + " " + (item.sectionTitle || "") + " " + (item.title || "")).toLowerCase();
      chains
        .filter(function (c) { return c.subject === subj; })
        .forEach(function (chain) {
          (chain.nodes || []).forEach(function (n) {
            if (results.length >= 6) return;
            const chapHit = chapNum != null && Array.isArray(n.chapters) && n.chapters.indexOf(chapNum) !== -1;
            const lbl = String(n.label || "").toLowerCase();
            const labelHit = lbl.length >= 2 && topicPool.indexOf(lbl.replace(/定理|原理|准则/g, "").trim()) !== -1;
            if (chapHit || labelHit) {
              pushNeighbor(chain.title, "related", n, labelHit ? "同专题关联" : "同章节逻辑链");
            }
          });
        });
    }

    return results;
  }

  function renderMarginaliaItemsHtml(session, item) {
    const traces = (tutorState.memory.traces || []).filter(function (t) {
      return t.card_id === item.id;
    });
    const historyHtml = traces.length > 0
      ? '<details class="tutor-history-fold">' +
        "<summary>本条目历史推演记录（" + traces.length + " 轮）</summary>" +
        '<div class="tutor-history-list">' +
        traces.slice(-5).reverse().map(function (t) {
          return (
            '<div class="tutor-history-item">' +
            '<div class="tutor-history-meta">' +
            CM.utils.escapeHtml(formatShortTime(t.timestamp)) +
            " · " +
            CM.utils.escapeHtml(OUTCOME_LABEL[t.outcome] || t.outcome) +
            "</div>" +
            '<div class="tutor-history-summary">' +
            renderTutorInlineMath(t.session_summary) +
            "</div>" +
            "</div>"
          );
        }).join("") +
        "</div></details>"
      : "";

    if (!session.turns.length && !session.streaming && !session.errorMsg) {
      return (
        historyHtml +
        '<div class="tutor-stream-empty">' +
        "写下你的思路片段、构造尝试或待核验推导步骤；" +
        (session.mode === "hint"
          ? "「提示思路」仅给方向与微问题，不剧透完整解答。"
          : session.mode === "verify"
            ? "「核验推导」将逐行审查逻辑成立性与前提边界。"
            : "「同源变式」可结合当前薄弱点构造变式训练。") +
        "</div>"
      );
    }

    const turnsHtml = session.turns.map(function (turn) {
      const isUser = turn.role === "user";
      const roleTitle = isUser ? "推导草稿" : "推演批注";
      const modeTag = turn.mode && MODE_LABEL_MAP[turn.mode] ? " · " + MODE_LABEL_MAP[turn.mode] : "";
      return (
        '<div class="tutor-marginalia-item ' + (isUser ? "is-user" : "is-assistant") + '">' +
        '<div class="tutor-marginalia-label">' +
        CM.utils.escapeHtml(roleTitle + modeTag) +
        "</div>" +
        '<div class="tutor-marginalia-prose math-prose">' +
        renderTutorMathMarkdown(turn.content) +
        "</div>" +
        "</div>"
      );
    }).join("");

    const streamingHtml = session.streaming
      ? '<div class="tutor-marginalia-item is-assistant is-streaming">' +
        '<div class="tutor-marginalia-label">推演批注 · 推演中…</div>' +
        '<div class="tutor-marginalia-prose math-prose" id="tutorStreamingProse">' +
        (session.streamText
          ? renderTutorMathMarkdown(session.streamText)
          : '<span class="tutor-muted-line">正在整理数学结构…</span>') +
        "</div></div>"
      : "";

    const errorHtml = session.errorMsg
      ? '<div class="tutor-error-note">' + CM.utils.escapeHtml(session.errorMsg) + "</div>"
      : "";

    return historyHtml + turnsHtml + streamingHtml + errorHtml;
  }

  function updateStreamNodeInPlace(entryId) {
    if (CM.state.layer4EntryId !== entryId || CM.state.layer4Tab !== "tutor") return;
    const session = getOrCreateSession(entryId);
    const proseEl = document.getElementById("tutorStreamingProse");
    if (!proseEl) return;
    proseEl.innerHTML = session.streamText
      ? renderTutorMathMarkdown(session.streamText)
      : '<span class="tutor-muted-line">正在整理数学结构…</span>';
    const streamBox = document.getElementById("tutorMarginaliaStream");
    if (streamBox) {
      const distFromBottom = streamBox.scrollHeight - streamBox.scrollTop - streamBox.clientHeight;
      if (distFromBottom < 120) {
        streamBox.scrollTop = streamBox.scrollHeight;
      }
    }
  }

  function scheduleStreamRender(entryId, immediate) {
    const now = Date.now();
    if (immediate || now - tutorState.lastStreamRenderAt >= 150) {
      if (tutorState.streamRenderTimer) {
        clearTimeout(tutorState.streamRenderTimer);
        tutorState.streamRenderTimer = null;
      }
      tutorState.lastStreamRenderAt = now;
      updateStreamNodeInPlace(entryId);
      return;
    }
    if (!tutorState.streamRenderTimer) {
      const waitMs = Math.max(20, 150 - (now - tutorState.lastStreamRenderAt));
      tutorState.streamRenderTimer = setTimeout(function () {
        tutorState.streamRenderTimer = null;
        tutorState.lastStreamRenderAt = Date.now();
        updateStreamNodeInPlace(entryId);
      }, waitMs);
    }
  }

  function stopStreaming() {
    if (tutorState.activeAbort) {
      try { tutorState.activeAbort.abort(); } catch (e) {}
      tutorState.activeAbort = null;
    }
  }

  async function submitTutorTurn(entryId) {
    if (!tutorState.desktopAvailable) return;
    const item = CM.state.entryIndex.get(entryId);
    if (!item) return;

    const session = getOrCreateSession(entryId);
    if (session.streaming) {
      stopStreaming();
      return;
    }

    const inputEl = document.getElementById("tutorDraftInput");
    const rawDraft = inputEl ? inputEl.value : session.draft;
    let userText = String(rawDraft || "").trim();

    if (!userText && session.mode === "hint") {
      userText = "请在不给出完整解答的前提下，提示本题的关键构造方向与下一步思考切入点。";
    } else if (!userText && session.mode === "variant") {
      userText = "请结合当前条目与我的待巩固薄弱点，构造一道同源变式题供演草练习。";
    }
    if (!userText) {
      CM.utils.showToast("请先输入推导草稿或待核验步骤");
      if (inputEl) inputEl.focus();
      return;
    }

    stopStreaming();
    session.errorMsg = "";
    session.statusNote = "";
    session.turns.push({ role: "user", content: userText, mode: session.mode });
    session.draft = "";
    if (inputEl) inputEl.value = "";
    session.streaming = true;
    session.streamText = "";
    tutorState.activeStreamEntryId = entryId;

    const bodyEl = document.getElementById("layer4Body");
    const titleEl = document.getElementById("layer4Title");
    if (bodyEl && CM.state.layer4Tab === "tutor" && CM.state.layer4EntryId === entryId) {
      renderTutorTab(bodyEl, titleEl);
    }

    const controller = new AbortController();
    tutorState.activeAbort = controller;

    try {
      const neighbors = await extractGraphNeighbors(item);
      const entryPayload = {
        id: item.id,
        subject: getSubjectOfItem(item),
        title: item.frameworkTitle || item.title || "",
        type: item.type || "",
        difficulty: item.difficulty || "",
        chapterTitle: item.chapterTitle || "",
        sectionTitle: item.sectionTitle || "",
        topicTitle: item.topicTitle || "",
        topicStage: item.topicStage || "",
        tags: Array.isArray(item.tags) ? item.tags : [],
        primary: item.primary || "",
        secondary: item.secondary || ""
      };

      const resp = await fetch("/api/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          mode: session.mode,
          entry: entryPayload,
          graph_neighbors: neighbors,
          messages: session.turns.map(function (t) {
            return { role: t.role, content: t.content };
          })
        })
      });

      if (!resp.ok) {
        let errText = "推演请求失败 (HTTP " + resp.status + ")";
        try {
          const errJson = await resp.json();
          if (errJson && errJson.error) errText = String(errJson.error);
        } catch (e2) {}
        throw new Error(errText);
      }

      if (!resp.body || typeof resp.body.getReader !== "function") {
        throw new Error("当前浏览器不支持流式响应读取");
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let lineBuf = "";

      while (true) {
        const chunk = await reader.read();
        if (chunk.done) break;
        lineBuf += decoder.decode(chunk.value, { stream: true });
        const lines = lineBuf.split("\n");
        lineBuf = lines.pop() || "";

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i].replace(/\r$/, "").trim();
          if (!line || line.indexOf("data:") !== 0) continue;
          const payloadStr = line.slice(5).trim();
          if (!payloadStr || payloadStr === "[DONE]") continue;
          try {
            const parsed = JSON.parse(payloadStr);
            if (parsed.error) {
              const msg = typeof parsed.error === "object" ? (parsed.error.message || JSON.stringify(parsed.error)) : String(parsed.error);
              throw new Error(msg);
            }
            const choice = Array.isArray(parsed.choices) ? parsed.choices[0] : null;
            const delta = choice && (choice.delta || choice.message);
            if (delta && typeof delta.content === "string" && delta.content.length > 0) {
              session.streamText += delta.content;
              scheduleStreamRender(entryId, false);
            }
          } catch (parseErr) {
            if (parseErr && parseErr.message && parseErr.name !== "SyntaxError") {
              throw parseErr;
            }
          }
        }
      }

      scheduleStreamRender(entryId, true);
      if (session.streamText.trim()) {
        session.turns.push({ role: "assistant", content: session.streamText.trim(), mode: session.mode });
      } else {
        session.errorMsg = "上游接口未返回有效文本内容。";
      }
    } catch (err) {
      if (err && err.name === "AbortError") {
        if (session.streamText.trim()) {
          session.turns.push({ role: "assistant", content: session.streamText.trim() + "\n\n（已手动停止推演）", mode: session.mode });
        }
      } else {
        if (session.streamText.trim()) {
          session.turns.push({ role: "assistant", content: session.streamText.trim(), mode: session.mode });
        }
        session.errorMsg = err && err.message ? err.message : "推演连接失败";
      }
    } finally {
      if (tutorState.streamRenderTimer) {
        clearTimeout(tutorState.streamRenderTimer);
        tutorState.streamRenderTimer = null;
      }
      session.streaming = false;
      session.streamText = "";
      if (tutorState.activeAbort === controller) {
        tutorState.activeAbort = null;
      }
      if (tutorState.activeStreamEntryId === entryId) {
        tutorState.activeStreamEntryId = null;
      }
      if (CM.state.layer4Open && CM.state.layer4Tab === "tutor" && CM.state.layer4EntryId === entryId) {
        const bEl = document.getElementById("layer4Body");
        const tEl = document.getElementById("layer4Title");
        if (bEl) renderTutorTab(bEl, tEl);
      }
    }
  }

  async function distillSessionToMemory(entryId) {
    if (!tutorState.desktopAvailable) return;
    const item = CM.state.entryIndex.get(entryId);
    if (!item) return;
    const session = getOrCreateSession(entryId);
    if (session.streaming || session.archiving) return;
    if (!session.turns.length) {
      CM.utils.showToast("当前暂无可归档的推演记录");
      return;
    }

    session.archiving = true;
    session.errorMsg = "";
    session.statusNote = "归档中…";
    refreshTutorViewIfActive(entryId);

    try {
      const resp = await fetch("/api/memory/distill", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode: session.mode,
          entry: {
            id: item.id,
            subject: getSubjectOfItem(item),
            title: item.frameworkTitle || item.title || "",
            chapterTitle: item.chapterTitle || "",
            sectionTitle: item.sectionTitle || "",
            topicTitle: item.topicTitle || ""
          },
          messages: session.turns.map(function (t) {
            return { role: t.role, content: t.content };
          })
        })
      });
      const data = await resp.json();
      if (!resp.ok || !data || !data.ok) {
        throw new Error((data && data.error) || "归档失败");
      }
      if (data.memory) {
        tutorState.memory = normalizeMemoryShape(data.memory);
      }
      session.statusNote = "已归档至错因档案。";
      notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
      CM.utils.showToast("已归档至错因档案。");
    } catch (err) {
      session.statusNote = "";
      session.errorMsg = err && err.message ? err.message : "归档至错因档案失败";
    } finally {
      session.archiving = false;
      refreshTutorViewIfActive(entryId);
    }
  }

  function refreshTutorViewIfActive(entryId) {
    if (CM.state.layer4Open && CM.state.layer4Tab === "tutor" && CM.state.layer4EntryId === entryId) {
      const bEl = document.getElementById("layer4Body");
      const tEl = document.getElementById("layer4Title");
      if (bEl) renderTutorTab(bEl, tEl);
    }
  }

  function renderTutorTab(bodyEl, titleEl) {
    if (!bodyEl) return;

    if (!tutorState.desktopAvailable) {
      if (titleEl) titleEl.textContent = "演草推敲";
      bodyEl.innerHTML =
        '<div class="tutor-readonly-box">' +
        '<div class="tutor-sec-kicker">OFFLINE READ-ONLY</div>' +
        '<p class="tutor-readonly-text">当前以纯静态离线文件（file://）打开。演草推敲与接口调用需通过本地桌面启动器（<code>launcher.py</code>）运行；原有知识库阅读、证明对照、个人笔记与 SRS 复盘均保持离线可用。</p>' +
        "</div>";
      return;
    }

    const item = CM.state.layer4EntryId ? CM.state.entryIndex.get(CM.state.layer4EntryId) : null;
    if (!item) {
      if (titleEl) titleEl.textContent = "演草推敲";
      bodyEl.innerHTML =
        '<div class="layer4-empty">' +
        '<div class="layer4-empty-code">STANDBY // DRAFT BENCH</div>' +
        "<p>在 Layer 03 选中任意条目并打开 <code>◫ 侧窗</code> 后，即可在此针对该定理或习题进行推导草稿演练与批注。</p>" +
        "</div>";
      return;
    }

    const displayTitle = CM.state.appMode === "framework" ? (item.frameworkTitle || item.title) : item.title;
    if (titleEl) titleEl.innerHTML = CM.render.renderInlineMathText(displayTitle || "演草推敲", "");

    const session = getOrCreateSession(item.id);
    const activeDws = getEntryActiveWeaknesses(item);
    const needsConfig = !tutorState.config.has_api_key && !isLocalEndpointUrl(tutorState.config.base_url);

    const dwSummaryHtml =
      '<span class="tutor-dw-summary">' +
      '<span class="tutor-dot ' + (activeDws.length > 0 ? "is-review" : "is-idle") + '"></span>' +
      (activeDws.length > 0 ? "关联薄弱点 " + activeDws.length + " 项" : "暂无关联薄弱点") +
      "</span>";

    const modeSegHtml =
      '<div class="tutor-mode-seg" role="tablist" aria-label="推演模式">' +
      MODES.map(function (m) {
        const active = session.mode === m.key;
        return (
          '<button type="button" class="tutor-mode-btn' + (active ? " is-active" : "") + '" data-tutor-mode="' +
          CM.utils.escapeHtml(m.key) + '"' + (session.streaming ? " disabled" : "") + ">" +
          CM.utils.escapeHtml(m.label) +
          "</button>"
        );
      }).join("") +
      "</div>";

    const configNoticeHtml = needsConfig
      ? '<div class="tutor-config-banner">' +
        '<span>尚未配置推演接口密钥，</span>' +
        '<button type="button" class="tutor-inline-link" data-tutor-action="open-config">打开推演接口配置</button>' +
        "</div>"
      : "";

    const statusLine = session.streaming
      ? "推演中…"
      : session.archiving
        ? "归档中…"
        : session.statusNote || "";

    bodyEl.innerHTML =
      '<div class="tutor-panel-root" data-tutor-entry="' + CM.utils.escapeHtml(item.id) + '">' +
      '<div class="tutor-entry-header">' +
      '<div class="tutor-entry-id-row">' +
      '<span class="tutor-entry-id">' + CM.utils.escapeHtml(item.id) + "</span>" +
      dwSummaryHtml +
      "</div>" +
      '<div class="tutor-entry-title">' + CM.render.renderInlineMathText(displayTitle, "") + "</div>" +
      "</div>" +
      configNoticeHtml +
      modeSegHtml +
      '<div class="tutor-marginalia-stream" id="tutorMarginaliaStream">' +
      renderMarginaliaItemsHtml(session, item) +
      "</div>" +
      '<div class="tutor-composer">' +
      (statusLine ? '<div class="tutor-status-line">' + CM.utils.escapeHtml(statusLine) + "</div>" : "") +
      '<textarea id="tutorDraftInput" class="tutor-draft-input" placeholder="输入推导草稿、卡点或追问（Ctrl+Enter 提交）..."' +
      (session.archiving ? " disabled" : "") + ">" +
      CM.utils.escapeHtml(session.draft) +
      "</textarea>" +
      '<div class="tutor-composer-actions">' +
      '<button type="button" class="tutor-btn" data-tutor-action="distill"' +
      (session.streaming || session.archiving || !session.turns.length ? " disabled" : "") +
      ">归档至错因档案</button>" +
      '<div class="tutor-composer-right">' +
      '<button type="button" class="tutor-btn" data-tutor-action="clear"' +
      (session.streaming || session.archiving ? " disabled" : "") +
      ">清空草稿</button>" +
      '<button type="button" class="tutor-btn is-primary" data-tutor-action="submit"' +
      (session.archiving ? " disabled" : "") +
      ">" + (session.streaming ? "停止" : "提交推演") + "</button>" +
      "</div>" +
      "</div>" +
      "</div>" +
      "</div>";

    const streamBox = document.getElementById("tutorMarginaliaStream");
    if (streamBox) {
      streamBox.scrollTop = streamBox.scrollHeight;
    }
  }

  function renderMemoryTab(bodyEl, titleEl) {
    if (!bodyEl) return;
    if (titleEl) titleEl.textContent = "错因档案";

    const mem = tutorState.memory;
    const prof = mem.profile || { session_count: 0, weaknesses: [], pedagogical_reflections: [] };
    const traces = Array.isArray(mem.traces) ? mem.traces : [];
    const traceMap = new Map();
    traces.forEach(function (t) { traceMap.set(t.id, t); });

    const weaknesses = (prof.weaknesses || []).slice().sort(function (a, b) {
      const rank = { unknown: 0, partially_known: 1, known_well: 2 };
      const ra = rank[a.status] !== undefined ? rank[a.status] : 1;
      const rb = rank[b.status] !== undefined ? rank[b.status] : 1;
      if (ra !== rb) return ra - rb;
      return String(b.updated_at || "").localeCompare(String(a.updated_at || ""));
    });

    const activeCnt = weaknesses.filter(function (w) { return w.status !== "known_well"; }).length;
    const resolvedCnt = weaknesses.filter(function (w) { return w.status === "known_well"; }).length;
    const drList = prof.pedagogical_reflections || [];
    const readOnlyAttr = tutorState.desktopAvailable ? "" : " disabled";

    const readonlyNotice = !tutorState.desktopAvailable
      ? '<div class="tutor-readonly-box tutor-readonly-compact">' +
        "<p class=\"tutor-readonly-text\">当前处于静态只读模式；通过本地桌面服务打开时，可编辑并自动落盘至本地档案。</p>" +
        "</div>"
      : "";

    const dwHtml = weaknesses.length
      ? weaknesses.map(function (w) {
          const isWell = w.status === "known_well";
          const dotCls = isWell ? "is-mastered" : "is-review";
          const subjText = w.subject === "advanced_algebra" ? "高等代数" : "数学分析";
          const statusText = DW_STATUS_LABEL[w.status] || "待巩固";
          const evidenceTraces = (w.evidence_trace_ids || [])
            .map(function (tid) { return traceMap.get(tid); })
            .filter(Boolean);

          const cardsHtml = (w.card_ids || []).length
            ? '<div class="memory-card-links">' +
              w.card_ids.map(function (cid) {
                return (
                  '<button type="button" class="tutor-inline-link" data-memory-jump="' +
                  CM.utils.escapeHtml(cid) + '" data-memory-subj="' + CM.utils.escapeHtml(w.subject) + '">' +
                  CM.utils.escapeHtml(cid) + "</button>"
                );
              }).join(" · ") +
              "</div>"
            : "";

          const evidenceHtml = evidenceTraces.length
            ? '<details class="tutor-evidence-details">' +
              "<summary>推演轨迹证据（" + evidenceTraces.length + " 条）</summary>" +
              '<div class="tutor-history-list">' +
              evidenceTraces.map(function (tr) {
                const stepsHtml = (tr.key_steps || []).length
                  ? '<ul class="tutor-evidence-steps">' +
                    tr.key_steps.map(function (st) {
                      return "<li>" + renderTutorInlineMath(st) + "</li>";
                    }).join("") +
                    "</ul>"
                  : "";
                return (
                  '<div class="tutor-history-item">' +
                  '<div class="tutor-history-meta">' +
                  CM.utils.escapeHtml(tr.card_id || "") + " · " +
                  CM.utils.escapeHtml(formatShortTime(tr.timestamp)) + " · " +
                  CM.utils.escapeHtml(OUTCOME_LABEL[tr.outcome] || tr.outcome) +
                  "</div>" +
                  '<div class="tutor-history-summary">' +
                  renderTutorInlineMath(tr.session_summary) +
                  "</div>" +
                  stepsHtml +
                  "</div>"
                );
              }).join("") +
              "</div></details>"
            : "";

          return (
            '<div class="memory-dw-item' + (isWell ? " is-resolved" : "") + '">' +
            '<div class="memory-dw-head">' +
            '<span class="memory-dw-title">' +
            '<span class="tutor-dot ' + dotCls + '"></span>' +
            "<span>" + renderTutorInlineMath(w.topic) + "</span>" +
            "</span>" +
            '<span class="memory-dw-meta">' +
            CM.utils.escapeHtml(subjText + " · " + statusText) +
            (w.resolved_streak > 0 ? " · 连续通过 " + w.resolved_streak : "") +
            "</span>" +
            "</div>" +
            (w.misconception
              ? '<div class="memory-dw-desc math-prose">' + renderTutorMathMarkdown(w.misconception) + "</div>"
              : "") +
            cardsHtml +
            evidenceHtml +
            '<div class="memory-item-actions">' +
            '<button type="button" class="tutor-btn" data-memory-toggle-dw="' + CM.utils.escapeHtml(w.id) + '"' + readOnlyAttr + ">" +
            (isWell ? "重开为待巩固" : "标记已攻克") +
            "</button>" +
            '<button type="button" class="tutor-btn" data-memory-del-dw="' + CM.utils.escapeHtml(w.id) + '"' + readOnlyAttr + ">移除</button>" +
            "</div>" +
            "</div>"
          );
        }).join("")
      : '<div class="tutor-stream-empty">暂无错因记录。完成「演草推敲」后点击「归档至错因档案」将自动沉淀。</div>';

    const drHtml = drList.length
      ? drList.slice().reverse().map(function (r) {
          return (
            '<div class="memory-dr-item">' +
            '<div class="memory-dr-content">' + renderTutorInlineMath(r.content) + "</div>" +
            '<button type="button" class="tutor-btn" data-memory-del-dr="' + CM.utils.escapeHtml(r.id) + '"' + readOnlyAttr + ">移除</button>" +
            "</div>"
          );
        }).join("")
      : '<div class="tutor-stream-empty">暂无教学反思记录（最多保留 20 条）。</div>';

    bodyEl.innerHTML =
      '<div class="memory-panel-root">' +
      readonlyNotice +
      '<div class="memory-stats-strip">' +
      "<span>归档推演 <strong>" + (prof.session_count || 0) + "</strong> 轮</span>" +
      "<span>待巩固 <strong>" + activeCnt + "</strong></span>" +
      "<span>已攻克 <strong>" + resolvedCnt + "</strong></span>" +
      "<span>轨迹 <strong>" + traces.length + "</strong> / 500</span>" +
      "</div>" +
      '<div class="memory-section">' +
      '<div class="l4-sec-label">WEAKNESS ARCHIVE // 薄弱点清单 (Dw)</div>' +
      '<div class="memory-dw-list">' + dwHtml + "</div>" +
      "</div>" +
      '<div class="memory-section">' +
      '<div class="l4-sec-label">PEDAGOGICAL REFLECTIONS // 教学偏好反思 (Dr · ' + drList.length + '/20)</div>' +
      '<div class="memory-dr-list">' + drHtml + "</div>" +
      "</div>" +
      "</div>";
  }

  function ensureConfigModalElement() {
    let modal = document.getElementById("aiConfigModal");
    if (modal) return modal;

    modal = document.createElement("div");
    modal.id = "aiConfigModal";
    modal.className = "modal-backdrop";
    modal.setAttribute("aria-label", "推演接口配置");
    modal.innerHTML =
      '<div class="modal-dialog modal-sm tutor-config-dialog">' +
      '<div class="sao-win-head">' +
      '<span class="sao-win-tag">SYSTEM // ENDPOINT</span>' +
      '<span class="sao-win-title">推演接口配置</span>' +
      '<button type="button" class="sao-win-mini-btn" data-close-modal="aiConfigModal">关闭</button>' +
      "</div>" +
      '<div class="modal-body tutor-config-body">' +
      '<p class="setting-desc">接入 OpenAI 兼容接口（DeepSeek、OpenAI、Gemini、Kimi、Qwen 或本地 Ollama）。密钥仅存于本机 <code>user_data/ai_config.json</code>。</p>' +
      '<div id="aiConfigReadonlyWarn" class="tutor-readonly-box tutor-readonly-compact" style="display:none;">' +
      '<p class="tutor-readonly-text">当前为静态 file:// 只读打开，请使用桌面启动器后保存或测试接口。</p>' +
      "</div>" +
      '<label class="setting-field">' +
      "<span>Base URL</span>" +
      '<input type="text" id="aiCfgBaseUrl" class="setting-input" placeholder="https://api.deepseek.com/v1" autocomplete="off">' +
      "</label>" +
      '<label class="setting-field">' +
      "<span>推演模型 (Model)</span>" +
      '<input type="text" id="aiCfgModel" class="setting-input" placeholder="deepseek-chat" autocomplete="off">' +
      "</label>" +
      '<label class="setting-field">' +
      "<span>记忆归档模型（可选，留空则复用推演模型）</span>" +
      '<input type="text" id="aiCfgMemoryModel" class="setting-input" placeholder="留空复用推演模型" autocomplete="off">' +
      "</label>" +
      '<label class="setting-field">' +
      "<span>Temperature (0.0 – 2.0)</span>" +
      '<input type="number" id="aiCfgTemp" class="setting-input" min="0" max="2" step="0.1" value="0.2">' +
      "</label>" +
      '<label class="setting-field">' +
      '<span>API Key（留空保存将保留现有密钥）</span>' +
      '<input type="password" id="aiCfgApiKey" class="setting-input" placeholder="sk-..." autocomplete="new-password">' +
      "</label>" +
      '<div class="tutor-cfg-key-meta">' +
      '<span id="aiCfgKeyHint" class="tutor-cfg-hint">未保存密钥</span>' +
      '<label class="tutor-cfg-clear-check"><input type="checkbox" id="aiCfgClearKey"> 清除已存密钥</label>' +
      "</div>" +
      '<div id="aiCfgStatusMsg" class="tutor-cfg-status" style="display:none;"></div>' +
      '<div class="setting-actions">' +
      '<button type="button" class="ghost-btn" id="aiCfgTestBtn">测试连通性</button>' +
      '<button type="button" class="ghost-btn" data-close-modal="aiConfigModal">取消</button>' +
      '<button type="button" class="ghost-btn primary-text" id="aiCfgSaveBtn">保存配置</button>' +
      "</div>" +
      "</div>" +
      "</div>";

    document.body.appendChild(modal);

    modal.addEventListener("click", function (e) {
      if (e.target === modal || e.target.closest('[data-close-modal="aiConfigModal"]')) {
        modal.classList.remove("open");
      }
    });

    const testBtn = document.getElementById("aiCfgTestBtn");
    const saveBtn = document.getElementById("aiCfgSaveBtn");
    if (testBtn) testBtn.addEventListener("click", handleTestConfigClick);
    if (saveBtn) saveBtn.addEventListener("click", handleSaveConfigClick);

    return modal;
  }

  function setConfigModalStatus(msg, isError) {
    const el = document.getElementById("aiCfgStatusMsg");
    if (!el) return;
    if (!msg) {
      el.style.display = "none";
      el.textContent = "";
      return;
    }
    el.style.display = "";
    el.className = "tutor-cfg-status" + (isError ? " is-error" : "");
    el.textContent = msg;
  }

  function syncConfigModalFields() {
    const cfg = tutorState.config;
    const baseEl = document.getElementById("aiCfgBaseUrl");
    const modelEl = document.getElementById("aiCfgModel");
    const memModelEl = document.getElementById("aiCfgMemoryModel");
    const tempEl = document.getElementById("aiCfgTemp");
    const keyEl = document.getElementById("aiCfgApiKey");
    const hintEl = document.getElementById("aiCfgKeyHint");
    const clearEl = document.getElementById("aiCfgClearKey");
    const roWarn = document.getElementById("aiConfigReadonlyWarn");
    const testBtn = document.getElementById("aiCfgTestBtn");
    const saveBtn = document.getElementById("aiCfgSaveBtn");

    if (baseEl) baseEl.value = cfg.base_url || "";
    if (modelEl) modelEl.value = cfg.model || "";
    if (memModelEl) memModelEl.value = cfg.memory_model || "";
    if (tempEl) tempEl.value = String(cfg.temperature !== undefined ? cfg.temperature : 0.2);
    if (keyEl) keyEl.value = "";
    if (clearEl) clearEl.checked = false;
    if (hintEl) {
      hintEl.textContent = cfg.has_api_key
        ? "当前已存密钥：" + (cfg.api_key_masked || "已配置")
        : "当前未保存密钥";
    }
    if (roWarn) roWarn.style.display = tutorState.desktopAvailable ? "none" : "";
    if (testBtn) testBtn.disabled = !tutorState.desktopAvailable;
    if (saveBtn) saveBtn.disabled = !tutorState.desktopAvailable;
  }

  function readConfigModalPayload() {
    const baseEl = document.getElementById("aiCfgBaseUrl");
    const modelEl = document.getElementById("aiCfgModel");
    const memModelEl = document.getElementById("aiCfgMemoryModel");
    const tempEl = document.getElementById("aiCfgTemp");
    const keyEl = document.getElementById("aiCfgApiKey");
    const clearEl = document.getElementById("aiCfgClearKey");
    return {
      base_url: baseEl ? baseEl.value.trim() : "",
      model: modelEl ? modelEl.value.trim() : "",
      memory_model: memModelEl ? memModelEl.value.trim() : "",
      temperature: tempEl ? Number(tempEl.value) : 0.2,
      api_key: keyEl ? keyEl.value.trim() : "",
      clear_api_key: Boolean(clearEl && clearEl.checked)
    };
  }

  async function handleTestConfigClick() {
    if (!tutorState.desktopAvailable) return;
    const testBtn = document.getElementById("aiCfgTestBtn");
    if (testBtn) testBtn.disabled = true;
    setConfigModalStatus("正在测试连通性…", false);
    try {
      const resp = await fetch("/api/ai/test", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(readConfigModalPayload())
      });
      const data = await resp.json();
      if (!resp.ok || !data || !data.ok) {
        setConfigModalStatus((data && data.error) || "连通性测试失败", true);
      } else {
        setConfigModalStatus("连通正常 · 模型 " + (data.model || "-") + " · 耗时 " + (data.latency_ms || 0) + " ms", false);
      }
    } catch (err) {
      setConfigModalStatus("测试请求异常：" + (err && err.message ? err.message : String(err)), true);
    } finally {
      if (testBtn) testBtn.disabled = !tutorState.desktopAvailable;
    }
  }

  async function handleSaveConfigClick() {
    if (!tutorState.desktopAvailable) return;
    const saveBtn = document.getElementById("aiCfgSaveBtn");
    if (saveBtn) saveBtn.disabled = true;
    try {
      const resp = await fetch("/api/ai/config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(readConfigModalPayload())
      });
      const data = await resp.json();
      if (!resp.ok || !data || !data.ok) {
        setConfigModalStatus((data && data.error) || "保存失败", true);
        return;
      }
      tutorState.config = {
        base_url: data.base_url || "",
        model: data.model || "",
        memory_model: data.memory_model || "",
        temperature: typeof data.temperature === "number" ? data.temperature : 0.2,
        has_api_key: Boolean(data.has_api_key),
        api_key_masked: data.api_key_masked || ""
      };
      syncConfigModalFields();
      setConfigModalStatus("接口配置已保存。", false);
      CM.utils.showToast("推演接口配置已保存");
      if (CM.state.layer4Open && CM.state.layer4Tab === "tutor") {
        CM.ui.renderLayer4Content();
      }
    } catch (err) {
      setConfigModalStatus("保存异常：" + (err && err.message ? err.message : String(err)), true);
    } finally {
      if (saveBtn) saveBtn.disabled = !tutorState.desktopAvailable;
    }
  }

  async function openConfigModal() {
    const modal = ensureConfigModalElement();
    setConfigModalStatus("", false);
    if (tutorState.desktopAvailable) {
      await refreshConfigFromServer();
    }
    syncConfigModalFields();
    modal.classList.add("open");
  }

  async function jumpToCardFromMemory(cardId, subjectKey, opts) {
    if (!cardId) return;
    const o = opts || {};
    if (CM.ui && typeof CM.ui.jumpToEntryById === "function") {
      await CM.ui.jumpToEntryById(cardId, {
        subjectKey: subjectKey,
        expandProof: true,
        openLayer4Tab: o.openLayer4Tab !== undefined ? o.openLayer4Tab : "tutor",
        toastMsg: o.toastMsg
      });
      return;
    }
    if (subjectKey && subjectKey !== CM.state.activeSubject && CM.actions && typeof CM.actions.switchSubject === "function") {
      await CM.actions.switchSubject(subjectKey);
    }
  }

  function bindTutorEvents() {
    const openCfgBtn = document.getElementById("openApiSettingBtn");
    if (openCfgBtn && !openCfgBtn.dataset.tutorBound) {
      openCfgBtn.dataset.tutorBound = "1";
      openCfgBtn.addEventListener("click", function () {
        if (CM.actions && typeof CM.actions.closeAllPopovers === "function") {
          CM.actions.closeAllPopovers();
        }
        openConfigModal();
      });
    }

    const l4Body = document.getElementById("layer4Body");
    if (l4Body && !l4Body.dataset.tutorBound) {
      l4Body.dataset.tutorBound = "1";

      l4Body.addEventListener("click", async function (e) {
        const modeBtn = e.target.closest("[data-tutor-mode]");
        if (modeBtn) {
          const eid = CM.state.layer4EntryId;
          if (!eid) return;
          const session = getOrCreateSession(eid);
          if (session.streaming) return;
          session.mode = modeBtn.getAttribute("data-tutor-mode") || "hint";
          renderTutorTab(l4Body, document.getElementById("layer4Title"));
          return;
        }

        const actBtn = e.target.closest("[data-tutor-action]");
        if (actBtn) {
          const act = actBtn.getAttribute("data-tutor-action");
          const eid = CM.state.layer4EntryId;
          if (act === "open-config") {
            openConfigModal();
            return;
          }
          if (!eid) return;
          const session = getOrCreateSession(eid);
          if (act === "submit") {
            submitTutorTurn(eid);
          } else if (act === "clear") {
            if (session.streaming) return;
            session.turns = [];
            session.draft = "";
            session.errorMsg = "";
            session.statusNote = "";
            renderTutorTab(l4Body, document.getElementById("layer4Title"));
          } else if (act === "distill") {
            distillSessionToMemory(eid);
          }
          return;
        }

        const toggleDw = e.target.closest("[data-memory-toggle-dw]");
        if (toggleDw && tutorState.desktopAvailable) {
          const wid = toggleDw.getAttribute("data-memory-toggle-dw");
          const list = tutorState.memory.profile.weaknesses || [];
          const target = list.find(function (w) { return w.id === wid; });
          if (target) {
            if (target.status === "known_well") {
              target.status = "partially_known";
            } else {
              target.status = "known_well";
              target.resolved_streak = (target.resolved_streak || 0) + 1;
            }
            target.updated_at = new Date().toISOString();
            await persistMemoryToServer();
            notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
          }
          return;
        }

        const delDw = e.target.closest("[data-memory-del-dw]");
        if (delDw && tutorState.desktopAvailable) {
          const wid = delDw.getAttribute("data-memory-del-dw");
          tutorState.memory.profile.weaknesses = (tutorState.memory.profile.weaknesses || []).filter(function (w) {
            return w.id !== wid;
          });
          await persistMemoryToServer();
          notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
          return;
        }

        const delDr = e.target.closest("[data-memory-del-dr]");
        if (delDr && tutorState.desktopAvailable) {
          const rid = delDr.getAttribute("data-memory-del-dr");
          tutorState.memory.profile.pedagogical_reflections = (tutorState.memory.profile.pedagogical_reflections || []).filter(function (r) {
            return r.id !== rid;
          });
          await persistMemoryToServer();
          notifyMemoryUpdated({ skipMainRender: true, skipLayer4Render: false });
          return;
        }

        const refJumpBtn = e.target.closest("[data-tutor-jump-entry]");
        if (refJumpBtn) {
          const eid = refJumpBtn.getAttribute("data-tutor-jump-entry");
          if (eid) {
            jumpToCardFromMemory(eid, null, {
              openLayer4Tab: null,
              toastMsg: "已定位原文：" + eid + "（右侧保留当前推演）"
            });
          }
          return;
        }

        const jumpBtn = e.target.closest("[data-memory-jump]");
        if (jumpBtn) {
          jumpToCardFromMemory(
            jumpBtn.getAttribute("data-memory-jump"),
            jumpBtn.getAttribute("data-memory-subj")
          );
        }
      });

      l4Body.addEventListener("input", function (e) {
        const ta = e.target.closest("#tutorDraftInput");
        if (!ta || !CM.state.layer4EntryId) return;
        const session = getOrCreateSession(CM.state.layer4EntryId);
        session.draft = ta.value;
      });

      l4Body.addEventListener("keydown", function (e) {
        const ta = e.target.closest("#tutorDraftInput");
        if (!ta || !CM.state.layer4EntryId) return;
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
          e.preventDefault();
          submitTutorTurn(CM.state.layer4EntryId);
        }
      });
    }
  }

  function getExportMemory() {
    return normalizeMemoryShape(tutorState.memory);
  }

  async function applyImportedMemory(incomingRaw, mode) {
    if (!incomingRaw || typeof incomingRaw !== "object") return false;
    const incoming = normalizeMemoryShape(incomingRaw);
    if (mode === "replace") {
      tutorState.memory = incoming;
    } else {
      const cur = normalizeMemoryShape(tutorState.memory);
      const dwMap = new Map();
      cur.profile.weaknesses.forEach(function (w) { dwMap.set(w.id, w); });
      incoming.profile.weaknesses.forEach(function (w) {
        const prev = dwMap.get(w.id);
        if (!prev || String(w.updated_at || "") >= String(prev.updated_at || "")) {
          dwMap.set(w.id, w);
        }
      });

      const drSeen = new Set();
      const mergedDr = [];
      cur.profile.pedagogical_reflections.concat(incoming.profile.pedagogical_reflections).forEach(function (r) {
        const k = r.content.replace(/\s+/g, " ").toLowerCase();
        if (!drSeen.has(k)) {
          drSeen.add(k);
          mergedDr.push(r);
        }
      });

      const trMap = new Map();
      cur.traces.forEach(function (t) { trMap.set(t.id, t); });
      incoming.traces.forEach(function (t) { trMap.set(t.id, t); });
      const mergedTraces = Array.from(trMap.values()).sort(function (a, b) {
        return String(a.timestamp || "").localeCompare(String(b.timestamp || ""));
      }).slice(-500);

      tutorState.memory = {
        version: 1,
        profile: {
          session_count: Math.max(cur.profile.session_count || 0, incoming.profile.session_count || 0),
          weaknesses: Array.from(dwMap.values()),
          pedagogical_reflections: mergedDr.slice(-20)
        },
        traces: mergedTraces
      };
    }

    if (tutorState.desktopAvailable) {
      await persistMemoryToServer();
    }
    notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
    return true;
  }

  async function init() {
    bindTutorEvents();
    if (tutorState.initialized) return;
    tutorState.initialized = true;

    if (location.protocol !== "http:" && location.protocol !== "https:") {
      tutorState.desktopAvailable = false;
      return;
    }

    try {
      if (CM.state && CM.state.desktopServerMode) {
        tutorState.desktopAvailable = true;
      } else {
        const pingResp = await fetch("/api/ping", { cache: "no-store" });
        if (pingResp.ok) {
          const pingData = await pingResp.json();
          tutorState.desktopAvailable = Boolean(pingData && pingData.ok && pingData.mode === "desktop");
        }
      }
    } catch (e) {
      tutorState.desktopAvailable = false;
    }

    if (tutorState.desktopAvailable) {
      await Promise.all([refreshConfigFromServer(), refreshMemoryFromServer()]);
    }
  }

  CM.tutor = {
    init: init,
    renderTutorTab: renderTutorTab,
    renderMemoryTab: renderMemoryTab,
    openConfigModal: openConfigModal,
    getWeaknessBoostMap: getWeaknessBoostMap,
    getEntryActiveWeaknesses: getEntryActiveWeaknesses,
    getExportMemory: getExportMemory,
    applyImportedMemory: applyImportedMemory,
    refreshMemoryFromServer: refreshMemoryFromServer,
    isDesktopAvailable: function () { return tutorState.desktopAvailable; }
  };
})();
