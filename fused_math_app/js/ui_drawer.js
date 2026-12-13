/**
 * ui_drawer.js — Layer 04 延伸视窗（条目详览与笔记/逻辑图谱速查/错因档案）与箱庭事件绑定
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  function openLayer4Inspector(entryId, tab) {
    const drawer = document.getElementById("layer4ExtensionDrawer");
    if (!drawer) return;
    if (entryId) {
      CM.state.layer4EntryId = entryId;
      if (CM.tutor && typeof CM.tutor.setFocusedEntry === "function") {
        CM.tutor.setFocusedEntry(entryId);
      }
    }
    if (tab) CM.state.layer4Tab = tab === "tutor" ? "inspector" : tab;
    CM.state.layer4Open = true;
    drawer.classList.add("open");
    drawer.setAttribute("aria-hidden", "false");

    const toggleBtn = document.getElementById("toggleLayer4Btn");
    if (toggleBtn) toggleBtn.classList.add("is-active");

    drawer.querySelectorAll("[data-l4-tab]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-l4-tab") === CM.state.layer4Tab);
    });

    document.querySelectorAll(".entry-item.is-l4-focused").forEach(function (el) {
      el.classList.remove("is-l4-focused");
    });
    if (CM.state.layer4EntryId) {
      document
        .querySelectorAll('.entry-item[data-entry-id="' + CSS.escape(CM.state.layer4EntryId) + '"]')
        .forEach(function (el) {
          el.classList.add("is-l4-focused");
        });
    }

    CM.ui.renderSpatialBreadcrumb();
    renderLayer4Content();
    CM.utils.playSaoSfx("open");
  }

  function closeLayer4Drawer() {
    const drawer = document.getElementById("layer4ExtensionDrawer");
    CM.state.layer4Open = false;
    if (drawer) {
      drawer.classList.remove("open");
      drawer.setAttribute("aria-hidden", "true");
    }
    const toggleBtn = document.getElementById("toggleLayer4Btn");
    if (toggleBtn) toggleBtn.classList.remove("is-active");
    document.querySelectorAll(".entry-item.is-l4-focused").forEach(function (el) {
      el.classList.remove("is-l4-focused");
    });
    CM.ui.renderSpatialBreadcrumb();
  }

  function syncLayer4StatusDOM(entryId) {
    if (!CM.state.layer4Open || CM.state.layer4Tab !== "inspector" || CM.state.layer4EntryId !== entryId) return;
    const bodyEl = document.getElementById("layer4Body");
    if (!bodyEl) return;
    const isStarred = Boolean(CM.state.userProgress.starred[entryId]);
    const st = CM.state.userProgress.status[entryId] || "";
    const starBtn = bodyEl.querySelector('[data-l4-action="star"]');
    if (starBtn) {
      starBtn.classList.toggle("is-active", isStarred);
      starBtn.textContent = isStarred ? "★ 已收藏" : "☆ 收藏";
    }
    const masBtn = bodyEl.querySelector('[data-l4-action="mastered"]');
    if (masBtn) masBtn.classList.toggle("is-active", st === "mastered");
    const revBtn = bodyEl.querySelector('[data-l4-action="review"]');
    if (revBtn) revBtn.classList.toggle("is-active", st === "review");
  }

  async function renderLayer4Content() {
    const bodyEl = document.getElementById("layer4Body");
    const titleEl = document.getElementById("layer4Title");
    if (!bodyEl) return;

    if (CM.state.layer4Tab === "tutor") {
      CM.state.layer4Tab = "inspector";
    }

    if (CM.state.layer4Tab === "memory" && CM.tutor && typeof CM.tutor.renderMemoryTab === "function") {
      CM.tutor.renderMemoryTab(bodyEl, titleEl);
      return;
    }

    if (CM.state.layer4Tab === "graph") {
      if (titleEl) titleEl.textContent = "逻辑依赖图谱速查";
      bodyEl.innerHTML = '<div class="layer4-empty"><p>正在载入逻辑链数据...</p></div>';
      try {
        const chains = await CM.graph.ensureGraphLoaded();
        if (!CM.state.layer4Open || CM.state.layer4Tab !== "graph") return;
        const subjChains = chains.filter(function (c) {
          return c.subject === CM.state.activeSubject;
        });
        bodyEl.innerHTML =
          '<div class="l4-inspector-section">' +
          '<div class="l4-sec-label">LOGIC CHAINS // 当前学科依赖链</div>' +
          '<div class="l4-graph-list">' +
          subjChains
            .map(function (c) {
              return (
                '<button type="button" class="l4-graph-chain-btn" data-l4-open-chain="' +
                CM.utils.escapeHtml(c.id) +
                '">' +
                '<strong style="font-size:13px;color:var(--text-ink);">' +
                CM.utils.escapeHtml(c.title) +
                "</strong>" +
                '<span style="font-size:11.5px;color:var(--text-muted);">' +
                CM.utils.escapeHtml(c.subtitle || c.summary || "") +
                "</span>" +
                "</button>"
              );
            })
            .join("") +
          "</div>" +
          '<div class="l4-actions-strip">' +
          '<button type="button" class="sao-confirm-btn" id="l4LaunchFullGraphBtn">打开全屏矢量依赖图谱</button>' +
          "</div></div>";
      } catch (err) {
        bodyEl.innerHTML = '<div class="layer4-empty"><p>图谱加载失败</p></div>';
      }
      return;
    }

    const item = CM.state.layer4EntryId ? CM.state.entryIndex.get(CM.state.layer4EntryId) : null;
    if (!item) {
      if (titleEl) titleEl.textContent = "条目延伸视窗";
      bodyEl.innerHTML =
        '<div class="layer4-empty">' +
        '<div class="layer4-empty-code">STANDBY // LAYER 04</div>' +
        "<p>在 Layer 03 点击任意条目的 <code>◫</code> 侧窗按钮，即可在此并排对照完整证明、PDF 传送门与个人笔记附图。</p>" +
        "</div>";
      return;
    }

    const isFw = CM.state.appMode === "framework";
    const isPrac = CM.state.appMode === "practice";
    const isProofRevealed = !isPrac || item.category !== "problem" || CM.state.expandAllOnPage || CM.state.expandedIds.has(item.id);
    const l4DisplayTitle = isFw ? (item.frameworkTitle || item.title) : item.title;

    if (titleEl) titleEl.innerHTML = CM.render.renderInlineMathText(l4DisplayTitle || "条目延伸视窗", "");
    const isStarred = Boolean(CM.state.userProgress.starred[item.id]);
    const st = CM.state.userProgress.status[item.id] || "";
    const noteText = CM.state.userProgress.notes[item.id] || "";
    const noteImgs = Array.isArray(CM.state.userProgress.noteImages[item.id]) ? CM.state.userProgress.noteImages[item.id] : [];
    const isPreview = CM.state.previewNoteIds.has(item.id);
    const pdfOriginHtml = item.origin ? CM.pdf.linkifyOriginPdfPages(item.origin, item.chapterPdfFile) : "";

    let l4MetaHtml = "";
    if (isFw) {
      const fwParts = [];
      if (item.topicTitle) fwParts.push(CM.utils.escapeHtml(item.topicTitle));
      if (item.topicStage) fwParts.push(CM.render.renderInlineMathText(item.topicStage, ""));
      if (item.type) fwParts.push(CM.utils.escapeHtml(item.type));
      l4MetaHtml = fwParts.join(" · ");
    } else if (isPrac && !isProofRevealed) {
      const prParts = [
        CM.state.practiceNavBy === "topic" && item.topicTitle
          ? CM.utils.escapeHtml(item.topicTitle)
          : CM.render.renderInlineMathText(item.chapterTitle, ""),
        CM.utils.escapeHtml(item.type)
      ];
      if (item.difficulty) prParts.push(CM.utils.escapeHtml(item.difficulty));
      l4MetaHtml = prParts.join(" · ");
    } else {
      l4MetaHtml =
        CM.utils.escapeHtml([item.sourceLabel, item.type, item.chapterTitle, item.sectionTitle].filter(Boolean).join(" · ")) +
        (pdfOriginHtml ? " · " + pdfOriginHtml : "");
    }

    const imgsHtml =
      noteImgs.length > 0
        ? '<div class="note-images-strip">' +
          noteImgs
            .map(function (im) {
              return (
                '<div class="note-img-card" data-lightbox-src="' +
                CM.utils.escapeHtml(im.dataUrl) +
                '" title="点击放大查看">' +
                '<img src="' +
                CM.utils.escapeHtml(im.dataUrl) +
                '" alt="笔记附图" loading="lazy">' +
                '<button type="button" class="note-img-del-btn" data-action="delete-note-image" data-id="' +
                CM.utils.escapeHtml(item.id) +
                '" data-img-id="' +
                CM.utils.escapeHtml(im.id) +
                '" title="删除附图">×</button>' +
                "</div>"
              );
            })
            .join("") +
          "</div>"
        : "";

    const filteredList = CM.filter.getFilteredEntries();
    const curIdx = filteredList.findIndex(function (x) {
      return x.id === item.id;
    });
    const hasPrev = curIdx > 0;
    const hasNext = curIdx >= 0 && curIdx < filteredList.length - 1;
    const stepperHtml =
      curIdx >= 0
        ? '<div class="l4-stepper-row">' +
          '<button type="button" class="sao-win-mini-btn" data-l4-step="prev"' +
          (hasPrev ? "" : " disabled") +
          ">◀ 上一条</button>" +
          '<span class="l4-stepper-pos">' +
          (curIdx + 1) +
          " / " +
          filteredList.length +
          "</span>" +
          '<button type="button" class="sao-win-mini-btn" data-l4-step="next"' +
          (hasNext ? "" : " disabled") +
          ">下一条 ▶</button>" +
          "</div>"
        : "";

    const l4TierBadge =
      item.category === "problem" && item.tier && CM.cfg.PROBLEM_TIER_MICRO_LABELS && CM.cfg.PROBLEM_TIER_MICRO_LABELS[item.tier]
        ? '<span class="tier-micro-label">' +
          CM.utils.escapeHtml(CM.cfg.PROBLEM_TIER_MICRO_LABELS[item.tier]) +
          "</span>"
        : "";
    const l4HintOpen = Boolean(CM.state.openHintIds && CM.state.openHintIds.has(item.id));
    const l4EffHint = CM.filter && typeof CM.filter.getEffectiveHint === "function"
      ? CM.filter.getEffectiveHint(item)
      : (item.category === "problem" && item.hint && item.hint.trim() ? { text: item.hint.trim(), inheritedFrom: null } : null);
    const l4HintHtml = l4EffHint
      ? '<div class="l4-inspector-section">' +
        '<div class="l4-sec-row">' +
        '<div class="l4-sec-label">' +
        (l4EffHint.inheritedFrom
          ? "INTUITION HINT // 破题思路（承接母题 " + CM.utils.escapeHtml(l4EffHint.inheritedFrom.id) + "）"
          : "INTUITION HINT // 破题思路") +
        "</div>" +
        '<button type="button" class="plain-link-btn" data-l4-action="toggle-hint" data-id="' +
        CM.utils.escapeHtml(item.id) +
        '">' +
        (l4HintOpen ? "收起思路" : "展开思路") +
        "</button></div>" +
        (l4HintOpen
          ? '<div class="card-hint-box expanded"><div class="card-hint-text">' +
            CM.render.renderMathMarkdown(l4EffHint.text, "") +
            "</div></div>"
          : '<div style="font-size:12px;color:var(--text-muted);">点击「展开思路」查看 1 句核心思路，不剧透完整推导。</div>') +
        "</div>"
      : "";
    const l4DupHtml =
      item.category === "problem" && item.duplicate_of
        ? '<div class="dup-core-ref-row" style="margin-top:8px;"><span>同源精刷母题：</span>' +
          '<button type="button" class="dup-core-link" data-jump-entry="' +
          CM.utils.escapeHtml(item.duplicate_of) +
          '">' +
          CM.utils.escapeHtml(item.duplicate_of) +
          " →</button></div>"
        : "";

    // 构建 L4 详览面板双向关联图谱区块（同源变式 / 跨章关联 / 核心定理 / 代表精刷题）
    const l4LinkGroups = [];
    if (item.category === "problem") {
      const l4Variants = (CM.state.variantsByCoreId && CM.state.variantsByCoreId.get(item.id)) || [];
      if (l4Variants.length > 0) {
        l4LinkGroups.push({ label: "同源变式题 (" + l4Variants.length + ")", items: l4Variants.slice(0, 10) });
      }
      const l4Related = (item.related_ids || [])
        .map(function (rid) { return CM.state.entryIndex.get(rid); })
        .filter(Boolean);
      if (l4Related.length > 0) {
        l4LinkGroups.push({ label: "跨章同法变式 (" + l4Related.length + ")", items: l4Related });
      }
      const l4Knows = (item.related_knowledge_ids || [])
        .map(function (kid) { return CM.state.entryIndex.get(kid); })
        .filter(Boolean);
      if (l4Knows.length > 0) {
        l4LinkGroups.push({ label: "关联核心定理 (" + l4Knows.length + ")", items: l4Knows });
      }
    } else if (item.category === "knowledge") {
      const l4RepProbs = (CM.state.problemsByKnowledgeId && CM.state.problemsByKnowledgeId.get(item.id)) || [];
      if (l4RepProbs.length > 0) {
        l4LinkGroups.push({ label: "代表精刷题 (" + l4RepProbs.length + ")", items: l4RepProbs.slice(0, 6) });
      }
    }
    const l4LinkedGraphHtml = l4LinkGroups.length > 0
      ? '<div class="l4-inspector-section">' +
        '<div class="l4-sec-label">LINKED GRAPH // 变式与定理关联</div>' +
        l4LinkGroups
          .map(function (grp) {
            return (
              '<div class="l4-link-group">' +
              '<div class="l4-link-group-title">' +
              CM.utils.escapeHtml(grp.label) +
              "</div>" +
              '<div class="entry-link-chips">' +
              grp.items
                .map(function (target) {
                  const prefix =
                    target.category === "problem" && target.sectionId
                      ? "§" + target.sectionId + " "
                      : (target.type ? target.type + " · " : "");
                  return (
                    '<button type="button" class="entry-link-chip" data-jump-entry="' +
                    CM.utils.escapeHtml(target.id) +
                    '" title="' +
                    CM.utils.escapeHtml(target.id + " · " + (target.title || "")) +
                    '">' +
                    '<span class="entry-link-chip-id">' +
                    CM.utils.escapeHtml(prefix) +
                    "</span>" +
                    CM.render.renderInlineMathText(target.title || target.id, "") +
                    "</button>"
                  );
                })
                .join("") +
              "</div></div>"
            );
          })
          .join("") +
        "</div>"
      : "";

    bodyEl.innerHTML =
      '<div class="l4-inspector-section">' +
      stepperHtml +
      '<div class="l4-sec-row">' +
      '<div class="l4-sec-label">TARGET ENTRY // 详览对照</div>' +
      '<button type="button" class="l4-asuna-trigger" data-summon-asuna="' +
      CM.utils.escapeHtml(item.id) +
      '">唤起亚丝娜</button>' +
      "</div>" +
      '<div class="l4-entry-title">' +
      CM.render.renderInlineMathText(l4DisplayTitle, "") +
      "</div>" +
      '<div class="l4-entry-meta">' +
      (l4TierBadge ? l4TierBadge + " · " : "") +
      l4MetaHtml +
      "</div>" +
      l4DupHtml +
      '<div class="math-prose">' +
      CM.render.renderMathMarkdown(item.primary, "") +
      "</div>" +
      '<div class="l4-actions-strip">' +
      '<button type="button" class="sao-cmd-btn' +
      (isStarred ? " is-active" : "") +
      '" data-l4-action="star" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">' +
      (isStarred ? "★ 已收藏" : "☆ 收藏") +
      "</button>" +
      '<button type="button" class="sao-cmd-btn' +
      (st === "mastered" ? " is-active" : "") +
      '" data-l4-action="mastered" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">✓ 掌握</button>' +
      '<button type="button" class="sao-cmd-btn' +
      (st === "review" ? " is-active" : "") +
      '" data-l4-action="review" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">↻ 复盘</button>' +
      '<button type="button" class="sao-cmd-btn" data-l4-action="copy" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">⎘ 复制源码</button>' +
      "</div>" +
      "</div>" +
      l4HintHtml +
      (item.secondary && item.secondary.trim()
        ? '<div class="l4-inspector-section">' +
          '<div class="l4-sec-label">PROOF &amp; SOLUTION // 完整推导</div>' +
          (isProofRevealed
            ? '<div class="math-prose">' +
              CM.render.renderMathMarkdown(item.secondary, "") +
              "</div>" +
              '<div class="proof-qed">□</div>'
            : '<div style="padding:6px 0;"><button type="button" class="sao-cmd-btn" data-l4-action="reveal-proof" data-id="' +
              CM.utils.escapeHtml(item.id) +
              '">▸ 展开解答与原书出处（盲测防剧透）</button></div>') +
          "</div>"
        : "") +
      l4LinkedGraphHtml +
      '<div class="l4-inspector-section">' +
      '<div class="note-box-header">' +
      '<span class="l4-sec-label" style="margin:0;">FIELD NOTES // 笔记与附图</span>' +
      '<div style="display:flex;gap:8px;">' +
      '<button type="button" class="plain-link-btn" data-l4-action="add-note-image" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">插图</button>' +
      '<button type="button" class="plain-link-btn" data-l4-action="toggle-note-preview" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '">' +
      (isPreview ? "返回编辑" : "预览公式") +
      "</button>" +
      "</div></div>" +
      (isPreview
        ? '<div class="note-preview math-prose">' +
          (noteText.trim()
            ? CM.render.renderMathMarkdown(noteText, "")
            : '<span style="color:var(--text-muted);">（暂无笔记内容）</span>') +
          "</div>"
        : '<textarea class="note-textarea" data-l4-note-input="' +
          CM.utils.escapeHtml(item.id) +
          '" placeholder="在此记录本题或本定理笔记（支持 Markdown / LaTeX / Ctrl+V 贴图）...">' +
          CM.utils.escapeHtml(noteText) +
          "</textarea>") +
      imgsHtml +
      "</div>";
  }

  function bindHakoniwaEvents() {
    // 1. 左侧 SAO 圆形主控轨
    const rail = document.getElementById("saoActionRail");
    if (rail) {
      rail.addEventListener("click", function (e) {
        const orb = e.target.closest(".sao-orb-btn");
        if (!orb) return;
        const panelId = orb.getAttribute("data-rail-panel");
        const action = orb.getAttribute("data-rail-action");
        if (panelId) {
          CM.ui.openCascadePanel(panelId);
          return;
        }
        if (action === "hub") {
          CM.ui.closeCascadePanel();
          CM.ui.setLayerDepth("hub");
          CM.utils.playSaoSfx("open");
          CM.actions.closeMobileSidebar();
        } else if (action === "graph") {
          CM.ui.closeCascadePanel();
          CM.utils.playSaoSfx("open");
          CM.graph.openGraphModal();
        } else if (action === "dashboard") {
          CM.ui.closeCascadePanel();
          CM.utils.playSaoSfx("open");
          CM.ui.openDashboardModal();
        }
      });
    }

    const mobileRailBtn = document.getElementById("mobileRailToggleBtn");
    const mobileBackdrop = document.getElementById("mobileBackdrop");
    if (mobileRailBtn) {
      mobileRailBtn.addEventListener("click", function () {
        const r = document.getElementById("saoActionRail");
        if (r) r.classList.toggle("mobile-open");
        if (mobileBackdrop) mobileBackdrop.classList.toggle("open");
      });
    }

    // 2. 检索浮板确定直达书桌
    const applyFilterBtn = document.getElementById("applyFilterJumpDeskBtn");
    if (applyFilterBtn) {
      applyFilterBtn.addEventListener("click", function () {
        CM.utils.playSaoSfx("select");
        CM.ui.closeCascadePanel();
        CM.ui.setLayerDepth("desk");
      });
    }

    // 3. 顶部空间面包屑点击
    const crumbNav = document.getElementById("spatialBreadcrumb");
    if (crumbNav) {
      crumbNav.addEventListener("click", function (e) {
        const btn = e.target.closest(".crumb-node");
        if (!btn) return;
        if (btn.getAttribute("data-crumb-depth") === "hub") {
          CM.utils.playSaoSfx("back");
          CM.ui.setLayerDepth("hub");
          return;
        }
        const act = btn.getAttribute("data-crumb-action");
        if (act === "toggle-l2") {
          CM.ui.toggleLayer2Structure();
        } else if (act === "focus-l3") {
          if (CM.state.layer4Open) {
            closeLayer4Drawer();
          }
          const scrollEl = document.getElementById("contentScroll");
          if (scrollEl) scrollEl.scrollTo({ top: 0, behavior: "smooth" });
          CM.utils.playSaoSfx("select");
        } else if (act === "focus-l4") {
          openLayer4Inspector(CM.state.layer4EntryId, CM.state.layer4Tab);
        }
      });
    }

    // 4. Layer 1 楼层箱庭沙盘交互
    const hubResumeBtn = document.getElementById("hubResumeBtn");
    if (hubResumeBtn) {
      hubResumeBtn.addEventListener("click", async function () {
        const last = CM.state.lastVisitedFloor;
        if (!last) return;
        CM.utils.playSaoSfx("select");
        if (last.subject && last.subject !== CM.state.activeSubject) {
          await CM.actions.switchSubject(last.subject);
        }
        CM.actions.switchAppMode(last.mode || CM.state.appMode, {
          practiceNavBy: last.practiceNavBy || "topic",
          selectedTopic: last.selectedTopic || "all",
          selectedChap: last.selectedChap || "all"
        });
        CM.ui.setLayerDepth("desk");
      });
    }

    const hubReviewBtn = document.getElementById("hubReviewQueueBtn");
    if (hubReviewBtn) {
      hubReviewBtn.addEventListener("click", function () {
        CM.utils.playSaoSfx("select");
        CM.state.focusedEntryId = null;
        CM.state.statusFilter = "review";
        CM.state.selectedTopic = "all";
        CM.state.selectedChap = "all";
        CM.state.currentPage = 1;
        CM.ui.syncNavModeButtons();
        CM.ui.renderSidebarFilters();
        CM.ui.setLayerDepth("desk");
      });
    }

    const spireContainer = document.getElementById("hubSpireContainer");
    if (spireContainer) {
      spireContainer.addEventListener("click", function (e) {
        const topicNode = e.target.closest("[data-hub-topic]");
        if (topicNode) {
          CM.utils.playSaoSfx("select");
          CM.state.focusedEntryId = null;
          CM.state.statusFilter = "all";
          CM.state.selectedTopic = topicNode.getAttribute("data-hub-topic") || "all";
          CM.state.selectedStage = "all";
          CM.state.currentPage = 1;
          CM.state.singleIndex = 0;
          CM.ui.syncNavModeButtons();
          CM.ui.renderSidebarFilters();
          CM.ui.renderSubfilterBar();
          CM.ui.setLayerDepth("desk");
          return;
        }
        const chapNode = e.target.closest("[data-hub-chap]");
        if (chapNode) {
          CM.utils.playSaoSfx("select");
          CM.state.focusedEntryId = null;
          CM.state.statusFilter = "all";
          CM.state.selectedChap = chapNode.getAttribute("data-hub-chap") || "all";
          CM.state.selectedSec = "all";
          CM.state.currentPage = 1;
          CM.state.singleIndex = 0;
          CM.ui.syncNavModeButtons();
          CM.ui.renderSidebarFilters();
          CM.ui.renderSubfilterBar();
          CM.ui.setLayerDepth("desk");
        }
      });

      // 悬停楼层节点时高亮关联桥梁连线
      spireContainer.addEventListener("mouseover", function (e) {
        const node = e.target.closest("[data-hub-topic]");
        const mapWrap = document.getElementById("spireMapWrap");
        if (!mapWrap || !node) return;
        const tid = node.getAttribute("data-hub-topic");
        const linkedIds = new Set([tid]);
        mapWrap.querySelectorAll(".spire-bridge-path").forEach(function (p) {
          const f = p.getAttribute("data-from");
          const t = p.getAttribute("data-to");
          const hit = f === tid || t === tid;
          p.classList.toggle("is-active", hit);
          p.classList.toggle("is-dim", !hit);
          if (hit) {
            linkedIds.add(f);
            linkedIds.add(t);
          }
        });
        mapWrap.querySelectorAll("[data-hub-topic]").forEach(function (n) {
          const nid = n.getAttribute("data-hub-topic");
          n.classList.toggle("is-linked", nid !== tid && linkedIds.has(nid));
          n.classList.toggle("is-dim", !linkedIds.has(nid));
        });
      });

      spireContainer.addEventListener("mouseleave", function () {
        const mapWrap = document.getElementById("spireMapWrap");
        if (!mapWrap) return;
        mapWrap.querySelectorAll(".spire-bridge-path").forEach(function (p) {
          p.classList.remove("is-active", "is-dim");
        });
        mapWrap.querySelectorAll("[data-hub-topic]").forEach(function (n) {
          n.classList.remove("is-linked", "is-dim");
        });
      });
    }

    // 5. Layer 02 与 Layer 04 按钮控制
    const returnHubBtn = document.getElementById("returnToHubBtn");
    if (returnHubBtn) {
      returnHubBtn.addEventListener("click", function () {
        CM.utils.playSaoSfx("back");
        CM.ui.setLayerDepth("hub");
      });
    }

    const collapseL2Btn = document.getElementById("collapseLayer2Btn");
    if (collapseL2Btn) {
      collapseL2Btn.addEventListener("click", function () {
        if (CM.state.layer2Floating) {
          CM.state.layer2Floating = false;
          CM.ui.syncLayer2StructurePanel();
          CM.utils.playSaoSfx("back");
        } else {
          CM.state.layer2Collapsed = !CM.state.layer2Collapsed;
          CM.ui.syncLayer2StructurePanel();
          CM.utils.playSaoSfx("select");
        }
      });
    }

    const toggleStructBtn = document.getElementById("toggleStructureBtn");
    if (toggleStructBtn) {
      toggleStructBtn.addEventListener("click", CM.ui.toggleLayer2Structure);
    }

    const scrollDeskEl = document.getElementById("contentScroll");
    if (scrollDeskEl) {
      let scrollRafId = 0;
      scrollDeskEl.addEventListener(
        "scroll",
        function () {
          if (scrollRafId) return;
          scrollRafId = requestAnimationFrame(function () {
            scrollRafId = 0;
            if (CM.state.layer2Floating && scrollDeskEl.scrollTop <= 20) {
              CM.state.layer2Floating = false;
            }
            if (toggleStructBtn) {
              const isScrolledDown = scrollDeskEl.scrollTop > 80;
              toggleStructBtn.classList.toggle("is-active", isScrolledDown ? Boolean(CM.state.layer2Floating) : !CM.state.layer2Collapsed);
            }
          });
        },
        { passive: true }
      );
    }

    const l2Panel = document.getElementById("layer2StructurePanel");
    if (l2Panel) {
      l2Panel.addEventListener("click", function (e) {
        if (
          CM.state.layer2Floating &&
          e.target.closest("[data-skel-jump], [data-jump-topic], [data-stage-filter], [data-sec-filter], [data-practice-topic], [data-framework-topic]")
        ) {
          CM.state.layer2Floating = false;
          CM.ui.syncLayer2StructurePanel();
        }
      });
    }

    const toggleL4Btn = document.getElementById("toggleLayer4Btn");
    if (toggleL4Btn) {
      toggleL4Btn.addEventListener("click", function () {
        if (CM.state.layer4Open) {
          closeLayer4Drawer();
          CM.utils.playSaoSfx("back");
        } else {
          openLayer4Inspector(CM.state.layer4EntryId, CM.state.layer4Tab || "inspector");
        }
      });
    }

    const closeL4Btn = document.getElementById("closeLayer4Btn");
    if (closeL4Btn) {
      closeL4Btn.addEventListener("click", function () {
        closeLayer4Drawer();
        CM.utils.playSaoSfx("back");
      });
    }

    const l4Drawer = document.getElementById("layer4ExtensionDrawer");
    if (l4Drawer) {
      l4Drawer.addEventListener("click", function (e) {
        const tabBtn = e.target.closest("[data-l4-tab]");
        if (tabBtn) {
          CM.state.layer4Tab = tabBtn.getAttribute("data-l4-tab") || "inspector";
          l4Drawer.querySelectorAll("[data-l4-tab]").forEach(function (b) {
            b.classList.toggle("active", b.getAttribute("data-l4-tab") === CM.state.layer4Tab);
          });
          CM.utils.playSaoSfx("select");
          renderLayer4Content();
          return;
        }

        const chainBtn = e.target.closest("[data-l4-open-chain]");
        if (chainBtn) {
          const cid = chainBtn.getAttribute("data-l4-open-chain");
          CM.graph.openGraphModal().then(function () {
            if (cid) CM.graph.selectGraphChain(cid);
          });
          return;
        }

        if (e.target.closest("#l4LaunchFullGraphBtn")) {
          CM.graph.openGraphModal();
          return;
        }

        const thumb = e.target.closest("[data-lightbox-src]");
        if (thumb && !e.target.closest("[data-action='delete-note-image']")) {
          const src = thumb.getAttribute("data-lightbox-src");
          const lbImg = document.getElementById("imageLightboxImg");
          const lbModal = document.getElementById("imageLightboxModal");
          if (src && lbImg && lbModal) {
            lbImg.src = src;
            lbModal.classList.add("open");
          }
          return;
        }

        const delImgBtn = e.target.closest("[data-action='delete-note-image']");
        if (delImgBtn) {
          CM.storage.deleteNoteImage(
            delImgBtn.getAttribute("data-id"),
            delImgBtn.getAttribute("data-img-id"),
            null
          );
          return;
        }

        const stepBtn = e.target.closest("[data-l4-step]");
        if (stepBtn && CM.state.layer4EntryId) {
          const dir = stepBtn.getAttribute("data-l4-step");
          const list = CM.filter.getFilteredEntries();
          const idx = list.findIndex(function (x) {
            return x.id === CM.state.layer4EntryId;
          });
          if (idx >= 0) {
            const nextIdx = dir === "prev" ? idx - 1 : idx + 1;
            if (nextIdx >= 0 && nextIdx < list.length) {
              const targetItem = list[nextIdx];
              CM.utils.playSaoSfx("select");
              openLayer4Inspector(targetItem.id, "inspector");
              const targetPage = Math.floor(nextIdx / CM.state.pageSize) + 1;
              if (targetPage !== CM.state.currentPage) {
                CM.state.currentPage = targetPage;
                CM.ui.renderMainContent();
              }
              setTimeout(function () {
                const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(targetItem.id) + '"]');
                if (cardEl) cardEl.scrollIntoView({ behavior: "smooth", block: "center" });
              }, 30);
            }
          }
          return;
        }

        const jumpEntryBtn = e.target.closest("[data-jump-entry]");
        if (jumpEntryBtn) {
          const targetId = jumpEntryBtn.getAttribute("data-jump-entry");
          if (targetId) {
            if (CM.state.appMode === "practice" && CM.state.practiceLayout === "single") {
              CM.store.setPracticeLayout("list");
            }
            CM.actions.jumpToEntryAnchor(targetId);
            openLayer4Inspector(targetId, "inspector");
          }
          return;
        }

        const l4Act = e.target.closest("[data-l4-action]");
        if (l4Act) {
          const act = l4Act.getAttribute("data-l4-action");
          const eid = l4Act.getAttribute("data-id");
          if (!eid) return;
          if (act === "star") {
            CM.ui.applyToggleStar(eid);
          } else if (act === "mastered") {
            CM.ui.applyMarkMastered(eid);
          } else if (act === "review") {
            CM.ui.applyMarkReview(eid);
          } else if (act === "copy") {
            CM.ui.copyEntryMarkdown(eid);
          } else if (act === "add-note-image") {
            CM.state.pendingNoteImageEntryId = eid;
            const imgInput = document.getElementById("noteImageFileInput");
            if (imgInput) imgInput.click();
          } else if (act === "toggle-note-preview") {
            CM.ui.toggleNotePreview(eid, null);
          } else if (act === "toggle-hint") {
            const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(eid) + '"]');
            const itemObj = CM.state.entryIndex.get(eid);
            if (cardEl && itemObj) {
              CM.ui.toggleCardHint(cardEl, itemObj);
            } else {
              if (CM.state.openHintIds.has(eid)) CM.state.openHintIds.delete(eid);
              else CM.state.openHintIds.add(eid);
              renderLayer4Content();
            }
          } else if (act === "reveal-proof") {
            const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(eid) + '"]');
            const itemObj = CM.state.entryIndex.get(eid);
            if (cardEl && itemObj) {
              if (!CM.state.expandedIds.has(eid)) CM.ui.toggleCardProof(cardEl, itemObj);
              else renderLayer4Content();
            } else {
              CM.state.expandedIds.add(eid);
              renderLayer4Content();
            }
          }
        }
      });

      l4Drawer.addEventListener("input", function (e) {
        const ta = e.target.closest("[data-l4-note-input]");
        if (!ta) return;
        const eid = ta.getAttribute("data-l4-note-input");
        const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(eid) + '"]');
        CM.ui.handleNoteInputDebounced(eid, ta.value, cardEl);
      });

      l4Drawer.addEventListener("paste", function (e) {
        const ta = e.target.closest("[data-l4-note-input]");
        if (!ta) return;
        CM.storage.handleNoteImagePaste(e, ta.getAttribute("data-l4-note-input"), null, "已粘贴笔记附图（点击可放大）");
      });
    }

    const redrawHubBridges = function () {
      if (CM.state.layerDepth === "hub" && CM.filter.isTopicNavActive(CM.state)) {
        const mapWrap = document.getElementById("spireMapWrap");
        const ds = CM.getActiveDataset();
        if (mapWrap && ds) CM.ui.drawSpireBridgeLines(mapWrap, ds.topics || []);
      }
    };

    window.addEventListener("resize", CM.utils.debounce(redrawHubBridges, 120));
    window.addEventListener("columnmath:portal-closed", function () {
      requestAnimationFrame(redrawHubBridges);
    });

    const lvBanner = document.getElementById("saoLevelUpBanner");
    if (lvBanner) {
      lvBanner.addEventListener("click", function () {
        lvBanner.classList.remove("is-show");
        lvBanner.setAttribute("aria-hidden", "true");
        CM.ui.openDashboardModal("profile");
      });
    }
  }


  Object.assign(CM.ui, {
    openLayer4Inspector,
    closeLayer4Drawer,
    syncLayer4StatusDOM,
    renderLayer4Content,
    bindHakoniwaEvents
  });
})();
