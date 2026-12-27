/**
 * tutor_engine.js — Column math 亚丝娜攻略搭档 (Asuna Companion) 与 Trace Forest 记忆前端引擎
 */
(function () {
  "use strict";

  const CM = (window.ColumnMath = window.ColumnMath || {});

  const GREETING_PREF_KEY = "fused_math_asuna_greeting_v1";
  const GLOBAL_SESSION_KEY = "__global__";

  const MODE_LABEL_MAP = {
    point_out: "点破卡点",
    verify: "核验草稿",
    recap: "今日复盘",
    hint: "点破卡点",
    variant: "点破卡点"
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

  const MOOD_PORTRAIT_MAP = {
    idle: "assets/asuna/idle.png",
    focus: "assets/asuna/focus.png",
    clear: "assets/asuna/clear.png"
  };

  const MOOD_TAG_MAP = {
    idle: "STANDBY",
    focus: "THINKING",
    clear: "CLEAR"
  };

  const LOCAL_GREETING_TEMPLATES = {
    dueAndWeakness: [
      "主人回来啦。今天有 {due_count} 条到期复盘，其中「{top_weakness_topic}」还差一点就彻底稳住了，我们先从这里慢慢热身吧。",
      "主人，我帮您把 {due_count} 条到期题理好了，顺手把「{top_weakness_topic}」的细节补齐，再继续往后推就好。"
    ],
    dueOnly: [
      "主人，今天有 {due_count} 条到期复盘，刚坐下不着急，先顺着回忆一遍找找手感吧。",
      "主人，上次停在{last_subject_chapter}，我们先轻松过完这 {due_count} 条到期题，把节奏接上。"
    ],
    queueCleared: [
      "主人，今天的到期复盘已经全部清零了，可以安心接着看{last_subject_chapter}。",
      "前面的进度都很稳，主人今天按自己的节奏慢慢推进{last_subject_chapter}就好。"
    ],
    lateNight: [
      "主人，已经很晚了，把眼前这一条理顺就早点休息吧，太累的话推导容易漏符号的。",
      "夜深了，主人别太勉强自己，收完这组复盘就安心去睡，剩下的明天我再陪您看。"
    ],
    earlyMorning: [
      "早安，主人。清晨思路最清爽，先把最花心思的证明题放在第一轮慢慢看吧。"
    ]
  };

  function readGreetingEnabledPref() {
    try {
      return localStorage.getItem(GREETING_PREF_KEY) !== "0";
    } catch (e) {
      return true;
    }
  }

  function writeGreetingEnabledPref(enabled) {
    try {
      localStorage.setItem(GREETING_PREF_KEY, enabled ? "1" : "0");
    } catch (e) {}
  }

  const tutorState = {
    initialized: false,
    desktopAvailable: false,
    dockOpen: false,
    mood: "idle",
    moodResetTimer: null,
    activeEntryId: null,
    greetingText: "",
    greetingMuted: false,
    greetingEnabled: readGreetingEnabledPref(),
    greetingTriggered: false,
    unread: false,
    config: {
      base_url: "https://api.deepseek.com/v1",
      model: "deepseek-chat",
      memory_model: "",
      vision_model: "",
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
    activeStreamSessionKey: null,
    streamRenderTimer: null,
    lastStreamRenderAt: 0
  };

  /* ==========================================================================
     KaTeX 定界符归一 & 卡片编号直达 Layer 03（完整保留）
     ========================================================================== */
  function normalizeMathDelimiters(rawText) {
    if (!rawText) return "";
    const codeStore = [];
    let text = String(rawText);

    text = text.replace(/```[\s\S]*?```|`[^`\n]+`/g, function (blk) {
      const idx = codeStore.length;
      codeStore.push(blk);
      return "\u0000CODE_" + idx + "\u0000";
    });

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

    let html = String(htmlFragment).replace(/<code>((?:MA|AA|XIE|CHENG[123]|WANG)-[A-Za-z0-9.-]+)<\/code>/g, function (full, inner) {
      const resolved = resolveValidEntryId(inner);
      return resolved ? buildEntryRefButtonHtml(resolved) : full;
    });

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

  /* ==========================================================================
     Trace Forest 记忆规范化与服务端同步
     ========================================================================== */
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

  function getSessionKey(entryId) {
    return entryId || GLOBAL_SESSION_KEY;
  }

  function getOrCreateSession(entryId) {
    const key = getSessionKey(entryId);
    if (!tutorState.sessions.has(key)) {
      tutorState.sessions.set(key, {
        mode: "point_out",
        turns: [],
        draft: "",
        pendingImageDataUrl: "",
        streaming: false,
        streamText: "",
        errorMsg: "",
        statusNote: "",
        archiving: false
      });
    }
    return tutorState.sessions.get(key);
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
    if (!o.skipLayer4Render && CM.state.layer4Open && CM.state.layer4Tab === "memory") {
      CM.ui.renderLayer4Content();
    }
    if (tutorState.dockOpen) {
      renderAsunaDockBody();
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
          vision_model: data.vision_model || "",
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

  /* ==========================================================================
     SKG 前置依赖链提取
     ========================================================================== */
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

    // 优先提取 Math 2.0 条目级原子依赖边 (uses_ids / related_knowledge_ids / refutes)
    if (CM.state && CM.state.entryIndex) {
      if (item.category === "knowledge") {
        (item.uses_ids || []).slice(0, 4).forEach(function (uid) {
          const ue = CM.state.entryIndex.get(uid);
          if (ue && results.length < 12) {
            const k = "atomic_pre|" + uid;
            if (!seenKeys.has(k)) {
              seenKeys.add(k);
              results.push({
                chain_title: "原子依赖图谱",
                direction: "prerequisite",
                node_label: ue.title || uid,
                edge_label: "前置定义/引理",
                entries: [{ id: ue.id, title: ue.title || "", type: ue.type || "" }]
              });
            }
          }
        });
        const refList = (CM.state.refutersByKnowledgeId && CM.state.refutersByKnowledgeId.get(item.id)) || [];
        refList.slice(0, 2).forEach(function (rObj) {
          const k = "atomic_ref|" + rObj.entry.id;
          if (!seenKeys.has(k) && results.length < 12) {
            seenKeys.add(k);
            results.push({
              chain_title: "边界反例警示",
              direction: "dependent",
              node_label: rObj.entry.title || rObj.entry.id,
              edge_label: rObj.condition || "证伪边界",
              entries: [{ id: rObj.entry.id, title: rObj.entry.title || "", type: rObj.entry.type || "" }]
            });
          }
        });
      } else if (item.category === "problem") {
        (item.related_knowledge_ids || []).slice(0, 4).forEach(function (kid) {
          const ke = CM.state.entryIndex.get(kid);
          if (ke && results.length < 12) {
            const k = "atomic_k|" + kid;
            if (!seenKeys.has(k)) {
              seenKeys.add(k);
              results.push({
                chain_title: "破题定理依据",
                direction: "prerequisite",
                node_label: ke.title || kid,
                edge_label: "核心定理",
                entries: [{ id: ke.id, title: ke.title || "", type: ke.type || "" }]
              });
            }
          }
        });
      }
    }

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

  /* ==========================================================================
     手写草稿图片压缩（长边 <= 1600px JPEG/PNG）
     ========================================================================== */
  function compressDraftImageToDataUrl(blob, maxDim, quality) {
    const limit = maxDim || 1600;
    const q = quality || 0.86;
    return new Promise(function (resolve, reject) {
      const reader = new FileReader();
      reader.onerror = function () { reject(new Error("读取图片失败")); };
      reader.onload = function () {
        const img = new Image();
        img.onerror = function () { reject(new Error("解码图片失败")); };
        img.onload = function () {
          let w = img.naturalWidth || img.width;
          let h = img.naturalHeight || img.height;
          if (w > limit || h > limit) {
            const ratio = Math.min(limit / w, limit / h);
            w = Math.max(1, Math.round(w * ratio));
            h = Math.max(1, Math.round(h * ratio));
          }
          const canvas = document.createElement("canvas");
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#ffffff";
          ctx.fillRect(0, 0, w, h);
          ctx.drawImage(img, 0, 0, w, h);
          let outUrl = canvas.toDataURL("image/jpeg", q);
          if (!outUrl || outUrl.indexOf("data:image/jpeg") !== 0) {
            outUrl = canvas.toDataURL("image/png");
          }
          resolve(outUrl);
        };
        img.src = String(reader.result || "");
      };
      reader.readAsDataURL(blob);
    });
  }

  /* ==========================================================================
     登录问候、时段判断与 SAO 事件联动文案
     ========================================================================== */
  function getTimeSlotInfo(nowDate) {
    const d = nowDate || new Date();
    const mins = d.getHours() * 60 + d.getMinutes();
    if (mins >= 23 * 60 + 30 || mins < 5 * 60) {
      return { slot: "late_night", label: "深夜时段" };
    }
    if (mins >= 5 * 60 + 30 && mins <= 8 * 60 + 30) {
      return { slot: "early_morning", label: "清晨时段" };
    }
    if (mins < 12 * 60) return { slot: "morning", label: "上午时段" };
    if (mins < 18 * 60) return { slot: "afternoon", label: "午后时段" };
    return { slot: "evening", label: "晚间时段" };
  }

  function pickDeterministicTemplate(list, seed) {
    if (!Array.isArray(list) || !list.length) return "";
    const idx = Math.abs(Number(seed) || 0) % list.length;
    return list[idx];
  }

  function buildLearningSnapshot() {
    const now = new Date();
    const timeInfo = getTimeSlotInfo(now);
    const snap = CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
      ? CM.progression.computeProgressionSnapshot(false)
      : null;

    let lastSubjectChapter = "当前主线章节";
    const lastFloor = CM.state && CM.state.lastVisitedFloor;
    if (lastFloor && lastFloor.label) {
      lastSubjectChapter = String(lastFloor.label);
    } else if (CM.cfg && CM.cfg.SUBJECT_CONFIG && CM.state && CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject]) {
      lastSubjectChapter = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject].shortName;
    }

    const activeDws = ((tutorState.memory.profile && tutorState.memory.profile.weaknesses) || []).filter(function (w) {
      return w && w.status !== "known_well";
    });
    activeDws.sort(function (a, b) {
      const ra = a.status === "unknown" ? 0 : 1;
      const rb = b.status === "unknown" ? 0 : 1;
      if (ra !== rb) return ra - rb;
      return String(b.updated_at || "").localeCompare(String(a.updated_at || ""));
    });
    const topWeaknessTopic = activeDws.length ? String(activeDws[0].topic || "") : "";

    return {
      time_slot: timeInfo.label,
      time_slot_key: timeInfo.slot,
      streak_days: snap ? snap.streakDays : 0,
      level: snap ? snap.level : 1,
      due_count: snap ? snap.totalDueAll : 0,
      last_subject_chapter: lastSubjectChapter,
      top_weakness_topic: topWeaknessTopic
    };
  }

  function buildLocalFallbackGreeting(snapshot) {
    const s = snapshot || buildLearningSnapshot();
    const seed = new Date().getDate() + (s.due_count || 0) + (s.level || 1);
    let tpl = "";

    if (s.time_slot_key === "late_night") {
      tpl = pickDeterministicTemplate(LOCAL_GREETING_TEMPLATES.lateNight, seed);
    } else if (s.time_slot_key === "early_morning") {
      tpl = pickDeterministicTemplate(LOCAL_GREETING_TEMPLATES.earlyMorning, seed);
    } else if (s.due_count > 0 && s.top_weakness_topic) {
      tpl = pickDeterministicTemplate(LOCAL_GREETING_TEMPLATES.dueAndWeakness, seed);
    } else if (s.due_count > 0) {
      tpl = pickDeterministicTemplate(LOCAL_GREETING_TEMPLATES.dueOnly, seed);
    } else {
      tpl = pickDeterministicTemplate(LOCAL_GREETING_TEMPLATES.queueCleared, seed);
    }

    return tpl
      .replace(/\{due_count\}/g, String(s.due_count || 0))
      .replace(/\{top_weakness_topic\}/g, s.top_weakness_topic || "薄弱专题")
      .replace(/\{last_subject_chapter\}/g, s.last_subject_chapter || "当前章节");
  }

  function setMood(nextMood, autoRevertMs) {
    const valid = nextMood === "focus" || nextMood === "clear" ? nextMood : "idle";
    tutorState.mood = valid;
    if (tutorState.moodResetTimer) {
      clearTimeout(tutorState.moodResetTimer);
      tutorState.moodResetTimer = null;
    }
    syncDockHeaderVisuals();
    if (autoRevertMs && valid !== "idle") {
      tutorState.moodResetTimer = setTimeout(function () {
        tutorState.moodResetTimer = null;
        if (!tutorState.activeStreamSessionKey) {
          tutorState.mood = "idle";
          syncDockHeaderVisuals();
        }
      }, autoRevertMs);
    }
  }

  function pushCompanionNotice(text, mood) {
    if (!text) return;
    tutorState.greetingText = String(text).trim();
    tutorState.greetingMuted = false;
    if (!tutorState.dockOpen) {
      tutorState.unread = true;
    }
    if (mood) {
      setMood(mood, mood === "clear" ? 6500 : 0);
    }
    syncDockChrome();
  }

  async function triggerLoginGreeting() {
    if (tutorState.greetingTriggered) return;
    tutorState.greetingTriggered = true;
    if (!tutorState.greetingEnabled) return;

    const snapshot = buildLearningSnapshot();
    const canFetchRemote =
      tutorState.desktopAvailable &&
      (tutorState.config.has_api_key || isLocalEndpointUrl(tutorState.config.base_url));

    if (!canFetchRemote) {
      pushCompanionNotice(buildLocalFallbackGreeting(snapshot), "idle");
      return;
    }

    const controller = new AbortController();
    const timer = setTimeout(function () {
      try { controller.abort(); } catch (e) {}
    }, 1500);

    try {
      const resp = await fetch("/api/ai/greeting", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          time_slot: snapshot.time_slot,
          streak_days: snapshot.streak_days,
          level: snapshot.level,
          due_count: snapshot.due_count,
          last_subject_chapter: snapshot.last_subject_chapter,
          top_weakness_topic: snapshot.top_weakness_topic
        })
      });
      clearTimeout(timer);
      if (resp.ok) {
        const data = await resp.json();
        if (data && data.ok && data.greeting) {
          pushCompanionNotice(String(data.greeting), "idle");
          return;
        }
      }
    } catch (e) {
      clearTimeout(timer);
    }

    pushCompanionNotice(buildLocalFallbackGreeting(snapshot), "idle");
  }

  function getLevelUpSubtitle(level) {
    const lv = Math.max(1, Math.round(Number(level) || 1));
    if (lv >= 90) {
      return "LV." + lv + " 了，主人。主线已经快收官，后面我们只安稳盯住真题细节就好。";
    }
    if (lv % 10 === 0) {
      return "恭喜主人突破 LV." + lv + "。之前一点点啃下来的定理已经连成体系了，我会一直陪您往下走的。";
    }
    return "LV." + lv + " 达成，辛苦主人了。这一步走得很稳，接下来也按这个节奏慢慢推进吧。";
  }

  function onLevelUp(level) {
    pushCompanionNotice(getLevelUpSubtitle(level), "clear");
  }

  function onWeaknessResolved(topic, repeated) {
    const t = String(topic || "该知识点").trim();
    const msg = repeated
      ? "「" + t + "」终于彻底拿下了，主人真棒。之前卡住的地方已经补平，我帮您把它从高优短板里移出啦。"
      : "主人，「" + t + "」已经顺利转入已攻克了。这次把条件边界理得很透彻，下次遇到同源题一定能从容应对。";
    pushCompanionNotice(msg, "clear");
  }

  function onStreakMilestone(streakDays) {
    const d = Math.round(Number(streakDays) || 0);
    if (d === 3) {
      pushCompanionNotice("连续推进 3 天了，主人的手感正在一点点回来呢。", "clear");
    } else if (d === 7) {
      pushCompanionNotice("满一周连续打卡了。每天这样安静地推演一点，积累起来真的很了不起，主人辛苦了。", "clear");
    } else if (d === 30) {
      pushCompanionNotice("连续 30 天记录达成。主人这一个月攒下的错因档案，都是实打实的底气。", "clear");
    }
  }

  function onSrsQueueCleared() {
    pushCompanionNotice("主人，今天的到期复盘已经全部清零啦。可以点一下「今日复盘」留个小记录，然后安心休息一会儿。", "clear");
  }

  /* ==========================================================================
     聚焦条目解析 & 今日复盘上下文汇总
     ========================================================================== */
  function resolveActiveEntry() {
    const idx = CM.state && CM.state.entryIndex;
    if (!idx) return null;
    if (tutorState.activeEntryId && idx.has(tutorState.activeEntryId)) {
      return idx.get(tutorState.activeEntryId);
    }
    if (CM.state.layer4EntryId && idx.has(CM.state.layer4EntryId)) {
      return idx.get(CM.state.layer4EntryId);
    }
    if (CM.state.focusedEntryId && idx.has(CM.state.focusedEntryId)) {
      return idx.get(CM.state.focusedEntryId);
    }
    if (CM.state.layerDepth === "desk") {
      const firstCard = document.querySelector("#cardsContainer .entry-item[data-entry-id]");
      if (firstCard) {
        const cid = firstCard.getAttribute("data-entry-id");
        if (cid && idx.has(cid)) return idx.get(cid);
      }
    }
    return null;
  }

  function collectTodayRecapContext() {
    const snap = CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
      ? CM.progression.computeProgressionSnapshot(false)
      : null;
    const now = new Date();
    const startOfDay = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
    const reviewMeta = (CM.state.userProgress && CM.state.userProgress.reviewMeta) || {};
    const statusMap = (CM.state.userProgress && CM.state.userProgress.status) || {};
    const todayEntries = [];

    Object.keys(reviewMeta).forEach(function (eid) {
      const meta = reviewMeta[eid];
      if (!meta || (meta.lastReviewedAt || 0) < startOfDay) return;
      const item = CM.state.entryIndex && CM.state.entryIndex.get(eid);
      todayEntries.push({
        id: eid,
        title: item ? (item.frameworkTitle || item.title || eid) : eid,
        status: statusMap[eid] === "mastered" ? "已掌握" : "待复盘"
      });
    });

    return {
      streak_days: snap ? snap.streakDays : 0,
      level: snap ? snap.level : 1,
      due_count: snap ? snap.totalDueAll : 0,
      today_entries: todayEntries.slice(0, 12)
    };
  }

  /* ==========================================================================
     右下角可折叠 SAO 悬浮搭档窗 (#asunaDock) 渲染与交互
     ========================================================================== */
  function attachSafeImageHandlers(imgEl) {
    if (!imgEl || imgEl.dataset.safeBound) return;
    imgEl.dataset.safeBound = "1";
    imgEl.addEventListener("error", function () {
      imgEl.classList.add("is-missing");
    });
    imgEl.addEventListener("load", function () {
      if (imgEl.naturalWidth > 0) {
        imgEl.classList.remove("is-missing");
      } else {
        imgEl.classList.add("is-missing");
      }
    });
  }

  function ensureAsunaDockElement() {
    let dock = document.getElementById("asunaDock");
    if (dock) return dock;

    dock = document.createElement("aside");
    dock.id = "asunaDock";
    dock.className = "asuna-dock";
    dock.setAttribute("aria-label", "亚丝娜攻略搭档");
    dock.innerHTML =
      '<button type="button" class="asuna-dock-tab" id="asunaDockToggleBtn" title="展开亚丝娜攻略搭档">' +
      '<img id="asunaTabAvatar" class="asuna-tab-avatar is-missing" src="assets/asuna/idle.png" alt="">' +
      '<span class="asuna-tab-label">PARTNER // ASUNA</span>' +
      '<span class="asuna-tab-dot" id="asunaTabUnreadDot" aria-hidden="true"></span>' +
      "</button>" +
      '<section class="asuna-dock-panel" id="asunaDockPanel" aria-hidden="true">' +
      '<div class="asuna-head">' +
      '<div class="asuna-head-left">' +
      '<img id="asunaHeadPortrait" class="asuna-head-portrait is-missing" src="assets/asuna/idle.png" alt="">' +
      '<div class="asuna-head-meta">' +
      '<div class="asuna-head-title-row">' +
      '<span class="asuna-head-title">PARTNER // ASUNA</span>' +
      '<span class="asuna-head-mood" id="asunaHeadMood">STANDBY</span>' +
      "</div>" +
      '<div class="asuna-head-entry" id="asunaHeadEntry">待命 · 未锁定条目</div>' +
      "</div>" +
      "</div>" +
      '<div class="asuna-head-actions">' +
      '<button type="button" class="sao-win-mini-btn" id="asunaDockHideBtn">HIDE</button>' +
      "</div>" +
      "</div>" +
      '<div class="asuna-greeting-bar is-hidden" id="asunaGreetingBar">' +
      '<span class="asuna-greeting-text" id="asunaGreetingText"></span>' +
      '<button type="button" class="asuna-greeting-mute" id="asunaGreetingMuteBtn" title="隐藏问候条">静音</button>' +
      "</div>" +
      '<div class="asuna-quick-bar" role="toolbar" aria-label="快捷攻略动作">' +
      '<button type="button" class="asuna-quick-btn" data-asuna-quick="point_out">点破卡点</button>' +
      '<button type="button" class="asuna-quick-btn" data-asuna-quick="verify">核验草稿</button>' +
      '<button type="button" class="asuna-quick-btn" data-asuna-quick="recap">今日复盘</button>' +
      "</div>" +
      '<div id="asunaConfigBannerSlot"></div>' +
      '<div class="tutor-marginalia-stream" id="asunaMarginaliaStream"></div>' +
      '<div class="asuna-composer" id="asunaComposerSlot"></div>' +
      "</section>";

    document.body.appendChild(dock);

    attachSafeImageHandlers(document.getElementById("asunaTabAvatar"));
    attachSafeImageHandlers(document.getElementById("asunaHeadPortrait"));

    bindAsunaDockEvents(dock);
    return dock;
  }

  function syncDockHeaderVisuals() {
    const portrait = document.getElementById("asunaHeadPortrait");
    const moodEl = document.getElementById("asunaHeadMood");
    const targetSrc = MOOD_PORTRAIT_MAP[tutorState.mood] || MOOD_PORTRAIT_MAP.idle;
    if (portrait && portrait.getAttribute("src") !== targetSrc) {
      portrait.classList.add("is-missing");
      portrait.setAttribute("src", targetSrc);
    }
    if (moodEl) {
      moodEl.textContent = MOOD_TAG_MAP[tutorState.mood] || "STANDBY";
    }
  }

  function syncDockChrome() {
    const dock = ensureAsunaDockElement();
    dock.classList.toggle("is-open", tutorState.dockOpen);
    const panel = document.getElementById("asunaDockPanel");
    if (panel) panel.setAttribute("aria-hidden", tutorState.dockOpen ? "false" : "true");

    const dot = document.getElementById("asunaTabUnreadDot");
    if (dot) dot.classList.toggle("is-unread", Boolean(tutorState.unread && !tutorState.dockOpen));

    const gBar = document.getElementById("asunaGreetingBar");
    const gText = document.getElementById("asunaGreetingText");
    const showGreeting = Boolean(tutorState.greetingText && !tutorState.greetingMuted);
    if (gBar) gBar.classList.toggle("is-hidden", !showGreeting);
    if (gText) gText.textContent = tutorState.greetingText || "";

    const entryEl = document.getElementById("asunaHeadEntry");
    const item = resolveActiveEntry();
    if (entryEl) {
      if (item) {
        const title = CM.state.appMode === "framework" ? (item.frameworkTitle || item.title) : item.title;
        entryEl.textContent = item.id + " · " + String(title || "").replace(/\$+/g, "");
        entryEl.title = entryEl.textContent;
      } else {
        entryEl.textContent = "全局伴学 · 可直接发起今日复盘";
        entryEl.title = entryEl.textContent;
      }
    }

    syncDockHeaderVisuals();
  }

  function renderMarginaliaItemsHtml(session, item) {
    const traces = item
      ? (tutorState.memory.traces || []).filter(function (t) { return t.card_id === item.id; })
      : [];
    const historyHtml = traces.length > 0
      ? '<details class="tutor-history-fold">' +
        "<summary>本条目历史轨迹（" + traces.length + " 轮）</summary>" +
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
        (tutorState.desktopAvailable
          ? "点击上方「点破卡点」「核验草稿」或「今日复盘」即可直接开始，也支持 Ctrl+V 粘贴手写草稿图。"
          : "当前为离线只读打开，本地问候与错因档案可正常浏览；通过桌面启动器运行后即可发起实时推演与手写草稿核验。") +
        "</div>"
      );
    }

    const turnsHtml = session.turns.map(function (turn) {
      const isUser = turn.role === "user";
      const roleTitle = isUser ? "主人" : "亚丝娜";
      const modeTag = turn.mode && MODE_LABEL_MAP[turn.mode] ? " · " + MODE_LABEL_MAP[turn.mode] : "";
      const imgHtml = turn.imageDataUrl
        ? '<img class="asuna-turn-thumb" src="' + CM.utils.escapeHtml(turn.imageDataUrl) + '" data-lightbox-src="' + CM.utils.escapeHtml(turn.imageDataUrl) + '" alt="手写草稿">'
        : "";
      return (
        '<div class="tutor-marginalia-item ' + (isUser ? "is-user" : "is-assistant") + '">' +
        '<div class="tutor-marginalia-label">' +
        CM.utils.escapeHtml(roleTitle + modeTag) +
        "</div>" +
        '<div class="tutor-marginalia-prose math-prose">' +
        renderTutorMathMarkdown(turn.content) +
        imgHtml +
        "</div>" +
        "</div>"
      );
    }).join("");

    const streamingHtml = session.streaming
      ? '<div class="tutor-marginalia-item is-assistant is-streaming">' +
        '<div class="tutor-marginalia-label">亚丝娜 · 推演中…</div>' +
        '<div class="tutor-marginalia-prose math-prose" id="asunaStreamingProse">' +
        (session.streamText
          ? renderTutorMathMarkdown(session.streamText)
          : '<span class="tutor-muted-line">正在梳理推导思路…</span>') +
        "</div></div>"
      : "";

    const errorHtml = session.errorMsg
      ? '<div class="tutor-error-note">' + CM.utils.escapeHtml(session.errorMsg) + "</div>"
      : "";

    return historyHtml + turnsHtml + streamingHtml + errorHtml;
  }

  function renderAsunaDockBody() {
    const dock = ensureAsunaDockElement();
    syncDockChrome();

    const item = resolveActiveEntry();
    const sessionKey = getSessionKey(item ? item.id : null);
    const session = getOrCreateSession(item ? item.id : null);

    dock.querySelectorAll("[data-asuna-quick]").forEach(function (btn) {
      const m = btn.getAttribute("data-asuna-quick");
      btn.classList.toggle("is-active", session.mode === m);
      btn.disabled = Boolean(session.streaming || session.archiving || !tutorState.desktopAvailable);
    });

    const bannerSlot = document.getElementById("asunaConfigBannerSlot");
    if (bannerSlot) {
      const needsConfig = tutorState.desktopAvailable && !tutorState.config.has_api_key && !isLocalEndpointUrl(tutorState.config.base_url);
      if (!tutorState.desktopAvailable) {
        bannerSlot.innerHTML =
          '<div class="tutor-config-banner">' +
          "<span>离线模式（file://），本地兜底问候已就绪</span>" +
          "</div>";
      } else if (needsConfig) {
        bannerSlot.innerHTML =
          '<div class="tutor-config-banner">' +
          "<span>尚未配置推演接口密钥，</span>" +
          '<button type="button" class="tutor-inline-link" data-asuna-action="open-config">打开接口配置</button>' +
          "</div>";
      } else {
        bannerSlot.innerHTML = "";
      }
    }

    const streamBox = document.getElementById("asunaMarginaliaStream");
    if (streamBox) {
      streamBox.innerHTML = renderMarginaliaItemsHtml(session, item);
      streamBox.scrollTop = streamBox.scrollHeight;
    }

    const composerSlot = document.getElementById("asunaComposerSlot");
    if (composerSlot) {
      const statusLine = session.streaming
        ? "亚丝娜推演中…"
        : session.archiving
          ? "归档至错因档案中…"
          : session.statusNote || "";

      const pastePreviewHtml = session.pendingImageDataUrl
        ? '<div class="asuna-paste-preview">' +
          '<div class="asuna-paste-preview-left">' +
          '<img class="asuna-paste-thumb" src="' + CM.utils.escapeHtml(session.pendingImageDataUrl) + '" data-lightbox-src="' + CM.utils.escapeHtml(session.pendingImageDataUrl) + '" alt="待核验草稿图">' +
          '<span class="asuna-paste-meta">已附手写草稿图</span>' +
          "</div>" +
          '<button type="button" class="tutor-inline-link" data-asuna-action="remove-image">移除图片</button>' +
          "</div>"
        : "";

      const canDistill = Boolean(tutorState.desktopAvailable && item && !session.streaming && !session.archiving && session.turns.length);

      composerSlot.innerHTML =
        (statusLine ? '<div class="tutor-status-line">' + CM.utils.escapeHtml(statusLine) + "</div>" : "") +
        pastePreviewHtml +
        '<textarea id="asunaDraftInput" class="tutor-draft-input" placeholder="输入思路或 Ctrl+V 粘贴手写草稿图（Ctrl+Enter 提交）"' +
        (!tutorState.desktopAvailable || session.archiving ? " disabled" : "") +
        ">" +
        CM.utils.escapeHtml(session.draft) +
        "</textarea>" +
        '<div class="tutor-composer-actions">' +
        '<button type="button" class="tutor-btn" data-asuna-action="distill"' +
        (canDistill ? "" : " disabled") +
        ">归档至错因档案</button>" +
        '<div class="tutor-composer-right">' +
        '<button type="button" class="tutor-btn" data-asuna-action="clear"' +
        (session.streaming || session.archiving ? " disabled" : "") +
        ">清空</button>" +
        '<button type="button" class="tutor-btn is-primary" data-asuna-action="submit"' +
        (!tutorState.desktopAvailable || session.archiving ? " disabled" : "") +
        ">" + (session.streaming ? "停止" : "发送") + "</button>" +
        "</div>" +
        "</div>";
      composerSlot.dataset.sessionKey = sessionKey;
    }
  }

  function updateStreamNodeInPlace(sessionKey) {
    if (!tutorState.dockOpen) return;
    const item = resolveActiveEntry();
    const curKey = getSessionKey(item ? item.id : null);
    if (curKey !== sessionKey) return;

    const session = tutorState.sessions.get(sessionKey);
    if (!session) return;
    const proseEl = document.getElementById("asunaStreamingProse");
    if (!proseEl) return;
    proseEl.innerHTML = session.streamText
      ? renderTutorMathMarkdown(session.streamText)
      : '<span class="tutor-muted-line">正在梳理推导思路…</span>';
    const streamBox = document.getElementById("asunaMarginaliaStream");
    if (streamBox) {
      const distFromBottom = streamBox.scrollHeight - streamBox.scrollTop - streamBox.clientHeight;
      if (distFromBottom < 120) {
        streamBox.scrollTop = streamBox.scrollHeight;
      }
    }
  }

  function scheduleStreamRender(sessionKey, immediate) {
    const now = Date.now();
    if (immediate || now - tutorState.lastStreamRenderAt >= 150) {
      if (tutorState.streamRenderTimer) {
        clearTimeout(tutorState.streamRenderTimer);
        tutorState.streamRenderTimer = null;
      }
      tutorState.lastStreamRenderAt = now;
      updateStreamNodeInPlace(sessionKey);
      return;
    }
    if (!tutorState.streamRenderTimer) {
      const waitMs = Math.max(20, 150 - (now - tutorState.lastStreamRenderAt));
      tutorState.streamRenderTimer = setTimeout(function () {
        tutorState.streamRenderTimer = null;
        tutorState.lastStreamRenderAt = Date.now();
        updateStreamNodeInPlace(sessionKey);
      }, waitMs);
    }
  }

  function stopStreaming() {
    if (tutorState.activeAbort) {
      try { tutorState.activeAbort.abort(); } catch (e) {}
      tutorState.activeAbort = null;
    }
  }

  async function submitAsunaTurn(opts) {
    if (!tutorState.desktopAvailable) {
      CM.utils.showToast("当前为离线模式，请通过桌面启动器使用实时推演");
      return;
    }
    const o = opts || {};
    const item = resolveActiveEntry();
    const targetMode = o.mode || null;

    if (targetMode === "point_out" && !item) {
      CM.utils.showToast("请先在阅读区选中或打开一个条目");
      return;
    }

    const sessionKey = getSessionKey(item ? item.id : null);
    const session = getOrCreateSession(item ? item.id : null);

    if (session.streaming) {
      stopStreaming();
      return;
    }

    if (targetMode) {
      session.mode = targetMode;
    }

    const inputEl = document.getElementById("asunaDraftInput");
    const rawDraft = inputEl ? inputEl.value : session.draft;
    let userText = String(rawDraft || "").trim();
    const attachedImage = session.pendingImageDataUrl || "";

    if (session.mode === "verify") {
      if (!userText && !attachedImage) {
        session.statusNote = "请粘贴手写草稿图（Ctrl+V）或简述推导步骤";
        renderAsunaDockBody();
        const freshInput = document.getElementById("asunaDraftInput");
        if (freshInput) freshInput.focus();
        return;
      }
      if (!userText && attachedImage) {
        userText = "请帮我核验这张手写草稿中的推导步骤。";
      }
    } else if (session.mode === "point_out") {
      if (!userText) {
        userText = "请帮我点破这道题最容易卡住或漏条件的关键一步。";
      }
    } else if (session.mode === "recap") {
      if (!userText) {
        userText = "请帮我整理今天的复盘要点和明天优先回刷的条目。";
      }
    }

    stopStreaming();
    session.errorMsg = "";
    session.statusNote = "";
    session.turns.push({
      role: "user",
      content: userText,
      mode: session.mode,
      imageDataUrl: attachedImage || ""
    });
    session.draft = "";
    session.pendingImageDataUrl = "";
    if (inputEl) inputEl.value = "";
    session.streaming = true;
    session.streamText = "";
    tutorState.activeStreamSessionKey = sessionKey;
    setMood("focus", 0);
    renderAsunaDockBody();

    const controller = new AbortController();
    tutorState.activeAbort = controller;

    try {
      const neighbors = item ? await extractGraphNeighbors(item) : [];
      const entryPayload = item
        ? {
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
          }
        : {};

      const apiMessages = session.turns.map(function (t, idx) {
        const msgObj = { role: t.role, content: t.content };
        if (idx === session.turns.length - 1 && t.role === "user" && t.imageDataUrl) {
          msgObj.image_data_url = t.imageDataUrl;
        }
        return msgObj;
      });

      const bodyPayload = {
        mode: session.mode,
        entry: entryPayload,
        graph_neighbors: neighbors,
        messages: apiMessages
      };
      if (session.mode === "recap") {
        bodyPayload.recap_context = collectTodayRecapContext();
      }

      const resp = await fetch("/api/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify(bodyPayload)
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
              scheduleStreamRender(sessionKey, false);
            }
          } catch (parseErr) {
            if (parseErr && parseErr.message && parseErr.name !== "SyntaxError") {
              throw parseErr;
            }
          }
        }
      }

      scheduleStreamRender(sessionKey, true);
      if (session.streamText.trim()) {
        session.turns.push({ role: "assistant", content: session.streamText.trim(), mode: session.mode });
        setMood("clear", 6000);
      } else {
        session.errorMsg = "上游接口未返回有效文本内容。";
        setMood("idle", 0);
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
      setMood("idle", 0);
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
      if (tutorState.activeStreamSessionKey === sessionKey) {
        tutorState.activeStreamSessionKey = null;
      }
      if (tutorState.dockOpen) {
        renderAsunaDockBody();
      }
    }
  }

  async function distillCurrentSession() {
    if (!tutorState.desktopAvailable) return;
    const item = resolveActiveEntry();
    if (!item) {
      CM.utils.showToast("请先锁定具体条目后再归档至错因档案");
      return;
    }
    const session = getOrCreateSession(item.id);
    if (session.streaming || session.archiving) return;
    if (!session.turns.length) {
      CM.utils.showToast("当前暂无可归档的对话记录");
      return;
    }

    session.archiving = true;
    session.errorMsg = "";
    session.statusNote = "归档中…";
    renderAsunaDockBody();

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

      if (Array.isArray(data.resolved_weaknesses) && data.resolved_weaknesses.length > 0) {
        const firstResolved = data.resolved_weaknesses[0];
        onWeaknessResolved(firstResolved.topic, Boolean(firstResolved.repeated));
      } else {
        setMood("clear", 5000);
      }
    } catch (err) {
      session.statusNote = "";
      session.errorMsg = err && err.message ? err.message : "归档至错因档案失败";
    } finally {
      session.archiving = false;
      if (tutorState.dockOpen) {
        renderAsunaDockBody();
      }
    }
  }

  function openAsunaDock(entryId) {
    if (entryId && CM.state && CM.state.entryIndex && CM.state.entryIndex.has(entryId)) {
      tutorState.activeEntryId = entryId;
    }
    tutorState.dockOpen = true;
    tutorState.unread = false;
    renderAsunaDockBody();
    CM.utils.playSaoSfx("open");
  }

  function closeAsunaDock() {
    tutorState.dockOpen = false;
    syncDockChrome();
    CM.utils.playSaoSfx("back");
  }

  function setFocusedEntry(entryId) {
    if (entryId && CM.state && CM.state.entryIndex && CM.state.entryIndex.has(entryId)) {
      tutorState.activeEntryId = entryId;
      if (tutorState.dockOpen) {
        renderAsunaDockBody();
      } else {
        syncDockChrome();
      }
    }
  }

  function bindAsunaDockEvents(dock) {
    if (!dock || dock.dataset.asunaBound) return;
    dock.dataset.asunaBound = "1";

    dock.addEventListener("click", function (e) {
      if (e.target.closest("#asunaDockToggleBtn")) {
        openAsunaDock();
        return;
      }
      if (e.target.closest("#asunaDockHideBtn")) {
        closeAsunaDock();
        return;
      }
      if (e.target.closest("#asunaGreetingMuteBtn")) {
        tutorState.greetingMuted = true;
        syncDockChrome();
        return;
      }

      const quickBtn = e.target.closest("[data-asuna-quick]");
      if (quickBtn) {
        const qMode = quickBtn.getAttribute("data-asuna-quick");
        if (qMode) {
          submitAsunaTurn({ mode: qMode });
        }
        return;
      }

      const actBtn = e.target.closest("[data-asuna-action]");
      if (actBtn) {
        const act = actBtn.getAttribute("data-asuna-action");
        const item = resolveActiveEntry();
        const session = getOrCreateSession(item ? item.id : null);
        if (act === "open-config") {
          openConfigModal();
        } else if (act === "submit") {
          submitAsunaTurn({});
        } else if (act === "distill") {
          distillCurrentSession();
        } else if (act === "clear") {
          if (session.streaming) return;
          session.turns = [];
          session.draft = "";
          session.pendingImageDataUrl = "";
          session.errorMsg = "";
          session.statusNote = "";
          renderAsunaDockBody();
        } else if (act === "remove-image") {
          session.pendingImageDataUrl = "";
          renderAsunaDockBody();
        }
        return;
      }

      const thumb = e.target.closest("[data-lightbox-src]");
      if (thumb) {
        const src = thumb.getAttribute("data-lightbox-src");
        const lbImg = document.getElementById("imageLightboxImg");
        const lbModal = document.getElementById("imageLightboxModal");
        if (src && lbImg && lbModal) {
          lbImg.src = src;
          lbModal.classList.add("open");
        }
        return;
      }

      const refJumpBtn = e.target.closest("[data-tutor-jump-entry]");
      if (refJumpBtn) {
        const eid = refJumpBtn.getAttribute("data-tutor-jump-entry");
        if (eid) {
          jumpToCardFromMemory(eid, null, {
            openLayer4Tab: null,
            toastMsg: "已定位原文：" + eid
          });
        }
      }
    });

    dock.addEventListener("input", function (e) {
      const ta = e.target.closest("#asunaDraftInput");
      if (!ta) return;
      const item = resolveActiveEntry();
      const session = getOrCreateSession(item ? item.id : null);
      session.draft = ta.value;
    });

    dock.addEventListener("keydown", function (e) {
      const ta = e.target.closest("#asunaDraftInput");
      if (!ta) return;
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        submitAsunaTurn({});
      }
    });

    dock.addEventListener("paste", function (e) {
      if (!tutorState.dockOpen || !tutorState.desktopAvailable) return;
      const cd = e.clipboardData;
      if (!cd || !cd.items) return;
      for (let i = 0; i < cd.items.length; i++) {
        if (cd.items[i].type && cd.items[i].type.indexOf("image/") === 0) {
          const blob = cd.items[i].getAsFile();
          if (!blob) return;
          e.preventDefault();
          const item = resolveActiveEntry();
          const session = getOrCreateSession(item ? item.id : null);
          compressDraftImageToDataUrl(blob, 1600, 0.86)
            .then(function (dataUrl) {
              if (dataUrl.length > 6 * 1024 * 1024) {
                CM.utils.showToast("图片过大，请裁剪后再粘贴");
                return;
              }
              session.pendingImageDataUrl = dataUrl;
              session.mode = "verify";
              session.statusNote = "已粘贴手写草稿图，点击「核验草稿」或按 Ctrl+Enter 即可核对";
              renderAsunaDockBody();
            })
            .catch(function () {
              CM.utils.showToast("草稿图片解析失败");
            });
          return;
        }
      }
    });
  }

  /* ==========================================================================
     Layer 04：错因档案面板（保留并接入 Dw 攻克事件联动）
     ========================================================================== */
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
        '<p class="tutor-readonly-text">当前处于静态只读模式；通过本地桌面服务打开时，可编辑并自动落盘至本地档案。</p>' +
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
      : '<div class="tutor-stream-empty">暂无错因记录。与亚丝娜完成推演后点击「归档至错因档案」将自动沉淀。</div>';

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

  /* ==========================================================================
     推演接口配置弹窗（新增视觉核验模型 + 启动动态问候开关）
     ========================================================================== */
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
      "<span>视觉核验模型（可选，粘贴手写图时路由）</span>" +
      '<input type="text" id="aiCfgVisionModel" class="setting-input" placeholder="留空复用推演模型" autocomplete="off">' +
      "</label>" +
      '<label class="setting-field">' +
      "<span>Temperature (0.0 – 2.0)</span>" +
      '<input type="number" id="aiCfgTemp" class="setting-input" min="0" max="2" step="0.1" value="0.2">' +
      "</label>" +
      '<label class="setting-field">' +
      "<span>API Key（留空保存将保留现有密钥）</span>" +
      '<input type="password" id="aiCfgApiKey" class="setting-input" placeholder="sk-..." autocomplete="new-password">' +
      "</label>" +
      '<div class="tutor-cfg-key-meta">' +
      '<span id="aiCfgKeyHint" class="tutor-cfg-hint">未保存密钥</span>' +
      '<label class="tutor-cfg-clear-check"><input type="checkbox" id="aiCfgClearKey"> 清除已存密钥</label>' +
      "</div>" +
      '<div class="tutor-cfg-toggle-row">' +
      "<span>启动动态问候</span>" +
      '<button type="button" class="tutor-btn" id="aiCfgGreetingToggleBtn">开</button>' +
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
    const greetToggleBtn = document.getElementById("aiCfgGreetingToggleBtn");
    if (testBtn) testBtn.addEventListener("click", handleTestConfigClick);
    if (saveBtn) saveBtn.addEventListener("click", handleSaveConfigClick);
    if (greetToggleBtn) {
      greetToggleBtn.addEventListener("click", function () {
        tutorState.greetingEnabled = !tutorState.greetingEnabled;
        writeGreetingEnabledPref(tutorState.greetingEnabled);
        greetToggleBtn.textContent = tutorState.greetingEnabled ? "开" : "关";
        if (!tutorState.greetingEnabled) {
          tutorState.greetingMuted = true;
          syncDockChrome();
        }
      });
    }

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
    const visModelEl = document.getElementById("aiCfgVisionModel");
    const tempEl = document.getElementById("aiCfgTemp");
    const keyEl = document.getElementById("aiCfgApiKey");
    const hintEl = document.getElementById("aiCfgKeyHint");
    const clearEl = document.getElementById("aiCfgClearKey");
    const greetBtn = document.getElementById("aiCfgGreetingToggleBtn");
    const roWarn = document.getElementById("aiConfigReadonlyWarn");
    const testBtn = document.getElementById("aiCfgTestBtn");
    const saveBtn = document.getElementById("aiCfgSaveBtn");

    if (baseEl) baseEl.value = cfg.base_url || "";
    if (modelEl) modelEl.value = cfg.model || "";
    if (memModelEl) memModelEl.value = cfg.memory_model || "";
    if (visModelEl) visModelEl.value = cfg.vision_model || "";
    if (tempEl) tempEl.value = String(cfg.temperature !== undefined ? cfg.temperature : 0.2);
    if (keyEl) keyEl.value = "";
    if (clearEl) clearEl.checked = false;
    if (greetBtn) greetBtn.textContent = tutorState.greetingEnabled ? "开" : "关";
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
    const visModelEl = document.getElementById("aiCfgVisionModel");
    const tempEl = document.getElementById("aiCfgTemp");
    const keyEl = document.getElementById("aiCfgApiKey");
    const clearEl = document.getElementById("aiCfgClearKey");
    return {
      base_url: baseEl ? baseEl.value.trim() : "",
      model: modelEl ? modelEl.value.trim() : "",
      memory_model: memModelEl ? memModelEl.value.trim() : "",
      vision_model: visModelEl ? visModelEl.value.trim() : "",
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
        vision_model: data.vision_model || "",
        temperature: typeof data.temperature === "number" ? data.temperature : 0.2,
        has_api_key: Boolean(data.has_api_key),
        api_key_masked: data.api_key_masked || ""
      };
      syncConfigModalFields();
      setConfigModalStatus("接口配置已保存。", false);
      CM.utils.showToast("推演接口配置已保存");
      if (tutorState.dockOpen) {
        renderAsunaDockBody();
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
        openLayer4Tab: o.openLayer4Tab !== undefined ? o.openLayer4Tab : "inspector",
        toastMsg: o.toastMsg
      });
      setFocusedEntry(cardId);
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
        const summonBtn = e.target.closest("[data-summon-asuna]");
        if (summonBtn) {
          const eid = summonBtn.getAttribute("data-summon-asuna") || CM.state.layer4EntryId;
          openAsunaDock(eid);
          return;
        }

        const toggleDw = e.target.closest("[data-memory-toggle-dw]");
        if (toggleDw && tutorState.desktopAvailable) {
          const wid = toggleDw.getAttribute("data-memory-toggle-dw");
          const list = tutorState.memory.profile.weaknesses || [];
          const target = list.find(function (w) { return w.id === wid; });
          if (target) {
            const wasResolved = target.status === "known_well";
            if (wasResolved) {
              target.status = "partially_known";
            } else {
              target.status = "known_well";
              target.resolved_streak = (target.resolved_streak || 0) + 1;
            }
            target.updated_at = new Date().toISOString();
            await persistMemoryToServer();
            notifyMemoryUpdated({ skipMainRender: false, skipLayer4Render: false });
            if (!wasResolved) {
              const repeated = Array.isArray(target.evidence_trace_ids) && target.evidence_trace_ids.length >= 2;
              onWeaknessResolved(target.topic, repeated);
            }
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
              toastMsg: "已定位原文：" + eid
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

  let _initReadyPromise = null;

  async function init() {
    ensureAsunaDockElement();
    bindTutorEvents();
    if (tutorState.initialized) return _initReadyPromise;
    tutorState.initialized = true;

    const doInit = async function () {
      if (location.protocol !== "http:" && location.protocol !== "https:") {
        tutorState.desktopAvailable = false;
        syncDockChrome();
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
      syncDockChrome();
    };

    _initReadyPromise = doInit();

    window.addEventListener("columnmath:ready", function () {
      Promise.resolve(_initReadyPromise).then(function () {
        triggerLoginGreeting();
      });
    }, { once: true });

    return _initReadyPromise;
  }

  CM.tutor = {
    init: init,
    renderMemoryTab: renderMemoryTab,
    openConfigModal: openConfigModal,
    openAsunaDock: openAsunaDock,
    closeAsunaDock: closeAsunaDock,
    setFocusedEntry: setFocusedEntry,
    triggerLoginGreeting: triggerLoginGreeting,
    getLevelUpSubtitle: getLevelUpSubtitle,
    onLevelUp: onLevelUp,
    onWeaknessResolved: onWeaknessResolved,
    onStreakMilestone: onStreakMilestone,
    onSrsQueueCleared: onSrsQueueCleared,
    getWeaknessBoostMap: getWeaknessBoostMap,
    getEntryActiveWeaknesses: getEntryActiveWeaknesses,
    getExportMemory: getExportMemory,
    applyImportedMemory: applyImportedMemory,
    refreshMemoryFromServer: refreshMemoryFromServer,
    isDesktopAvailable: function () { return tutorState.desktopAvailable; }
  };
})();
