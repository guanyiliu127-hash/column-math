/**
 * ui_desk.js — Layer 03 三模式阅读流、单题沉浸流、计时快捷键与卡片定向 DOM 更新
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  const BOILERPLATE_PROOF_PATTERNS = [
    "本结论可由本节前置定义或上方相邻定理直接推得，详见本节配套例题应用。",
    "**提示与解析.** 本题为讲义留作读者同步演练的巩固题，其核心变形与放缩步骤同本节上方紧邻例题及对应定理完全一致，建议对照上方基本公式与方法独立推导验证。",
    "以上小题在原书精选汇编中仅收录题干或已将核心提示融入题目条件，建议结合本节核心定理独立推导，或点击本条目的 PDF 页码直达原书核对。",
    "本节核心公式与方法梳理，详见上方完整讲义表述及下方配套定理与例题。",
    "基本定义与核心概念界定，请结合本节后续定理及典型例题深入理解。",
    "该结论由基本定义或前置定理直接导出（详见本节讲义推导与下方例题应用）。",
    "该结论由基本定义或前置定理直接导出(详见本节讲义推导与下方例题应用).",
    "该条目主要以结论记忆为主，证明细节请参考基础教材或结合相关例题推导。",
    "该条目主要以结论记忆为主,证明细节请参考基础教材或结合相关例题推导.",
    "提示：请结合本节定理与核心方法独立完成推导。",
    "本条为章节核心概念、基本公式或前置性质综述，建议结合下方定理与例题深化理解。"
  ];

  function isBoilerplateSecondary(item) {
    const t = String((item && item.secondary) || "").trim();
    if (!t) return true;
    return BOILERPLATE_PROOF_PATTERNS.indexOf(t) !== -1;
  }

  function buildStructuredProofBodyHtml(item, highlightQuery) {
    const proofs = Array.isArray(item.proofs) && item.proofs.length >= 2 ? item.proofs : null;
    if (!proofs) {
      return (
        '<div class="math-prose">' +
        CM.render.renderMathMarkdown(item.secondary, highlightQuery) +
        "</div>" +
        '<div class="proof-qed" aria-hidden="true">□</div>'
      );
    }

    const hasQuery = Boolean(highlightQuery && String(highlightQuery).trim());
    const savedTab = CM.state.selectedProofTab && CM.state.selectedProofTab.get(item.id);
    const activeTab = hasQuery
      ? "all"
      : (savedTab === "all" || proofs.some(function (p) { return p.id === savedTab; }) ? savedTab : proofs[0].id);

    const preambleHtml = item.proof_preamble
      ? '<div class="proof-preamble math-prose">' +
        CM.render.renderMathMarkdown(item.proof_preamble, highlightQuery) +
        "</div>"
      : "";

    const tabsHtml =
      '<div class="proof-tabs-bar" role="tablist" aria-label="多证法与多解切换">' +
      proofs
        .map(function (p) {
          const isAct = activeTab === p.id;
          return (
            '<button type="button" class="proof-tab-pill' +
            (isAct ? " is-active" : "") +
            '" data-proof-tab="' +
            CM.utils.escapeHtml(p.id) +
            '" data-entry-id="' +
            CM.utils.escapeHtml(item.id) +
            '" role="tab" aria-selected="' +
            (isAct ? "true" : "false") +
            '">' +
            CM.utils.escapeHtml(p.label) +
            "</button>"
          );
        })
        .join("") +
      '<button type="button" class="proof-tab-pill is-compare-pill' +
      (activeTab === "all" ? " is-active" : "") +
      '" data-proof-tab="all" data-entry-id="' +
      CM.utils.escapeHtml(item.id) +
      '" role="tab" aria-selected="' +
      (activeTab === "all" ? "true" : "false") +
      '">全部对比 (' +
      proofs.length +
      ")</button>" +
      "</div>";

    const renderSingleProofPane = function (p, showHeader) {
      const usesItems = (p.uses_ids || [])
        .map(function (uid) { return CM.state.entryIndex.get(uid); })
        .filter(Boolean);
      const usesStrip = usesItems.length
        ? '<div class="proof-uses-strip">' +
          '<span class="proof-uses-kicker">调用依据：</span>' +
          usesItems
            .map(function (kn) {
              return (
                '<button type="button" class="entry-link-chip is-compact" data-jump-entry="' +
                CM.utils.escapeHtml(kn.id) +
                '" title="' +
                CM.utils.escapeHtml(kn.id + " · " + (kn.title || "")) +
                '">' +
                CM.render.renderInlineMathText(kn.frameworkTitle || kn.title || kn.id, "") +
                "</button>"
              );
            })
            .join("") +
          "</div>"
        : "";
      return (
        '<div class="proof-pane-item">' +
        (showHeader ? '<div class="proof-pane-heading">' + CM.utils.escapeHtml(p.label) + "</div>" : "") +
        usesStrip +
        '<div class="math-prose">' +
        CM.render.renderMathMarkdown(p.content, highlightQuery) +
        "</div>" +
        "</div>"
      );
    };

    const screenBodyHtml =
      activeTab === "all"
        ? '<div class="proof-compare-stack">' +
          proofs.map(function (p) { return renderSingleProofPane(p, true); }).join("") +
          "</div>"
        : renderSingleProofPane(
            proofs.find(function (p) { return p.id === activeTab; }) || proofs[0],
            false
          );

    // 打印兜底：当屏幕仅选中单一胶囊时，A4 打印自动平铺全部证法
    const printAllFallbackHtml =
      activeTab !== "all"
        ? '<div class="proof-print-all-only">' +
          proofs.map(function (p) { return renderSingleProofPane(p, true); }).join("") +
          "</div>"
        : "";

    return (
      '<div class="multi-proof-box" data-multi-proof-entry="' +
      CM.utils.escapeHtml(item.id) +
      '">' +
      preambleHtml +
      tabsHtml +
      '<div class="proof-screen-active">' +
      screenBodyHtml +
      "</div>" +
      printAllFallbackHtml +
      '<div class="proof-qed" aria-hidden="true">□</div>' +
      "</div>"
    );
  }

  function buildProofInnerHtml(item, highlightQuery) {
    let html = buildStructuredProofBodyHtml(item, highlightQuery);

    // 若为同类备查题且标注了 duplicate_of，展示直达代表题入口
    if (item.category === "problem" && item.duplicate_of) {
      const targetCore = CM.state.entryIndex.get(item.duplicate_of);
      const targetLabel = targetCore ? targetCore.title : item.duplicate_of;
      html +=
        '<div class="dup-core-ref-row">' +
        '<span>同类例题：</span>' +
        '<button type="button" class="dup-core-link" data-jump-entry="' +
        CM.utils.escapeHtml(item.duplicate_of) +
        '">' +
        CM.utils.escapeHtml(item.duplicate_of) +
        " · " +
        CM.render.renderInlineMathText(targetLabel, "") +
        " →</button></div>";
    }

    // 关联条目（默认折叠于解答/证明区底部，保持阅读清爽）
    const linkSections = [];
    const summaryParts = [];
    if (item.category === "problem") {
      const variants = (CM.state.variantsByCoreId && CM.state.variantsByCoreId.get(item.id)) || [];
      if (variants.length > 0) {
        summaryParts.push(variants.length + " 道同类变式");
        linkSections.push({
          label: "同类变式",
          items: variants.slice(0, 8),
          extraCount: Math.max(0, variants.length - 8)
        });
      }
      const relatedItems = (item.related_ids || [])
        .map(function (rid) { return CM.state.entryIndex.get(rid); })
        .filter(Boolean);
      if (relatedItems.length > 0) {
        summaryParts.push(relatedItems.length + " 道相关题");
        linkSections.push({ label: "跨章相关题", items: relatedItems, extraCount: 0 });
      }
      const knowItems = (item.related_knowledge_ids || [])
        .map(function (kid) { return CM.state.entryIndex.get(kid); })
        .filter(Boolean);
      if (knowItems.length > 0) {
        summaryParts.push(knowItems.length + " 条关联定理");
        linkSections.push({ label: "关联定理", items: knowItems, extraCount: 0 });
      }
    } else if (item.category === "knowledge") {
      const prereqs = (item.uses_ids || [])
        .map(function (uid) { return CM.state.entryIndex.get(uid); })
        .filter(Boolean);
      if (prereqs.length > 0) {
        summaryParts.push(prereqs.length + " 条前置基石");
        linkSections.push({ label: "前置依赖", items: prereqs, extraCount: 0 });
      }
      const refuters = (CM.state.refutersByKnowledgeId && CM.state.refutersByKnowledgeId.get(item.id)) || [];
      if (refuters.length > 0) {
        summaryParts.push(refuters.length + " 条边界反例");
        linkSections.push({
          label: "证伪反例",
          items: refuters.map(function (r) { return r.entry; }),
          extraCount: 0
        });
      }
      const repProbs = (CM.state.problemsByKnowledgeId && CM.state.problemsByKnowledgeId.get(item.id)) || [];
      if (repProbs.length > 0) {
        summaryParts.push(repProbs.length + " 道配套例题");
        linkSections.push({
          label: "配套例题",
          items: repProbs.slice(0, 5),
          extraCount: Math.max(0, repProbs.length - 5)
        });
      }
    }
    if (linkSections.length > 0) {
      html +=
        '<details class="entry-links-details">' +
        '<summary class="entry-links-summary">相关条目 · ' +
        CM.utils.escapeHtml(summaryParts.join(" · ")) +
        "</summary>" +
        '<div class="entry-links-body">' +
        linkSections
          .map(function (sec) {
            return (
              '<div class="entry-link-group">' +
              '<span class="entry-link-group-label">' +
              CM.utils.escapeHtml(sec.label) +
              "：</span>" +
              '<div class="entry-link-chips">' +
              sec.items
                .map(function (target) {
                  const chipMeta =
                    target.category === "problem" && target.sectionId
                      ? "§" + target.sectionId
                      : target.type || "";
                  return (
                    '<button type="button" class="entry-link-chip" data-jump-entry="' +
                    CM.utils.escapeHtml(target.id) +
                    '" title="' +
                    CM.utils.escapeHtml(target.id + " · " + (target.title || "")) +
                    '">' +
                    '<span class="entry-link-chip-id">' +
                    CM.utils.escapeHtml(chipMeta ? chipMeta + " " : "") +
                    "</span>" +
                    CM.render.renderInlineMathText(target.title || target.id, "") +
                    "</button>"
                  );
                })
                .join("") +
              (sec.extraCount > 0
                ? '<span class="entry-link-more">另有 ' + sec.extraCount + " 题</span>"
                : "") +
              "</div></div>"
            );
          })
          .join("") +
        "</div></details>";
    }

    // 刷题模式展开解答后才弱化显露原书出处（支持 v3 多书合并矩阵 merged_sources）+ PDF 链接 + 回跳知识框架
    if (CM.state.appMode === "practice" && item.category === "problem") {
      let originRowInner = "";
      if (Array.isArray(item.merged_sources) && item.merged_sources.length > 1) {
        const srcListHtml = item.merged_sources
          .map(function (ms) {
            const origHtml = ms.origin ? "（" + CM.pdf.linkifyOriginPdfPages(ms.origin, item.chapterPdfFile) + "）" : "";
            return (
              '<span class="merged-src-item">' +
              CM.utils.escapeHtml(ms.sourceLabel || "") +
              (ms.title ? " · " + CM.utils.escapeHtml(ms.title) : "") +
              origHtml +
              "</span>"
            );
          })
          .join("");
        originRowInner =
          '<div class="merged-sources-block">' +
          '<span class="merged-sources-kicker">收录于 ' + item.merged_sources.length + " 本教材</span>" +
          srcListHtml +
          "</div>";
      } else {
        const originParts = [CM.utils.escapeHtml(item.sourceLabel), CM.render.renderInlineMathText(item.chapterTitle + " " + item.sectionTitle, "")];
        if (item.origin) {
          originParts.push(CM.pdf.linkifyOriginPdfPages(item.origin, item.chapterPdfFile));
        }
        originRowInner = "<span>出处：" + originParts.join(" · ") + "</span>";
      }
      const provBadge =
        item.solution_provenance === "multi_book_merged"
          ? '<span class="prov-badge is-merged">多解参考</span>'
          : "";
      html +=
        '<div class="practice-origin-revealed">' +
        '<div class="practice-origin-main">' +
        originRowInner +
        provBadge +
        "</div>" +
        (item.topicId
          ? '<button type="button" class="jump-knowledge-btn" data-framework-topic="' +
            CM.utils.escapeHtml(item.topicId) +
            '">前往知识库：' +
            CM.utils.escapeHtml(item.topicTitle || "知识脉络") +
            " →</button>"
          : "") +
        "</div>";
    }

    // 卡片内手动调整难度（L1–L5）与所属考点
    if (item.category === "problem") {
      const dsCur = CM.getActiveDataset();
      const allKps = (dsCur && Array.isArray(dsCur.kps)) ? dsCur.kps : [];
      const curLv = item.difficulty_level || "";
      const lvBtnsHtml = (CM.cfg.V3_DIFF_LEVELS || ["L1", "L2", "L3", "L4", "L5"])
        .map(function (lv) {
          const act = curLv === lv ? " active" : "";
          return (
            '<button type="button" class="v3-ov-lv-btn lvl-' +
            lv.toLowerCase() +
            act +
            '" data-action="v3-override-level" data-id="' +
            CM.utils.escapeHtml(item.id) +
            '" data-level="' +
            lv +
            '">' +
            lv +
            "</button>"
          );
        })
        .join("");
      const kpOptsHtml =
        allKps.length > 0
          ? '<select class="v3-ov-kp-select" data-action="v3-override-kp" data-id="' +
            CM.utils.escapeHtml(item.id) +
            '" aria-label="修改所属考点">' +
            '<option value="">（保持当前考点）</option>' +
            allKps
              .map(function (k) {
                const sel = item.primary_kp === k.kp_id ? " selected" : "";
                return (
                  '<option value="' +
                  CM.utils.escapeHtml(k.kp_id) +
                  '"' +
                  sel +
                  ">" +
                  CM.utils.escapeHtml(k.title) +
                  "</option>"
                );
              })
              .join("") +
            "</select>"
          : "";
      const rubLine =
        item.difficulty_rubric && item.difficulty_rubric.rationale
          ? '<div class="v3-rubric-note">' +
            CM.utils.escapeHtml(item.difficulty_rubric.rationale) +
            "</div>"
          : "";
      html +=
        '<details class="v3-override-details">' +
        '<summary class="v3-override-summary">调整难度或考点（' +
        CM.utils.escapeHtml(curLv || item.difficulty || "未分级") +
        "）</summary>" +
        '<div class="v3-override-body">' +
        rubLine +
        '<div class="v3-override-row">' +
        '<span class="v3-ov-label">难度</span>' +
        '<div class="v3-ov-lv-group">' + lvBtnsHtml + "</div>" +
        kpOptsHtml +
        "</div></div></details>";
    }
    return html;
  }

  function buildNoteDrawerHtml(item) {
    const id = item.id;
    if (!CM.state.openNoteIds.has(id)) return "";
    const noteText = CM.state.userProgress.notes[id] || "";
    const noteImgs = Array.isArray(CM.state.userProgress.noteImages[id]) ? CM.state.userProgress.noteImages[id] : [];
    const hasNote = Boolean(noteText.trim());
    const isNotePreview = CM.state.previewNoteIds.has(id);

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
                CM.utils.escapeHtml(id) +
                '" data-img-id="' +
                CM.utils.escapeHtml(im.id) +
                '" title="删除附图">×</button>' +
                "</div>"
              );
            })
            .join("") +
          "</div>"
        : "";

    return (
      '<div class="card-note-box">' +
      '<div class="note-box-header">' +
      "<span>个人笔记（支持 Markdown、LaTeX 与 Ctrl+V 贴图）</span>" +
      '<div style="display:flex;gap:10px;">' +
      '<button type="button" class="plain-link-btn" data-action="add-note-image" data-id="' +
      CM.utils.escapeHtml(id) +
      '">插图</button>' +
      '<button type="button" class="plain-link-btn" data-action="toggle-note-preview" data-id="' +
      CM.utils.escapeHtml(id) +
      '">' +
      (isNotePreview ? "返回编辑" : "预览公式") +
      "</button>" +
      '<button type="button" class="plain-link-btn" data-action="toggle-note" data-id="' +
      CM.utils.escapeHtml(id) +
      '">收起</button>' +
      "</div></div>" +
      (isNotePreview
        ? '<div class="note-preview math-prose">' +
          (hasNote
            ? CM.render.renderMathMarkdown(noteText, "")
            : noteImgs.length > 0
              ? ""
              : '<span style="color:var(--text-muted);">（暂无内容）</span>') +
          "</div>"
        : '<textarea class="note-textarea" data-note-input="' +
          CM.utils.escapeHtml(id) +
          '" placeholder="记录易错点、一题多解或直接 Ctrl+V 粘贴手写草稿截图（支持 $...$ 与 $$...$$）...">' +
          CM.utils.escapeHtml(noteText) +
          "</textarea>") +
      imgsHtml +
      "</div>"
    );
  }

  function buildCardHtml(item, highlightQuery, opts) {
    const options = opts || {};
    const hasSecondary = Boolean(item.secondary && item.secondary.trim());
    const effHint = CM.filter && typeof CM.filter.getEffectiveHint === "function"
      ? CM.filter.getEffectiveHint(item)
      : (item.category === "problem" && item.hint && item.hint.trim() ? { text: item.hint.trim(), inheritedFrom: null } : null);
    const hasHint = Boolean(effHint);
    const isHintOpen = hasHint && CM.state.openHintIds && CM.state.openHintIds.has(item.id);
    const isExpanded =
      options.forceExpand != null
        ? options.forceExpand
        : CM.state.expandAllOnPage || CM.state.expandedIds.has(item.id);
    const isStarred = Boolean(CM.state.userProgress.starred[item.id]);
    const itemStatus = CM.state.userProgress.status[item.id] || "";
    const hasNote = CM.storage.hasEntryNote(item.id);
    const tier = item.knowledgeTier || (item.category === "problem" ? "problem" : "theorem");

    const isFrameworkMode = !options.forceBookMeta && CM.state.appMode === "framework";
    const isPracticeMode = !options.forceBookMeta && CM.state.appMode === "practice";

    // 顶部一行 12px 浅灰元数据：
    // - 知识库模式：彻底去书目去页码，只保留 专题 · 逻辑阶段 · 角色类型
    // - 刷题模式：收起解答前隐去书目来源与原书页码，避免题源偏见，只留 专题/章 · 类型 · 难度
    // - 书本模式：完整保留来源、章节点位与 PDF 直达链接
    const isV3Problem = item.category === "problem" && Boolean(item.difficulty_level);
    const v3LvMeta = isV3Problem && CM.cfg.V3_DIFF_META ? CM.cfg.V3_DIFF_META[item.difficulty_level] : null;
    const v3BadgesHtml = isV3Problem
      ? '<span class="v3-lvl-badge ' +
        CM.utils.escapeHtml(v3LvMeta ? v3LvMeta.cls : "") +
        '" title="' +
        CM.utils.escapeHtml(v3LvMeta ? v3LvMeta.label : item.difficulty_level) +
        '">' +
        CM.utils.escapeHtml(item.difficulty_level) +
        "</span>" +
        (item.difficulty_rubric && item.difficulty_rubric.computation_load === "高"
          ? '<span class="v3-comp-badge" title="计算步骤较繁琐">计算较繁</span>'
          : "") +
        (item.role === "variant"
          ? '<span class="tier-micro-label">变式</span>'
          : "")
      : "";
    const tierMicroHtml = isV3Problem
      ? v3BadgesHtml
      : item.category === "problem" && item.tier && CM.cfg.PROBLEM_TIER_MICRO_LABELS && CM.cfg.PROBLEM_TIER_MICRO_LABELS[item.tier]
        ? '<span class="tier-micro-label">' +
          CM.utils.escapeHtml(CM.cfg.PROBLEM_TIER_MICRO_LABELS[item.tier]) +
          "</span>"
        : "";

    let metaSegments = [];
    if (isFrameworkMode) {
      if (item.kpTitle) {
        metaSegments.push(CM.utils.escapeHtml(item.kpTitle));
      } else if (item.topicStage) {
        metaSegments.push(CM.render.renderInlineMathText(item.topicStage, ""));
      } else if (item.topicTitle) {
        metaSegments.push(CM.utils.escapeHtml(item.topicTitle));
      }
      metaSegments.push(CM.utils.escapeHtml(item.type));
    } else if (isPracticeMode) {
      if (item.kpTitle) {
        metaSegments.push(CM.utils.escapeHtml(item.kpTitle));
      } else {
        metaSegments.push(
          CM.state.practiceNavBy === "topic" && item.topicTitle
            ? CM.utils.escapeHtml(item.topicTitle)
            : CM.render.renderInlineMathText(item.chapterTitle, "")
        );
      }
      if (isV3Problem) {
        metaSegments.push(CM.utils.escapeHtml(v3LvMeta ? v3LvMeta.label : item.difficulty_level));
        if (item.merged_sources && item.merged_sources.length > 1) {
          metaSegments.push(item.merged_sources.length + " 书收录");
        }
      } else {
        metaSegments.push(CM.utils.escapeHtml(item.type));
        if (item.difficulty) metaSegments.push(CM.utils.escapeHtml(item.difficulty));
      }
    } else {
      metaSegments = [CM.utils.escapeHtml(item.sourceLabel), CM.utils.escapeHtml(item.type)];
      if (isV3Problem) metaSegments.push(CM.utils.escapeHtml(item.difficulty_level));
      else if (item.difficulty) metaSegments.push(CM.utils.escapeHtml(item.difficulty));
      metaSegments.push(CM.render.renderInlineMathText(item.sectionTitle || item.chapterTitle, ""));
      if (item.origin) {
        metaSegments.push(CM.pdf.linkifyOriginPdfPages(item.origin, item.chapterPdfFile));
      }
    }

    const statusMetaHtml = CM.render.buildStatusMetaHtml(item.id);
    const numPrefix = options.paperIndex != null ? "第 " + options.paperIndex + " 题 · " : "";
    const displayTitle = isFrameworkMode
      ? item.frameworkTitle || item.title
      : isPracticeMode && item.semantic_title
        ? item.semantic_title
        : item.title;
    let tierPrefixHtml = "";
    const rawTitleTrim = String(displayTitle || "").trim();
    if (tier === "proposition" && rawTitleTrim.indexOf("命题") !== 0) {
      tierPrefixHtml = '<span class="tier-prefix">命题 ·</span>';
    } else if (tier === "lemma" && rawTitleTrim.indexOf("引理") !== 0) {
      tierPrefixHtml = '<span class="tier-prefix">引理 ·</span>';
    } else if (tier === "corollary" && rawTitleTrim.indexOf("推论") !== 0) {
      tierPrefixHtml = '<span class="tier-prefix">推论 ·</span>';
    }

    const toggleOpenText = "▾ 收起";
    const toggleClosedText = isBoilerplateSecondary(item)
      ? "▸ 提示"
      : (Array.isArray(item.proofs) && item.proofs.length >= 2
          ? ("▸ " + (item.category === "knowledge" ? "多证法 (" : "多解法 (") + item.proofs.length + ")")
          : (item.category === "knowledge" ? "▸ 证明" : "▸ 解答"));

    const tagsHtml =
      Array.isArray(item.method_tags) && item.method_tags.length > 0
        ? item.method_tags
            .map(function (mt) {
              return '<span class="tag-link method-tag-pill" data-method-tag="' + CM.utils.escapeHtml(mt) + '">' + CM.utils.escapeHtml(mt) + "</span>";
            })
            .join("")
        : (item.tags || [])
            .map(function (tg) {
              return '<span class="tag-link" data-tag-click="' + CM.utils.escapeHtml(tg) + '">#' + CM.utils.escapeHtml(tg) + "</span>";
            })
            .join("");

    const motherVariants =
      item.category === "problem" && item.role !== "variant" && CM.state.variantsByCoreId
        ? CM.state.variantsByCoreId.get(item.id) || []
        : [];
    const isVariantsOpen = motherVariants.length > 0 && CM.state.openVariantGroups && CM.state.openVariantGroups.has(item.id);
    const variantToggleBtnHtml =
      motherVariants.length > 0 && isPracticeMode && !CM.state.showVariantsInList
        ? '<button type="button" class="toggle-hint-link variant-family-btn' +
          (isVariantsOpen ? " is-open" : "") +
          '" data-action="toggle-variants-drawer" data-id="' +
          CM.utils.escapeHtml(item.id) +
          '" title="展开同类变式加练">' +
          (isVariantsOpen ? "▾ 收起变式 (" : "▸ 同类变式 (") +
          motherVariants.length +
          ")</button>"
        : "";

    const motherJumpId = item.canonical_id || item.duplicate_of;
    const dupQuickBtnHtml =
      item.category === "problem" && motherJumpId
        ? '<button type="button" class="toggle-hint-link dup-inline-btn" data-jump-entry="' +
          CM.utils.escapeHtml(motherJumpId) +
          '" title="查看对应的代表例题">↗ 代表例题</button>'
        : "";

    const actionLeftHtml =
      (hasSecondary
        ? '<button type="button" class="toggle-proof-link' +
          (isExpanded ? " is-open" : "") +
          '" data-action="toggle-proof" data-id="' +
          CM.utils.escapeHtml(item.id) +
          '">' +
          (isExpanded ? toggleOpenText : toggleClosedText) +
          "</button>"
        : "") +
      (hasHint
        ? '<button type="button" class="toggle-hint-link' +
          (isHintOpen ? " is-open" : "") +
          '" data-action="toggle-hint" data-id="' +
          CM.utils.escapeHtml(item.id) +
          '" title="查看思路提示">' +
          (isHintOpen ? "▾ 收起提示" : "▸ 思路提示") +
          "</button>"
        : "") +
      variantToggleBtnHtml +
      dupQuickBtnHtml;

    const actionRowHtml =
      actionLeftHtml || tagsHtml
        ? '<div class="entry-action-row">' +
          '<div class="entry-action-left">' +
          actionLeftHtml +
          "</div>" +
          '<div class="entry-tags">' +
          tagsHtml +
          "</div></div>"
        : "";

    const hintSectionHtml = hasHint
      ? '<div class="card-hint-box' +
        (isHintOpen ? " expanded" : "") +
        '" data-hint-box="1">' +
        '<span class="card-hint-kicker">' +
        (effHint.inheritedFrom
          ? "思路提示 · 参考例题"
          : "思路提示") +
        "</span>" +
        '<div class="card-hint-text">' +
        CM.render.renderMathMarkdown(effHint.text, highlightQuery) +
        "</div></div>"
      : "";

    const proofSectionHtml = hasSecondary
      ? '<div class="card-proof-wrapper' +
        (isExpanded ? " expanded" : "") +
        '">' +
        '<div class="card-proof-inner">' +
        (isExpanded
          ? '<div class="card-proof-content">' + buildProofInnerHtml(item, highlightQuery) + "</div>"
          : '<div class="card-proof-content" data-lazy-proof="1"></div>') +
        "</div></div>"
      : "";

    const isL4Focused = CM.state.layer4Open && CM.state.layer4EntryId === item.id;
    const dwBoost = CM.tutor && typeof CM.tutor.getWeaknessBoostMap === "function"
      ? (CM.tutor.getWeaknessBoostMap()[item.id] || 0)
      : 0;
    const dwMetaHtml = dwBoost > 0
      ? '<span class="meta-sep">·</span><span class="card-dw-indicator" title="错因档案中有待巩固薄弱点"><span class="tutor-dot is-review"></span>待巩固</span>'
      : "";

    const variantDrawerHtml =
      isVariantsOpen && motherVariants.length > 0
        ? '<div class="variant-family-drawer">' +
          '<div class="variant-drawer-head">同类变式练习</div>' +
          motherVariants
            .map(function (v) {
              const vTitle = v.semantic_title || v.title || v.id;
              const vLv = v.difficulty_level || v.difficulty || "";
              const vMastered = CM.state.userProgress.status[v.id] === "mastered";
              return (
                '<div class="variant-drawer-item">' +
                (vLv ? '<span class="v3-lvl-badge ' + (v.difficulty_level ? "lvl-" + v.difficulty_level.toLowerCase() : "") + '">' + CM.utils.escapeHtml(vLv) + "</span>" : "") +
                '<button type="button" class="variant-drawer-link" data-jump-entry="' +
                CM.utils.escapeHtml(v.id) +
                '">' +
                CM.render.renderInlineMathText(vTitle, "") +
                "</button>" +
                (vMastered ? '<span class="variant-done-dot">✓</span>' : "") +
                "</div>"
              );
            })
            .join("") +
          "</div>"
        : "";

    return (
      '<article class="entry-item math-card tier-' +
      CM.utils.escapeHtml(tier) +
      (isL4Focused ? " is-l4-focused" : "") +
      '" data-entry-id="' +
      CM.utils.escapeHtml(item.id) +
      '">' +
      '<div class="entry-top-row">' +
      '<div class="entry-meta-line">' +
      metaSegments.join('<span class="meta-sep">·</span>') +
      '<span class="srs-badge-slot">' +
      (statusMetaHtml ? '<span class="meta-sep">·</span>' + statusMetaHtml : "") +
      "</span>" +
      (dwMetaHtml ? '<span class="dw-badge-slot">' + dwMetaHtml + "</span>" : "") +
      "</div>" +
      '<div class="entry-tools">' +
      '<button type="button" class="icon-tool-btn' +
      (isStarred ? " is-active active-star" : "") +
      '" data-action="star" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="收藏">' +
      (isStarred ? "★" : "☆") +
      "</button>" +
      '<button type="button" class="icon-tool-btn' +
      (itemStatus === "mastered" ? " is-active active-mastered" : "") +
      '" data-action="mastered" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="标记掌握 (SRS 1→3→7→15→30天)">✓</button>' +
      '<button type="button" class="icon-tool-btn' +
      (itemStatus === "review" ? " is-active active-review" : "") +
      '" data-action="review" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="加入待复盘队列">↻</button>' +
      '<button type="button" class="icon-tool-btn' +
      (hasNote ? " is-active active-note" : "") +
      '" data-action="toggle-note" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="个人笔记与附图">✎</button>' +
      '<button type="button" class="icon-tool-btn' +
      (isL4Focused ? " is-active" : "") +
      '" data-action="open-layer4" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="在 Layer 04 侧挂窗对照详览与笔记">◫</button>' +
      '<button type="button" class="icon-tool-btn" data-action="copy" data-id="' +
      CM.utils.escapeHtml(item.id) +
      '" title="复制 Markdown 与 LaTeX 源码">⎘</button>' +
      "</div>" +
      "</div>" +
      '<h3 class="entry-title">' +
      CM.utils.escapeHtml(numPrefix) +
      tierPrefixHtml +
      CM.render.renderInlineMathText(displayTitle, highlightQuery) +
      tierMicroHtml +
      "</h3>" +
      '<div class="entry-body' +
      (hasSecondary ? "" : " no-proof") +
      '"' +
      (hasSecondary ? ' data-body-toggle="1" title="点击空白处展开/收起解答"' : "") +
      ">" +
      '<div class="math-prose">' +
      CM.render.renderMathMarkdown(item.primary, highlightQuery) +
      "</div>" +
      "</div>" +
      actionRowHtml +
      hintSectionHtml +
      variantDrawerHtml +
      proofSectionHtml +
      buildNoteDrawerHtml(item) +
      "</article>"
    );
  }

  function resetSinglePracticeTimer() {
    if (CM.state.singleTimerHandle) {
      clearInterval(CM.state.singleTimerHandle);
      CM.state.singleTimerHandle = null;
    }
    CM.state.singleTimerRunning = false;
    CM.state.singleTimerSec = 0;
    const disp = document.getElementById("singleTimerDisplay");
    if (disp) disp.textContent = "00:00";
    const btn = document.getElementById("singleTimerToggleBtn");
    if (btn) btn.textContent = "计时自测";
  }

  function toggleSinglePracticeTimer() {
    if (CM.state.singleTimerRunning) {
      clearInterval(CM.state.singleTimerHandle);
      CM.state.singleTimerHandle = null;
      CM.state.singleTimerRunning = false;
    } else {
      CM.state.singleTimerRunning = true;
      CM.state.singleTimerHandle = setInterval(function () {
        CM.state.singleTimerSec++;
        const disp = document.getElementById("singleTimerDisplay");
        if (disp) disp.textContent = CM.utils.formatTimer(CM.state.singleTimerSec);
      }, 1000);
    }
    const btn = document.getElementById("singleTimerToggleBtn");
    if (btn) btn.textContent = CM.state.singleTimerRunning ? "暂停计时" : "继续计时";
  }

  function syncToolbarModeUI() {
    const layoutToggle = document.getElementById("practiceLayoutToggle");
    const expandAllBtn = document.getElementById("toggleExpandAllBtn");
    const isSingle = CM.state.appMode === "practice" && CM.state.practiceLayout === "single";

    if (layoutToggle) {
      layoutToggle.style.display = CM.state.appMode === "practice" ? "inline-flex" : "none";
      layoutToggle.querySelectorAll("[data-playout]").forEach(function (b) {
        b.classList.toggle("active", b.getAttribute("data-playout") === CM.state.practiceLayout);
      });
    }
    if (expandAllBtn) {
      expandAllBtn.style.display = isSingle ? "none" : "";
      expandAllBtn.textContent = CM.state.expandAllOnPage ? "全部收起" : "全部展开";
    }
  }

  function renderMainContent() {
    const filtered = CM.filter.getFilteredEntries();
    const totalFiltered = filtered.length;

    const cfg = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject];
    const ds = CM.getActiveDataset();

    syncToolbarModeUI();

    const crumbEl = document.getElementById("activeBreadcrumb");
    let crumbText = "";
    if (crumbEl) {
      const modeTitleMap = {
        practice: "刷题模式",
        framework: "知识库模式",
        book: "融合书本模式"
      };
      const statusNames = {
        all: "",
        unmastered: "未掌握",
        starred: "重点收藏",
        review: "待复盘",
        mastered: "已掌握",
        notes: "个人笔记"
      };
      const parts = [cfg.shortName, CM.state.focusedEntryId ? "单条定位" : modeTitleMap[CM.state.appMode] || "知识库模式"];
      if (!CM.state.focusedEntryId) {
        if (CM.state.statusFilter !== "all" && statusNames[CM.state.statusFilter]) {
          parts.push(statusNames[CM.state.statusFilter]);
        }
        if (CM.filter.isTopicNavActive(CM.state) && CM.state.selectedTopic !== "all") {
          const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
          if (tp) parts.push(tp.title);
        } else if (!CM.filter.isTopicNavActive(CM.state) && CM.state.selectedChap !== "all") {
          const ch = ds.chapterMap.get(CM.state.selectedChap);
          if (ch) parts.push(ch.title);
        }
        if (!CM.filter.isTopicNavActive(CM.state) && CM.state.selectedSec !== "all") parts.push("§" + CM.state.selectedSec);
      }
      if (CM.state.searchQuery.trim()) parts.push("「" + CM.state.searchQuery.trim() + "」");
      crumbText = parts.join(" · ");
      crumbEl.textContent = crumbText;
    }

    const printHeader = document.getElementById("printSheetHeader");
    if (printHeader) {
      printHeader.textContent = crumbText + "（共 " + totalFiltered + " 条）";
    }

    const statsBadge = document.getElementById("resultStatsBadge");
    if (statsBadge) {
      statsBadge.textContent = totalFiltered + (CM.state.appMode === "practice" ? " 题" : " 条");
    }
    const deskBadge = document.getElementById("deskHitBadge");
    if (deskBadge) {
      deskBadge.textContent = totalFiltered + (CM.state.appMode === "practice" ? " 题" : " 条");
    }

    CM.ui.renderChapterOverview();
    CM.ui.syncLayer2StructurePanel();
    CM.ui.renderSpatialBreadcrumb();
    if (CM.state.layerDepth === "hub") {
      CM.ui.renderLayer1Hub();
    }

    const container = document.getElementById("cardsContainer");
    const paginationBar = document.getElementById("paginationBar");
    if (!container) return;

    if (totalFiltered === 0) {
      if (paginationBar) paginationBar.style.display = "none";
      container.innerHTML =
        '<div class="empty-state">' +
        "<h3>当前条件下暂无匹配条目</h3>" +
        "<p>可尝试清空检索词，或放宽状态、来源、类型与专题筛选。</p>" +
        '<button type="button" class="ghost-btn primary-text" id="resetFiltersEmptyBtn">重置全部筛选</button>' +
        "</div>";
      const resetEmpty = document.getElementById("resetFiltersEmptyBtn");
      if (resetEmpty) resetEmpty.addEventListener("click", CM.ui.resetAllFilters);
      return;
    }

    // 沉浸单题流模式（仅模式一且选定单题流；从图谱/记忆聚焦特定条目时退回常规卡片以防定理被包进刷题试炼场）
    if (CM.state.appMode === "practice" && CM.state.practiceLayout === "single" && !CM.state.focusedEntryId) {
      if (paginationBar) paginationBar.style.display = "none";
      if (CM.state.singleIndex < 0) CM.state.singleIndex = 0;
      if (CM.state.singleIndex >= totalFiltered) CM.state.singleIndex = totalFiltered - 1;
      const curItem = filtered[CM.state.singleIndex];
      const q = CM.state.searchQuery.trim();

      container.innerHTML =
        '<div class="single-practice-shell">' +
        '<div class="single-practice-topbar">' +
        '<span class="single-progress-text">第 ' +
        (CM.state.singleIndex + 1) +
        " / " +
        totalFiltered +
        " 题</span>" +
        '<div class="single-topbar-controls">' +
        '<button type="button" class="ghost-btn" id="singleTimerToggleBtn">' +
        (CM.state.singleTimerRunning ? "暂停计时" : "计时自测") +
        "</button>" +
        '<span class="timer-display" id="singleTimerDisplay">' +
        CM.utils.formatTimer(CM.state.singleTimerSec) +
        "</span>" +
        '<button type="button" class="ghost-btn" id="singleTimerResetBtn">清零</button>' +
        (curItem.topicId
          ? '<button type="button" class="jump-knowledge-btn" data-framework-topic="' +
            CM.utils.escapeHtml(curItem.topicId) +
            '">关联专题：' +
            CM.utils.escapeHtml(curItem.topicTitle || "知识库") +
            " →</button>"
          : "") +
        "</div></div>" +
        buildCardHtml(curItem, q, { singleFlow: true }) +
        '<div class="single-practice-bottombar">' +
        '<div class="single-bottom-actions">' +
        '<button type="button" class="ghost-btn" id="singlePrevBtn"' +
        (CM.state.singleIndex <= 0 ? " disabled" : "") +
        ">← 上一题</button>" +
        '<button type="button" class="ghost-btn" id="singleToggleProofBtn">显示/收起解答 (Space)</button>' +
        "</div>" +
        '<div class="single-bottom-actions">' +
        '<button type="button" class="ghost-btn" id="singleMasterNextBtn">✓ 掌握并下一题 (1)</button>' +
        '<button type="button" class="ghost-btn" id="singleReviewNextBtn">↻ 待复盘并下一题 (2)</button>' +
        '<button type="button" class="ghost-btn primary-text" id="singleNextBtn"' +
        (CM.state.singleIndex >= totalFiltered - 1 ? " disabled" : "") +
        ">下一题 →</button>" +
        "</div></div></div>";
      return;
    }

    if (paginationBar) paginationBar.style.display = "";

    const totalPages = Math.max(1, Math.ceil(totalFiltered / CM.state.pageSize));
    if (CM.state.currentPage > totalPages) CM.state.currentPage = totalPages;
    const startIdx = (CM.state.currentPage - 1) * CM.state.pageSize;
    const pageItems = filtered.slice(startIdx, startIdx + CM.state.pageSize);

    const q = CM.state.searchQuery.trim();
    container.innerHTML = pageItems
      .map(function (item) {
        return buildCardHtml(item, q);
      })
      .join("");

    const pageInfo = document.getElementById("paginationInfo");
    if (pageInfo) {
      pageInfo.textContent =
        "第 " +
        CM.state.currentPage +
        " / " +
        totalPages +
        " 页 · " +
        (totalFiltered ? startIdx + 1 : 0) +
        "–" +
        Math.min(startIdx + CM.state.pageSize, totalFiltered) +
        " / " +
        totalFiltered;
    }

    const prevBtn = document.getElementById("prevPageBtn");
    const nextBtn = document.getElementById("nextPageBtn");
    if (prevBtn) prevBtn.disabled = CM.state.currentPage <= 1;
    if (nextBtn) nextBtn.disabled = CM.state.currentPage >= totalPages;
  }

  function toggleCardHint(cardEl, item) {
    if (!cardEl || !item || !item.hint) return;
    const box = cardEl.querySelector('[data-hint-box="1"]');
    const btn = cardEl.querySelector('[data-action="toggle-hint"]');
    if (!box || !btn) return;
    const isNowOpen = !box.classList.contains("expanded");
    box.classList.toggle("expanded", isNowOpen);
    btn.classList.toggle("is-open", isNowOpen);
    btn.textContent = isNowOpen ? "▾ 收起提示" : "▸ 思路提示";
    if (isNowOpen) CM.state.openHintIds.add(item.id);
    else CM.state.openHintIds.delete(item.id);
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === item.id) {
      CM.ui.renderLayer4Content();
    }
  }

  function toggleCardProof(cardEl, item) {
    if (!cardEl || !item) return;
    const wrap = cardEl.querySelector(".card-proof-wrapper");
    const btn = cardEl.querySelector('[data-action="toggle-proof"]');
    if (!wrap || !btn) return;

    const isNowOpen = !wrap.classList.contains("expanded");
    if (isNowOpen) {
      const contentEl = wrap.querySelector(".card-proof-content");
      if (contentEl && contentEl.getAttribute("data-lazy-proof") === "1") {
        const hl = CM.state.searchQuery.trim();
        contentEl.innerHTML = buildProofInnerHtml(item, hl);
        contentEl.removeAttribute("data-lazy-proof");
      }
      wrap.classList.add("expanded");
      btn.classList.add("is-open");
      CM.state.expandedIds.add(item.id);
      btn.textContent = "▾ 收起";
    } else {
      wrap.classList.remove("expanded");
      btn.classList.remove("is-open");
      CM.state.expandedIds.delete(item.id);
      btn.textContent = isBoilerplateSecondary(item)
        ? "▸ 提示"
        : item.category === "knowledge"
          ? "▸ 证明"
          : "▸ 解答";
    }
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === item.id) {
      CM.ui.renderLayer4Content();
    }
  }

  function syncCardNoteUI(cardEl, item) {
    if (!cardEl || !item) return;
    const id = item.id;
    const hasNote = CM.storage.hasEntryNote(id);
    const noteBtn = cardEl.querySelector('[data-action="toggle-note"]');
    if (noteBtn) {
      noteBtn.classList.toggle("is-active", hasNote);
      noteBtn.classList.toggle("active-note", hasNote);
    }

    const existingBox = cardEl.querySelector(".card-note-box");
    if (CM.state.openNoteIds.has(id)) {
      const temp = document.createElement("div");
      temp.innerHTML = buildNoteDrawerHtml(item);
      const freshBox = temp.firstElementChild;
      if (existingBox && freshBox) existingBox.replaceWith(freshBox);
      else if (freshBox) cardEl.appendChild(freshBox);
    } else if (existingBox) {
      existingBox.remove();
    }
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === id) {
      CM.ui.renderLayer4Content();
    }
  }

  function syncCardStatusDOM(id) {
    const isStarred = Boolean(CM.state.userProgress.starred[id]);
    const st = CM.state.userProgress.status[id] || "";
    const statusHtml = CM.render.buildStatusMetaHtml(id);

    document.querySelectorAll('.entry-item[data-entry-id="' + CSS.escape(id) + '"]').forEach(function (card) {
      const starBtn = card.querySelector('[data-action="star"]');
      if (starBtn) {
        starBtn.classList.toggle("is-active", isStarred);
        starBtn.classList.toggle("active-star", isStarred);
        starBtn.textContent = isStarred ? "★" : "☆";
      }
      const masBtn = card.querySelector('[data-action="mastered"]');
      if (masBtn) {
        masBtn.classList.toggle("is-active", st === "mastered");
        masBtn.classList.toggle("active-mastered", st === "mastered");
      }
      const revBtn = card.querySelector('[data-action="review"]');
      if (revBtn) {
        revBtn.classList.toggle("is-active", st === "review");
        revBtn.classList.toggle("active-review", st === "review");
      }
      const srsSlot = card.querySelector(".srs-badge-slot");
      if (srsSlot) {
        srsSlot.innerHTML = statusHtml ? '<span class="meta-sep">·</span>' + statusHtml : "";
      }
    });
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === id) {
      if (typeof CM.ui.syncLayer4StatusDOM === "function") {
        CM.ui.syncLayer4StatusDOM(id);
      } else {
        CM.ui.renderLayer4Content();
      }
    }
  }

  function applyMarkMastered(id) {
    const now = Date.now();
    const item = CM.state.entryIndex.get(id);
    const curStatus = CM.state.userProgress.status[id];
    const prevMeta = CM.state.userProgress.reviewMeta[id];
    const wasDue = CM.render.isItemDueNow(id, now);
    const prevEntryExp =
      CM.progression && item
        ? CM.progression.getEntryEarnedExp(item, CM.state.userProgress.status, CM.state.userProgress.reviewMeta)
        : 0;
    const beforeSnap =
      CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
        ? CM.progression.computeProgressionSnapshot(true)
        : null;

    if (curStatus === "mastered" && !wasDue) {
      delete CM.state.userProgress.status[id];
      delete CM.state.userProgress.reviewMeta[id];
      if (CM.progression && typeof CM.progression.syncLevelBaselineSilently === "function") {
        CM.progression.syncLevelBaselineSilently();
      }
      CM.utils.showToast("已取消掌握");
    } else {
      const nextCount = Math.min(((prevMeta && prevMeta.count) || 0) + 1, CM.cfg.SRS_INTERVALS.length);
      const days = CM.cfg.SRS_INTERVALS[nextCount - 1];
      CM.state.userProgress.status[id] = "mastered";
      CM.state.userProgress.reviewMeta[id] = {
        count: nextCount,
        intervalDays: days,
        lastReviewedAt: now,
        nextReviewAt: now + days * CM.cfg.DAY_MS
      };

      let expSuffix = "";
      if (CM.progression && typeof CM.progression.recordStudyEvent === "function") {
        const nextEntryExp = item
          ? CM.progression.getEntryEarnedExp(item, CM.state.userProgress.status, CM.state.userProgress.reviewMeta)
          : 0;
        const evRes = CM.progression.recordStudyEvent({
          beforeSnap: beforeSnap,
          triggerCheckIn: true,
          timelyReviewItem: wasDue ? item : null,
          masteredItem: item,
          nextRound: nextCount,
          deltaEntryExp: Math.max(0, Math.round(nextEntryExp - prevEntryExp))
        });
        if (evRes && evRes.netDeltaExp > 0) {
          expSuffix = " · +" + evRes.netDeltaExp + " EXP";
        }
      }
      CM.utils.showToast("已掌握 · 第 " + nextCount + " 轮（" + days + " 天后复盘）" + expSuffix);
    }
    syncCardStatusDOM(id);
    CM.storage.saveUserProgress();
  }

  function applyMarkReview(id) {
    const now = Date.now();
    if (CM.state.userProgress.status[id] === "review") {
      delete CM.state.userProgress.status[id];
      delete CM.state.userProgress.reviewMeta[id];
      CM.utils.showToast("已移出待复盘");
    } else {
      CM.state.userProgress.status[id] = "review";
      CM.state.userProgress.reviewMeta[id] = {
        count: 0,
        intervalDays: 1,
        lastReviewedAt: now,
        nextReviewAt: now
      };
      CM.utils.showToast("已加入待复盘队列");
    }
    syncCardStatusDOM(id);
    CM.storage.saveUserProgress();
  }

  function applyToggleStar(id) {
    if (!id) return;
    if (CM.state.userProgress.starred[id]) {
      delete CM.state.userProgress.starred[id];
      CM.utils.showToast("已取消收藏");
    } else {
      CM.state.userProgress.starred[id] = true;
      CM.utils.showToast("已收藏");
    }
    syncCardStatusDOM(id);
    CM.storage.saveUserProgress();
  }

  function copyEntryMarkdown(id) {
    const item = CM.state.entryIndex.get(id);
    if (!item || !navigator.clipboard || !navigator.clipboard.writeText) return;
    const mdSource =
      "### " +
      item.title +
      " (" +
      item.sourceLabel +
      " · " +
      item.chapterTitle +
      " " +
      item.sectionTitle +
      ")\n\n" +
      item.primary +
      (item.secondary ? "\n\n---\n\n" + item.secondary : "");
    navigator.clipboard
      .writeText(mdSource)
      .then(function () {
        CM.utils.showToast("已复制 Markdown 源码");
      })
      .catch(function () {});
  }

  function toggleNotePreview(id, cardEl) {
    if (!id) return;
    if (CM.state.previewNoteIds.has(id)) CM.state.previewNoteIds.delete(id);
    else CM.state.previewNoteIds.add(id);
    const item = CM.state.entryIndex.get(id);
    if (cardEl && item) syncCardNoteUI(cardEl, item);
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === id) {
      CM.ui.renderLayer4Content();
    }
  }

  function handleCardInteraction(e) {
    // 若点击了链接（如 PDF 精准跳转），直接放行
    if (e.target.closest("a.pdf-link")) return;

    const proofTabBtn = e.target.closest("[data-proof-tab]");
    if (proofTabBtn) {
      const tabId = proofTabBtn.getAttribute("data-proof-tab");
      const eid = proofTabBtn.getAttribute("data-entry-id");
      const item = eid ? CM.state.entryIndex.get(eid) : null;
      if (item && tabId) {
        CM.state.selectedProofTab.set(eid, tabId);
        CM.utils.playSaoSfx("select");
        const box = proofTabBtn.closest(".multi-proof-box");
        if (box) {
          box.outerHTML = buildStructuredProofBodyHtml(item, CM.state.searchQuery);
        }
        if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === eid) {
          CM.ui.renderLayer4Content();
        }
      }
      return;
    }

    const tagChip = e.target.closest("[data-tag-click]");
    if (tagChip) {
      const tg = tagChip.getAttribute("data-tag-click");
      CM.state.selectedTag = CM.state.selectedTag === tg ? "all" : tg;
      CM.state.currentPage = 1;
      CM.ui.renderSidebarFilters();
      renderMainContent();
      return;
    }

    const actionBtn = e.target.closest("[data-action]");
    if (actionBtn) {
      const action = actionBtn.getAttribute("data-action");
      const id = actionBtn.getAttribute("data-id");
      if (!id) return;
      const item = CM.state.entryIndex.get(id);
      if (!item) return;
      const card = actionBtn.closest(".entry-item");

      if (action === "toggle-proof") {
        toggleCardProof(card, item);
        return;
      }
      if (action === "toggle-hint") {
        toggleCardHint(card, item);
        return;
      }
      if (action === "star") {
        applyToggleStar(id);
        return;
      }
      if (action === "mastered") {
        applyMarkMastered(id);
        return;
      }
      if (action === "review") {
        applyMarkReview(id);
        return;
      }
      if (action === "toggle-note") {
        if (CM.state.openNoteIds.has(id)) CM.state.openNoteIds.delete(id);
        else CM.state.openNoteIds.add(id);
        syncCardNoteUI(card, item);
        return;
      }
      if (action === "toggle-note-preview") {
        toggleNotePreview(id, card);
        return;
      }
      if (action === "add-note-image") {
        CM.state.pendingNoteImageEntryId = id;
        const imgInput = document.getElementById("noteImageFileInput");
        if (imgInput) imgInput.click();
        return;
      }
      if (action === "delete-note-image") {
        CM.storage.deleteNoteImage(id, actionBtn.getAttribute("data-img-id"), card);
        return;
      }
      if (action === "open-layer4") {
        CM.ui.openLayer4Inspector(id, "inspector");
        return;
      }
      if (action === "copy") {
        copyEntryMarkdown(id);
      }
      return;
    }

    // 点击笔记附图缩略图打开极简灯箱放大预览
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

    // 点击正文空白处即可展开/收起解答（若用户正在划词选中文本则不触发）
    const bodyArea = e.target.closest('[data-body-toggle="1"]');
    if (bodyArea) {
      const sel = window.getSelection ? String(window.getSelection()) : "";
      if (sel && sel.trim().length > 0) return;
      const card = bodyArea.closest(".entry-item");
      const id = card ? card.getAttribute("data-entry-id") : "";
      const item = id ? CM.state.entryIndex.get(id) : null;
      if (card && item) toggleCardProof(card, item);
    }
  }

  const handleNoteInputDebounced = CM.utils.debounce(function (id, val, cardEl) {
    const hadBefore = CM.storage.hasEntryNote(id);
    const beforeSnap = !hadBefore && val && val.trim() && CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
      ? CM.progression.computeProgressionSnapshot(true)
      : null;
    if (val && val.trim()) CM.state.userProgress.notes[id] = val;
    else delete CM.state.userProgress.notes[id];
    if (!hadBefore && val && val.trim() && CM.progression && typeof CM.progression.recordStudyEvent === "function") {
      CM.progression.recordStudyEvent({
        beforeSnap: beforeSnap,
        triggerCheckIn: true,
        noteItem: CM.state.entryIndex.get(id) || { id: id }
      });
    }
    CM.storage.saveUserProgress();
    if (cardEl) {
      const noteBtn = cardEl.querySelector('[data-action="toggle-note"]');
      if (noteBtn) {
        const hasN = CM.storage.hasEntryNote(id);
        noteBtn.classList.toggle("is-active", hasN);
        noteBtn.classList.toggle("active-note", hasN);
      }
    }
  }, 240);


  Object.assign(CM.ui, {
    isBoilerplateSecondary,
    buildStructuredProofBodyHtml,
    buildProofInnerHtml,
    buildNoteDrawerHtml,
    buildCardHtml,
    resetSinglePracticeTimer,
    toggleSinglePracticeTimer,
    syncToolbarModeUI,
    renderMainContent,
    toggleCardHint,
    toggleCardProof,
    syncCardNoteUI,
    syncCardStatusDOM,
    applyMarkMastered,
    applyMarkReview,
    applyToggleStar,
    copyEntryMarkdown,
    toggleNotePreview,
    handleCardInteraction,
    handleNoteInputDebounced
  });
})();
