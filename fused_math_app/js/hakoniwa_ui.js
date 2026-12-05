/**
 * hakoniwa_ui.js — SAO 四层箱庭控制器、条目阅读流、单题沉浸流、仪表盘与 Anki 导出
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

  function updateSubjectHeaderUI() {
    document.querySelectorAll("[data-subject]").forEach(function (btn) {
      const isAct = btn.getAttribute("data-subject") === CM.state.activeSubject;
      btn.classList.toggle("active", isAct);
      btn.setAttribute("aria-selected", isAct ? "true" : "false");
    });
  }

  function updateProgressUI() {
    const ds = CM.getActiveDataset();
    if (!ds || !ds.entries) return;
    const entries = ds.entries || [];
    const totalAll = entries.length;
    const nowTs = Date.now();

    let modeTotal = 0;
    let starCount = 0;
    let reviewCount = 0;
    let dueCount = 0;
    let masteredCount = 0;
    let totalMasteredAll = 0;
    let noteCount = 0;

    for (let i = 0; i < entries.length; i++) {
      const e = entries[i];
      if (CM.state.userProgress.status[e.id] === "mastered") totalMasteredAll++;

      // 状态药丸统计按当前模式范围（知识库=仅知识；刷题=仅题目；书本=全量）
      if (CM.state.appMode === "framework" && e.category !== "knowledge") continue;
      if (CM.state.appMode === "practice" && e.category !== "problem") continue;

      modeTotal++;
      if (CM.state.userProgress.starred[e.id]) starCount++;
      if (CM.render.isItemInReviewQueue(e.id, nowTs)) {
        reviewCount++;
        if (CM.render.isItemDueNow(e.id, nowTs)) dueCount++;
      }
      if (CM.state.userProgress.status[e.id] === "mastered") masteredCount++;
      if (CM.storage.hasEntryNote(e.id)) noteCount++;
    }

    const setTxt = function (id, v) {
      const el = document.getElementById(id);
      if (el) el.textContent = String(v);
    };
    setTxt("countAll", modeTotal);
    setTxt("countUnmastered", Math.max(0, modeTotal - masteredCount));
    setTxt("countStarred", starCount);
    setTxt("countReview", dueCount > 0 ? reviewCount + " (" + dueCount + ")" : reviewCount);
    setTxt("countMastered", masteredCount);
    setTxt("countNotes", noteCount);
    setTxt("hubReviewCount", dueCount > 0 ? reviewCount + " / 到期 " + dueCount : reviewCount);

    const queueDot = document.getElementById("railQueueDot");
    if (queueDot) {
      queueDot.style.display = dueCount > 0 ? "" : "none";
    }

    const snap = CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
      ? CM.progression.computeProgressionSnapshot(false)
      : null;

    const pct = totalAll > 0 ? Math.round((totalMasteredAll / totalAll) * 100) : 0;
    const lv = snap ? snap.level : 1 + Math.floor((pct / 100) * 99);
    const fillWidth = snap
      ? (snap.level >= 100 ? "100%" : Math.max(3, snap.levelPct) + "%")
      : Math.max(4, pct) + "%";
    const hpText = snap
      ? (snap.level >= 100 ? snap.totalExp + " EXP · MAX" : snap.inLevelExp + " / " + snap.inLevelNeed + " EXP")
      : totalMasteredAll + " / " + totalAll;

    setTxt("topbarLevelBadge", "LV." + lv);
    setTxt("topbarTitleBadge", snap && snap.activeTitle ? snap.activeTitle.name : "起始之街旅人");
    setTxt("topbarHpNumbers", hpText);

    const topBar = document.getElementById("topbarHpFill");
    if (topBar) topBar.style.width = fillWidth;

    const footBtn = document.getElementById("openDashboardFooterBtn");
    const lvTitle = snap
      ? "全局 LV." +
        snap.level +
        "「" +
        snap.activeTitle.name +
        "」· 总经验 " +
        snap.totalExp +
        " EXP（全库掌握 " +
        snap.totalMasteredAll +
        "/" +
        snap.totalEntriesAll +
        "）· 点击打开战力档案与六维雷达"
      : "全科已掌握 " + totalMasteredAll + " / " + totalAll + " (" + pct + "%) · 点击查看各章进度仪表盘";
    if (footBtn) footBtn.title = lvTitle;
    const topLvBtn = document.getElementById("workbenchLevelPill");
    if (topLvBtn) topLvBtn.title = lvTitle;

    renderChapterListOnly();
    if (CM.state.layerDepth === "hub") {
      renderLayer1Hub();
    }
  }

  let _lastChapListKey = "";
  function renderChapterListOnly() {
    const chapContainer = document.getElementById("chapterListContainer");
    if (!chapContainer) return;

    const ds = CM.getActiveDataset();
    const isTopic = CM.filter.isTopicNavActive(CM.state);
    const nextKey = [
      CM.state.activeSubject,
      CM.state.appMode,
      CM.state.practiceNavBy,
      CM.state.selectedVol,
      isTopic ? CM.state.selectedTopic : CM.state.selectedChap,
      ds && ds.entries ? ds.entries.length : 0
    ].join("|");
    if (nextKey === _lastChapListKey && chapContainer.childElementCount > 0) {
      return;
    }
    _lastChapListKey = nextKey;
    const headingEl = document.getElementById("chapterSectionHeading");
    const pnavToggle = document.getElementById("practiceNavToggle");
    const pnavRow = document.getElementById("practiceNavRow");
    const volEl = document.getElementById("volTabsContainer");
    const volRow = document.getElementById("volTabsRow");

    if (headingEl) {
      if (CM.state.appMode === "framework") headingEl.textContent = "FLOOR INDEX // 专题楼层";
      else if (CM.state.appMode === "practice") {
        headingEl.textContent = CM.state.practiceNavBy === "topic" ? "FLOOR INDEX // 专题刷题" : "CHAPTER INDEX // 章节刷题";
      } else {
        headingEl.textContent = "CHAPTER INDEX // 主线目录";
      }
    }

    if (pnavRow) pnavRow.style.display = CM.state.appMode === "practice" ? "" : "none";
    if (pnavToggle) {
      pnavToggle.style.display = CM.state.appMode === "practice" ? "inline-flex" : "none";
      pnavToggle.querySelectorAll("[data-pnav]").forEach(function (btn) {
        btn.classList.toggle("active", btn.getAttribute("data-pnav") === CM.state.practiceNavBy);
      });
    }

    if (CM.filter.isTopicNavActive(CM.state)) {
      if (volEl) volEl.style.display = "none";
      if (volRow) volRow.style.display = "none";
      const topics = ds.topics || [];
      const html = topics
        .map(function (t) {
          const activeCls = CM.state.selectedTopic === t.id ? " active" : "";
          const cnt = CM.state.appMode === "framework" ? t.knowledgeCount : t.problemCount;
          return (
            '<button type="button" class="chapter-btn' +
            activeCls +
            '" data-topic-filter="' +
            CM.utils.escapeHtml(t.id) +
            '">' +
            '<span class="chapter-btn-title" title="' +
            CM.utils.escapeHtml(t.title) +
            '">' +
            t.order +
            ". " +
            CM.utils.escapeHtml(t.title) +
            "</span>" +
            '<span class="chapter-meta">' +
            cnt +
            "</span>" +
            "</button>"
          );
        })
        .join("");

      chapContainer.innerHTML = html;
      return;
    }

    if (volEl) volEl.style.display = "";
    const volRow2 = document.getElementById("volTabsRow");
    if (volRow2) volRow2.style.display = "";

    // 按书本章节（融合书本模式 或 刷题模式的“章节”视角）
    const chapters = (ds.chapters || []).filter(function (c) {
      return CM.state.selectedVol === "all" || c.volGroup === CM.state.selectedVol;
    });

    let chapProbMap = null;
    if (CM.state.appMode === "practice") {
      chapProbMap = new Map();
      (ds.entries || []).forEach(function (e) {
        if (e.category === "problem") {
          chapProbMap.set(e.chapterSlug, (chapProbMap.get(e.chapterSlug) || 0) + 1);
        }
      });
    }

    const html = chapters
      .map(function (c) {
        const activeCls = CM.state.selectedChap === c.slug ? " active" : "";
        const cnt = chapProbMap ? chapProbMap.get(c.slug) || 0 : c.totalCount;
        return (
          '<button type="button" class="chapter-btn' +
          activeCls +
          '" data-chap-filter="' +
          CM.utils.escapeHtml(c.slug) +
          '">' +
          '<span class="chapter-btn-title" title="' +
          CM.utils.escapeHtml(c.title) +
          '">' +
          CM.utils.escapeHtml(c.title) +
          "</span>" +
          '<span class="chapter-meta">' +
          cnt +
          "</span>" +
          "</button>"
        );
      })
      .join("");

    chapContainer.innerHTML = html;
  }

  function renderSidebarFilters() {
    const cfg = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject];
    const facets = CM.filter.computeFacetCounts();

    const srcSec = document.getElementById("sourceFilterSection");
    const diffSec = document.getElementById("diffFilterSection");
    const srcLbl = document.getElementById("sourceFilterLabel");
    if (srcSec) srcSec.style.display = CM.state.appMode === "framework" ? "none" : "";
    if (diffSec) diffSec.style.display = CM.state.appMode === "framework" ? "none" : "";
    if (srcLbl) srcLbl.textContent = CM.state.appMode === "practice" ? "题目来源" : "书目来源";

    // 1. 来源胶囊（知识库模式完全隐藏）
    const srcEl = document.getElementById("sourcePillsContainer");
    if (srcEl) {
      srcEl.innerHTML = cfg.sources
        .map(function (s) {
          const cnt = facets.sourceCounts[s.key] || 0;
          const act = CM.state.selectedSource === s.key ? " active" : "";
          const zeroCls = cnt === 0 && !act ? " is-zero" : "";
          return (
            '<button type="button" class="pill-btn' +
            act +
            zeroCls +
            '" data-source-filter="' +
            CM.utils.escapeHtml(s.key) +
            '">' +
            CM.utils.escapeHtml(s.label) +
            '<span class="pill-cnt">' +
            cnt +
            "</span></button>"
          );
        })
        .join("");
    }

    // 2. 类型胶囊（按当前模式过滤无效类别）
    const typeEl = document.getElementById("typePillsContainer");
    if (typeEl) {
      const visibleTypes = cfg.types.filter(function (t) {
        if (t.key === "all") return true;
        if (CM.state.appMode === "framework") return !CM.cfg.PROBLEM_ONLY_TYPES.has(t.key);
        if (CM.state.appMode === "practice") return CM.cfg.PROBLEM_ONLY_TYPES.has(t.key);
        return true;
      });
      typeEl.innerHTML = visibleTypes
        .map(function (t) {
          const cnt = facets.typeCounts[t.key] || 0;
          const act = CM.state.selectedType === t.key ? " active" : "";
          const zeroCls = cnt === 0 && !act ? " is-zero" : "";
          return (
            '<button type="button" class="pill-btn' +
            act +
            zeroCls +
            '" data-type-filter="' +
            CM.utils.escapeHtml(t.key) +
            '">' +
            CM.utils.escapeHtml(t.label) +
            '<span class="pill-cnt">' +
            cnt +
            "</span></button>"
          );
        })
        .join("");
    }

    // 2B. 书本模式专属侧栏快速筛选（全部类型 / 定理 / 定理+命题+推论）
    const bookQuickBar = document.getElementById("bookTypeQuickBar");
    if (bookQuickBar) {
      bookQuickBar.style.display = CM.state.appMode === "book" ? "flex" : "none";
      bookQuickBar.querySelectorAll("[data-book-type]").forEach(function (btn) {
        const bt = btn.getAttribute("data-book-type");
        btn.classList.toggle("active", CM.state.selectedType === bt);
      });
      const setBookCnt = function (id, val) {
        const el = document.getElementById(id);
        if (el) el.textContent = String(val);
      };
      setBookCnt("bookCntAll", facets.typeCounts.all || 0);
      setBookCnt("bookCntThm", facets.typeCounts["定理"] || 0);
      setBookCnt("bookCntFam", facets.typeCounts["定理+命题+推论"] || 0);
    }

    // 3. 难度胶囊
    const diffEl = document.getElementById("diffPillsContainer");
    if (diffEl) {
      const diffs = [
        { key: "all", label: "全部" },
        { key: "基础", label: "基础" },
        { key: "强化", label: "强化" },
        { key: "压轴", label: "压轴" }
      ];
      diffEl.innerHTML = diffs
        .map(function (d) {
          const cnt = facets.diffCounts[d.key] || 0;
          const act = CM.state.selectedDiff === d.key ? " active" : "";
          const zeroCls = cnt === 0 && !act ? " is-zero" : "";
          return (
            '<button type="button" class="pill-btn' +
            act +
            zeroCls +
            '" data-diff-filter="' +
            CM.utils.escapeHtml(d.key) +
            '">' +
            CM.utils.escapeHtml(d.label) +
            '<span class="pill-cnt">' +
            cnt +
            "</span></button>"
          );
        })
        .join("");
    }

    // 更新筛选按钮激活计数
    const activeCount =
      (CM.state.appMode !== "framework" && CM.state.selectedSource !== "all" ? 1 : 0) +
      (CM.state.selectedType !== "all" ? 1 : 0) +
      (CM.state.appMode !== "framework" && CM.state.selectedDiff !== "all" ? 1 : 0);
    const badgeEl = document.getElementById("filterActiveBadge");
    const trigBtn = document.getElementById("railFilterBtn");
    if (badgeEl) {
      badgeEl.style.display = activeCount > 0 ? "inline-flex" : "none";
      badgeEl.textContent = String(activeCount);
    }
    if (trigBtn) trigBtn.classList.toggle("has-active", activeCount > 0);

    // 4. 分册 Tab（仅在按原书章节浏览时展示）
    const volEl = document.getElementById("volTabsContainer");
    if (volEl) {
      volEl.innerHTML = cfg.volTabs
        .map(function (v) {
          const act = CM.state.selectedVol === v.key ? " active" : "";
          return (
            '<button type="button" class="vol-tab' +
            act +
            '" data-vol-filter="' +
            CM.utils.escapeHtml(v.key) +
            '">' +
            CM.utils.escapeHtml(v.label) +
            "</button>"
          );
        })
        .join("");
    }

    renderChapterListOnly();
    renderActiveFiltersBar();
  }

  function renderActiveFiltersBar() {
    const bar = document.getElementById("activeFiltersBar");
    if (!bar) return;
    const cfg = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject];
    const chips = [];

    if (CM.state.focusedEntryId) {
      const fItem = CM.state.entryIndex.get(CM.state.focusedEntryId);
      const rawT = fItem ? (CM.state.appMode === "framework" ? (fItem.frameworkTitle || fItem.title) : fItem.title) : CM.state.focusedEntryId;
      const shortTitle = rawT.length > 22 ? rawT.slice(0, 22) + "…" : rawT;
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="focus">图谱定位：' +
          CM.utils.escapeHtml(shortTitle) +
          " ×</button>"
      );
      if (fItem && fItem.topicId) {
        chips.push(
          '<button type="button" class="plain-link-btn" data-framework-topic="' +
            CM.utils.escapeHtml(fItem.topicId) +
            '">所在知识专题（' +
            CM.utils.escapeHtml(fItem.topicTitle || "知识库") +
            "）</button>"
        );
      }
      if (fItem && fItem.chapterSlug) {
        chips.push(
          '<button type="button" class="plain-link-btn" data-focus-chapter="' +
            CM.utils.escapeHtml(fItem.chapterSlug) +
            '">原书章节（' +
            CM.utils.escapeHtml(fItem.chapterTitle) +
            "）</button>"
        );
      }
      bar.innerHTML =
        chips.join("") +
        '<button type="button" class="plain-link-btn" data-clear-filter="all">返回全部条目</button>';
      return;
    }

    if (CM.state.statusFilter !== "all") {
      const stLabelMap = {
        unmastered: "未掌握",
        review: "待复盘队列",
        starred: "重点收藏",
        mastered: "已掌握",
        notes: "个人笔记"
      };
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="status">队列：' +
          CM.utils.escapeHtml(stLabelMap[CM.state.statusFilter] || CM.state.statusFilter) +
          " ×</button>"
      );
    }

    if (CM.state.searchQuery.trim()) {
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="search">检索：' +
          CM.utils.escapeHtml(CM.state.searchQuery.trim()) +
          " ×</button>"
      );
    }

    if (CM.state.appMode !== "framework" && CM.state.selectedSource !== "all") {
      const sObj = cfg.sources.find(function (s) {
        return s.key === CM.state.selectedSource;
      });
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="source">来源：' +
          CM.utils.escapeHtml(sObj ? sObj.label : CM.state.selectedSource) +
          " ×</button>"
      );
    }
    if (CM.state.selectedType !== "all") {
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="type">类型：' +
          CM.utils.escapeHtml(CM.state.selectedType) +
          " ×</button>"
      );
    }
    if (CM.state.appMode !== "framework" && CM.state.selectedDiff !== "all") {
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="diff">难度：' +
          CM.utils.escapeHtml(CM.state.selectedDiff) +
          " ×</button>"
      );
    }
    if (CM.state.selectedTag !== "all") {
      chips.push(
        '<button type="button" class="active-filter-chip" data-clear-filter="tag">#' +
          CM.utils.escapeHtml(CM.state.selectedTag) +
          " ×</button>"
      );
    }

    if (chips.length === 0) {
      bar.innerHTML = "";
    } else {
      bar.innerHTML =
        chips.join("") +
        '<button type="button" class="plain-link-btn" data-clear-filter="all">清除筛选</button>';
    }
  }

  function renderSubfilterBar() {
    const bar = document.getElementById("subfilterBar");
    if (!bar) return;

    const ds = CM.getActiveDataset();

    if (CM.filter.isTopicNavActive(CM.state)) {
      if (CM.state.selectedTopic === "all") {
        bar.innerHTML = "";
        return;
      }
      const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
      if (!tp || !tp.subchains || tp.subchains.length === 0) {
        bar.innerHTML = "";
        return;
      }
      let html =
        '<button type="button" class="sec-link-btn' +
        (CM.state.selectedStage === "all" ? " active" : "") +
        '" data-stage-filter="all">全部逻辑阶段</button>';

      html += tp.subchains
        .map(function (stLabel, idx) {
          const act = String(CM.state.selectedStage) === String(idx) ? " active" : "";
          return (
            '<button type="button" class="sec-link-btn' +
            act +
            '" data-stage-filter="' +
            idx +
            '">' +
            (idx + 1) +
            ". " +
            CM.render.renderInlineMathText(stLabel, "") +
            "</button>"
          );
        })
        .join("");

      bar.innerHTML = html;
      return;
    }

    if (CM.state.selectedChap === "all") {
      bar.innerHTML = "";
      return;
    }

    const ch = ds.chapterMap.get(CM.state.selectedChap);
    if (!ch || !ch.sections || ch.sections.length === 0) {
      bar.innerHTML = "";
      return;
    }

    let html =
      '<button type="button" class="sec-link-btn' +
      (CM.state.selectedSec === "all" ? " active" : "") +
      '" data-sec-filter="all">全部小节 (' +
      ch.totalCount +
      ")</button>";

    html += ch.sections
      .map(function (sec) {
        const act = CM.state.selectedSec === sec.id ? " active" : "";
        return (
          '<button type="button" class="sec-link-btn' +
          act +
          '" data-sec-filter="' +
          CM.utils.escapeHtml(sec.id) +
          '">' +
          CM.render.renderInlineMathText(sec.title, "") +
          " (" +
          sec.count +
          ")</button>"
        );
      })
      .join("");

    bar.innerHTML = html;
  }

  /* ==========================================================================
     章节导览（集成可点击本地 PDF 精准页码链接）
     ========================================================================== */
  function renderChapterOverview() {
    const container = document.getElementById("chapterOverviewContainer");
    if (!container) return;

    const ds = CM.getActiveDataset();

    // 1. 模式二（知识库模式）：内联可点击逻辑因果骨架图 + 跨模块桥梁 + 直达本专题刷题
    if (CM.state.appMode === "framework") {
      if (CM.state.focusedEntryId) {
        container.innerHTML = "";
        return;
      }
      if (CM.state.selectedTopic === "all") {
        container.innerHTML = "";
        return;
      }

      const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
      if (!tp) {
        container.innerHTML = "";
        return;
      }

      const nodesHtml = (tp.skeletonNodes || [])
        .map(function (node, idx) {
          const arrow = idx > 0 ? '<span class="skel-arrow" aria-hidden="true">→</span>' : "";
          return (
            arrow +
            '<button type="button" class="skel-node" data-skel-jump="' +
            CM.utils.escapeHtml(node.entryId) +
            '" title="点击定位至本骨架核心知识条目">' +
            '<span class="skel-node-tier">' +
            CM.utils.escapeHtml(node.tier || "节点") +
            "</span>" +
            '<span class="skel-node-label">' +
            CM.render.renderInlineMathText(node.label || "", "") +
            "</span>" +
            "</button>"
          );
        })
        .join("");

      const bridgesHtml =
        tp.bridges && tp.bridges.length > 0
          ? '<div class="skel-bridges"><span>相关专题：</span>' +
            tp.bridges
              .map(function (b) {
                const arrow = b.direction === "in" ? "← 前置：" : "→ 延伸：";
                return (
                  '<button type="button" class="bridge-pill" data-jump-topic="' +
                  CM.utils.escapeHtml(b.targetTopicId) +
                  '" title="' +
                  CM.utils.escapeHtml(b.label || "") +
                  '">' +
                  arrow +
                  CM.utils.escapeHtml(b.targetTitle) +
                  "（" +
                  CM.render.renderInlineMathText(b.label || "", "") +
                  "）</button>"
                );
              })
              .join("") +
            "</div>"
          : "";

      container.innerHTML =
        '<div class="framework-skeleton-card">' +
        '<div class="skel-top-row">' +
        '<div class="skel-subtitle" style="margin-top:0;">' +
        CM.render.renderInlineMathText(tp.subtitle || "", "") +
        " · 共 " +
        tp.knowledgeCount +
        " 条（按推导顺序排列）</div>" +
        '<button type="button" class="skel-cta-btn" data-practice-topic="' +
        CM.utils.escapeHtml(tp.id) +
        '">去刷题 (' +
        tp.problemCount +
        ")</button>" +
        "</div>" +
        '<div class="skel-chain">' +
        nodesHtml +
        "</div>" +
        bridgesHtml +
        "</div>";
      return;
    }

    // 2. 模式一（刷题模式）：紧凑提示条 + 返回对应知识专题框架
    if (CM.state.appMode === "practice") {
      if (CM.state.practiceNavBy === "topic" && CM.state.selectedTopic !== "all") {
        const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
        if (tp) {
          container.innerHTML =
            '<div class="practice-banner-card">' +
            '<div class="skel-top-row">' +
            "<div>" +
            '<div class="skel-title">' +
            CM.utils.escapeHtml(tp.title) +
            " · 习题</div>" +
            '<div class="skel-subtitle">' +
            CM.render.renderInlineMathText(tp.subtitle || "", "") +
            " · 共 " +
            tp.problemCount +
            " 题（解答与出处默认折叠）</div>" +
            "</div>" +
            '<button type="button" class="jump-knowledge-btn" data-framework-topic="' +
            CM.utils.escapeHtml(tp.id) +
            '">查看本专题知识</button>' +
            "</div></div>";
          return;
        }
      }
      if (CM.state.practiceNavBy === "chapter" && CM.state.selectedChap !== "all") {
        const ch = ds.chapterMap.get(CM.state.selectedChap);
        if (ch) {
          container.innerHTML =
            '<div class="practice-banner-card">' +
            '<div class="skel-top-row">' +
            "<div>" +
            '<div class="skel-title">' +
            CM.utils.escapeHtml(ch.title) +
            " · 习题</div>" +
            '<div class="skel-subtitle">共 ' +
            ch.problemCount +
            " 题 · 解答与出处默认折叠</div>" +
            "</div></div></div>";
          return;
        }
      }
      container.innerHTML = "";
      return;
    }

    // 3. 模式三（融合书本模式）：保留原汁原味的课本导览与多书 PDF 页码对照表
    if (CM.state.selectedChap === "all") {
      container.innerHTML = "";
      return;
    }

    const ch = ds.chapterMap.get(CM.state.selectedChap);
    if (!ch) {
      container.innerHTML = "";
      return;
    }

    const metaParts = [];
    if (ch.book_pages) metaParts.push("课本 p." + CM.utils.escapeHtml(ch.book_pages));
    if (ch.pdf_pages) {
      metaParts.push(CM.pdf.renderPdfPageRangesHtml(ch.pdf_file, ch.pdf_pages, "PDF "));
    }
    metaParts.push(ch.knowledgeCount + " 知识 · " + ch.problemCount + " 题目");

    let crossRefHtml = "";
    if (ch.cross_refs && ch.cross_refs.length > 0) {
      const rows = ch.cross_refs
        .map(function (r) {
          const bookName = r.book || "";
          const targetPdf = CM.pdf.resolvePdfFileByHint(bookName, "");
          const pageSegments = [];
          if (r.pdf_pages) {
            pageSegments.push(CM.pdf.renderPdfPageRangesHtml(targetPdf, r.pdf_pages, "正文 "));
          }
          if (r.answer_pages) {
            pageSegments.push(CM.pdf.renderPdfPageRangesHtml(CM.cfg.PDF_FILES.xie_ans, r.answer_pages, "答案 "));
          }
          return (
            "<tr>" +
            "<td><strong>" +
            CM.utils.escapeHtml(bookName) +
            "</strong></td>" +
            "<td>" +
            CM.render.renderInlineMathText(r.sections || "", "") +
            "</td>" +
            '<td style="white-space:nowrap;">' +
            (pageSegments.length > 0 ? pageSegments.join(" · ") : "—") +
            "</td>" +
            "</tr>"
          );
        })
        .join("");

      crossRefHtml =
        '<details class="overview-details">' +
        "<summary>多书精确章节与 PDF 页码对照（" +
        ch.cross_refs.length +
        " 书）</summary>" +
        '<div class="table-scroll-wrap"><table class="crossref-table"><thead><tr><th>参考书目</th><th>对应章节与主题</th><th>原书 PDF 直达</th></tr></thead><tbody>' +
        rows +
        "</tbody></table></div></details>";
    }

    let secRefsHtml = "";
    if (CM.state.selectedSec !== "all") {
      const secObj = (ch.sections || []).find(function (s) {
        return s.id === CM.state.selectedSec;
      });
      if (secObj && secObj.xie_cheng_refs && secObj.xie_cheng_refs.length > 0) {
        secRefsHtml =
          '<div class="sec-refs-line">' +
          "原书速查：" +
          secObj.xie_cheng_refs
            .map(function (ref) {
              return CM.pdf.linkifyOriginPdfPages(ref, ch.pdf_file);
            })
            .join(" · ") +
          "</div>";
      }
    }

    container.innerHTML =
      '<div class="chapter-overview-card">' +
      '<div class="overview-top">' +
      '<div class="overview-title">' +
      CM.utils.escapeHtml(ch.title) +
      "</div>" +
      '<div class="overview-meta">' +
      metaParts.join('<span class="meta-sep">·</span>') +
      "</div>" +
      "</div>" +
      (ch.summary ? '<div class="overview-summary">' + CM.render.renderInlineMathText(ch.summary, "") + "</div>" : "") +
      secRefsHtml +
      crossRefHtml +
      "</div>";
  }

  /* ==========================================================================
     无卡片流式条目渲染（纯黑白灰 + 懒渲染解答 + 右对齐 □ + 隐形悬停控件）
     ========================================================================== */
  function buildProofInnerHtml(item, highlightQuery) {
    let html =
      '<div class="math-prose">' +
      CM.render.renderMathMarkdown(item.secondary, highlightQuery) +
      "</div>" +
      '<div class="proof-qed" aria-hidden="true">□</div>';

    // 刷题模式展开解答后才弱化显露原书出处 + PDF 链接 + 回跳知识框架
    if (CM.state.appMode === "practice" && item.category === "problem") {
      const originParts = [CM.utils.escapeHtml(item.sourceLabel), CM.render.renderInlineMathText(item.chapterTitle + " " + item.sectionTitle, "")];
      if (item.origin) {
        originParts.push(CM.pdf.linkifyOriginPdfPages(item.origin, item.chapterPdfFile));
      }
      html +=
        '<div class="practice-origin-revealed">' +
        "<span>出处：" +
        originParts.join(" · ") +
        "</span>" +
        (item.topicId
          ? '<button type="button" class="jump-knowledge-btn" data-framework-topic="' +
            CM.utils.escapeHtml(item.topicId) +
            '">看关联专题（' +
            CM.utils.escapeHtml(item.topicTitle || "知识框架") +
            "）→</button>"
          : "") +
        "</div>";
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
    let metaSegments = [];
    if (isFrameworkMode) {
      if (item.topicTitle) metaSegments.push(CM.utils.escapeHtml(item.topicTitle));
      if (item.topicStage) metaSegments.push(CM.render.renderInlineMathText(item.topicStage, ""));
      metaSegments.push(CM.utils.escapeHtml(item.type));
    } else if (isPracticeMode) {
      metaSegments.push(
        CM.state.practiceNavBy === "topic" && item.topicTitle
          ? CM.utils.escapeHtml(item.topicTitle)
          : CM.render.renderInlineMathText(item.chapterTitle, "")
      );
      metaSegments.push(CM.utils.escapeHtml(item.type));
      if (item.difficulty) metaSegments.push(CM.utils.escapeHtml(item.difficulty));
    } else {
      metaSegments = [CM.utils.escapeHtml(item.sourceLabel), CM.utils.escapeHtml(item.type)];
      if (item.difficulty) metaSegments.push(CM.utils.escapeHtml(item.difficulty));
      metaSegments.push(CM.render.renderInlineMathText(item.chapterTitle + " " + item.sectionTitle, ""));
      if (item.origin) {
        metaSegments.push(CM.pdf.linkifyOriginPdfPages(item.origin, item.chapterPdfFile));
      }
    }

    const statusMetaHtml = CM.render.buildStatusMetaHtml(item.id);
    const numPrefix = options.paperIndex != null ? "第 " + options.paperIndex + " 题 · " : "";
    const displayTitle = isFrameworkMode ? item.frameworkTitle || item.title : item.title;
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
      : item.category === "knowledge"
        ? "▸ 证明"
        : "▸ 解答";

    const tagsHtml = (item.tags || [])
      .map(function (tg) {
        return '<span class="tag-link" data-tag-click="' + CM.utils.escapeHtml(tg) + '">#' + CM.utils.escapeHtml(tg) + "</span>";
      })
      .join("");

    const actionRowHtml =
      hasSecondary || tagsHtml
        ? '<div class="entry-action-row">' +
          (hasSecondary
            ? '<button type="button" class="toggle-proof-link' +
              (isExpanded ? " is-open" : "") +
              '" data-action="toggle-proof" data-id="' +
              CM.utils.escapeHtml(item.id) +
              '">' +
              (isExpanded ? toggleOpenText : toggleClosedText) +
              "</button>"
            : "<span></span>") +
          '<div class="entry-tags">' +
          tagsHtml +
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
      expandAllBtn.textContent = CM.state.expandAllOnPage ? "收起" : "展开";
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

    renderChapterOverview();
    syncLayer2StructurePanel();
    renderSpatialBreadcrumb();
    if (CM.state.layerDepth === "hub") {
      renderLayer1Hub();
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
      if (resetEmpty) resetEmpty.addEventListener("click", resetAllFilters);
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

  function syncNavModeButtons() {
    document.querySelectorAll("[data-app-mode]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-app-mode") === CM.state.appMode);
    });
    document.querySelectorAll("[data-status-filter]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-status-filter") === CM.state.statusFilter);
    });
    syncToolbarModeUI();
  }

  function hasCrossFloorQuery() {
    const s = CM.state;
    return Boolean(
      s.focusedEntryId ||
      (s.searchQuery && s.searchQuery.trim()) ||
      s.statusFilter !== "all" ||
      s.selectedSource !== "all" ||
      s.selectedType !== "all" ||
      s.selectedDiff !== "all" ||
      s.selectedTag !== "all"
    );
  }

  function ensureActiveScopeOrHub(preferFirstFloor) {
    const isTopic = CM.filter.isTopicNavActive(CM.state);
    const hasFloor = isTopic ? CM.state.selectedTopic !== "all" : CM.state.selectedChap !== "all";
    if (hasFloor || hasCrossFloorQuery()) return true;

    const ds = CM.getActiveDataset();
    if (preferFirstFloor && ds) {
      if (isTopic && ds.topics && ds.topics.length > 0) {
        CM.state.selectedTopic = ds.topics[0].id;
        CM.state.selectedStage = "all";
        return true;
      }
      if (!isTopic && ds.chapters && ds.chapters.length > 0) {
        CM.state.selectedChap = ds.chapters[0].slug;
        CM.state.selectedSec = "all";
        return true;
      }
    }
    setLayerDepth("hub");
    return false;
  }

  function savePreFocusScopeIfNeeded() {
    if (CM.state.focusedEntryId) return;
    if (CM.state.layerDepth !== "desk") {
      CM.state.preFocusScope = null;
      return;
    }
    CM.state.preFocusScope = {
      subject: CM.state.activeSubject,
      appMode: CM.state.appMode,
      practiceNavBy: CM.state.practiceNavBy,
      selectedTopic: CM.state.selectedTopic,
      selectedStage: CM.state.selectedStage,
      selectedVol: CM.state.selectedVol,
      selectedChap: CM.state.selectedChap,
      selectedSec: CM.state.selectedSec,
      statusFilter: CM.state.statusFilter
    };
  }

  function restoreScopeAfterFocus(prevFocusedId, forceStayOnDesk) {
    const saved = CM.state.preFocusScope;
    CM.state.preFocusScope = null;
    if (saved && saved.subject === CM.state.activeSubject) {
      CM.state.appMode = saved.appMode;
      CM.state.practiceNavBy = saved.practiceNavBy;
      CM.state.selectedTopic = saved.selectedTopic;
      CM.state.selectedStage = saved.selectedStage;
      CM.state.selectedVol = saved.selectedVol;
      CM.state.selectedChap = saved.selectedChap;
      CM.state.selectedSec = saved.selectedSec;
      if (!forceStayOnDesk) {
        CM.state.statusFilter = saved.statusFilter;
      }
      return true;
    }
    if (prevFocusedId) {
      const item = CM.state.entryIndex.get(prevFocusedId);
      if (item) {
        if (CM.filter.isTopicNavActive(CM.state) && item.topicId) {
          CM.state.selectedTopic = item.topicId;
          CM.state.selectedStage = "all";
          return true;
        }
        if (!CM.filter.isTopicNavActive(CM.state) && item.chapterSlug) {
          CM.state.selectedChap = item.chapterSlug;
          CM.state.selectedSec = "all";
          return true;
        }
      }
    }
    return ensureActiveScopeOrHub(Boolean(forceStayOnDesk));
  }

  function resetAllFilters() {
    const prevFocus = CM.state.focusedEntryId;
    CM.state.focusedEntryId = null;
    CM.state.statusFilter = "all";
    CM.state.selectedStage = "all";
    CM.state.selectedSource = "all";
    CM.state.selectedType = "all";
    CM.state.selectedDiff = "all";
    CM.state.selectedVol = "all";
    CM.state.selectedSec = "all";
    CM.state.selectedTag = "all";
    CM.state.searchQuery = "";
    CM.state.currentPage = 1;
    CM.state.singleIndex = 0;

    const searchInput = document.getElementById("searchInput");
    if (searchInput) searchInput.value = "";

    const hasScope = prevFocus
      ? restoreScopeAfterFocus(prevFocus, true)
      : ensureActiveScopeOrHub(true);
    syncNavModeButtons();
    renderSidebarFilters();
    renderSubfilterBar();
    if (hasScope) {
      renderMainContent();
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
      renderLayer4Content();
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
      renderLayer4Content();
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
      renderLayer4Content();
    }
  }

  let _levelUpBannerTimer = null;
  function showLevelUpBanner(info) {
    const banner = document.getElementById("saoLevelUpBanner");
    if (!banner || !info) return;
    const lvEl = document.getElementById("saoLevelUpLv");
    const titleEl = document.getElementById("saoLevelUpTitle");
    const subEl = document.getElementById("saoLevelUpSub");
    if (lvEl) lvEl.textContent = "LV." + info.prevLevel + " → LV." + info.newLevel;
    if (titleEl) {
      titleEl.textContent = info.unlockedTitle
        ? "解锁新称号「" + info.unlockedTitle.name + "」"
        : info.activeTitle
          ? info.activeTitle.name
          : "能力境界提升";
    }
    if (subEl) {
      subEl.textContent = info.unlockedTitle
        ? info.unlockedTitle.desc + " · 点击打开角色档案"
        : "点击查看六维能力雷达与战力明细";
    }
    banner.setAttribute("aria-hidden", "false");
    banner.classList.add("is-show");
    CM.utils.playSaoSfx("teleport");
    if (_levelUpBannerTimer) clearTimeout(_levelUpBannerTimer);
    _levelUpBannerTimer = setTimeout(function () {
      banner.classList.remove("is-show");
      banner.setAttribute("aria-hidden", "true");
    }, 4800);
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

  function handleCardInteraction(e) {
    // 若点击了链接（如 PDF 精准跳转），直接放行
    if (e.target.closest("a.pdf-link")) return;

    const tagChip = e.target.closest("[data-tag-click]");
    if (tagChip) {
      const tg = tagChip.getAttribute("data-tag-click");
      CM.state.selectedTag = CM.state.selectedTag === tg ? "all" : tg;
      CM.state.currentPage = 1;
      renderSidebarFilters();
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
        openLayer4Inspector(id, "inspector");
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

  const dashboardState = {
    tab: "profile",
    chapSubject: "math_analysis"
  };

  function formatRelativeTs(ts) {
    if (!ts) return "";
    const d = new Date(ts);
    const pad = function (n) { return n < 10 ? "0" + n : String(n); };
    return (d.getMonth() + 1) + "/" + d.getDate() + " " + pad(d.getHours()) + ":" + pad(d.getMinutes());
  }

  function renderDashboardProfileTab(snap) {
    const ma = snap.subjectStats.math_analysis;
    const aa = snap.subjectStats.advanced_algebra;
    const weakest = snap.weakestAxis || snap.radar[0];
    const expPctText = snap.level >= 100
      ? "已满级 · 溢出 " + snap.inLevelExp + " EXP"
      : snap.inLevelExp + " / " + snap.inLevelNeed + " EXP (" + snap.levelPct + "%)";

    const heroHtml =
      '<div class="prof-hero-card">' +
      '<div class="prof-hero-main">' +
      '<div class="prof-lv-box">' +
      '<div class="prof-lv-kicker">GLOBAL RANK</div>' +
      '<div class="prof-lv-num">LV.' + snap.level + "</div>" +
      '<div class="prof-lv-code">' + CM.utils.escapeHtml(snap.activeTitle.code) + "</div>" +
      "</div>" +
      '<div class="prof-hero-info">' +
      '<div class="prof-title-line">' +
      '<span class="prof-active-title">' + CM.utils.escapeHtml(snap.activeTitle.name) + "</span>" +
      '<span class="prof-streak-pill' + (snap.checkedInToday ? " is-checked" : "") + '">' +
      (snap.checkedInToday ? "今日已攻略" : "今日待打卡") +
      " · 连续 " + snap.streakDays + " 天</span>" +
      "</div>" +
      '<div class="prof-title-desc">' + CM.utils.escapeHtml(snap.activeTitle.desc) + "</div>" +
      '<div class="prof-exp-row">' +
      '<div class="prof-exp-track"><div class="prof-exp-fill" style="width:' +
      (snap.level >= 100 ? 100 : Math.max(3, snap.levelPct)) +
      '%;"></div></div>' +
      '<span class="prof-exp-text">' + CM.utils.escapeHtml(expPctText) + "</span>" +
      "</div>" +
      '<div class="prof-hero-meta">' +
      "<span>总经验 <strong>" + snap.totalExp + "</strong> / " + snap.lv100Exp + " EXP</span>" +
      "<span>全库已掌握 <strong>" + snap.totalMasteredAll + "</strong> / " + snap.totalEntriesAll + " (" + snap.globalMasteryPct + "%)</span>" +
      "<span>全库到期复盘 <strong>" + snap.totalDueAll + "</strong> 条</span>" +
      (snap.nextTitle
        ? "<span>下一称号 <strong>" + CM.utils.escapeHtml(snap.nextTitle.name) + "</strong> (LV." + snap.nextTitle.minLv + ")</span>"
        : "") +
      "</div>" +
      "</div>" +
      "</div>" +
      '<div class="prof-subj-strip">' +
      [ma, aa].map(function (st) {
        return (
          '<div class="prof-subj-box">' +
          '<div class="prof-subj-head">' +
          '<span class="prof-subj-name">' + CM.utils.escapeHtml(st.label) + "</span>" +
          '<span class="prof-subj-pct">' + st.weightedPct + "% 战力 · " + st.mastered + "/" + st.total + "</span>" +
          "</div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + Math.max(2, st.pct) + '%;"></div></div>' +
          '<div class="prof-subj-sub">覆盖率 ' + st.pct + "% · 到期复盘 " + st.due + " · 笔记 " + st.notes + "</div>" +
          "</div>"
        );
      }).join("") +
      "</div>" +
      "</div>";

    const weakTopicsHtml = snap.weakTopics.length
      ? snap.weakTopics.map(function (wt) {
          const dwBadge = (wt.weaknessCount || 0) > 0
            ? '<span class="tutor-dot is-review" style="margin-right:6px;" title="含错因档案待巩固条目"></span>'
            : "";
          const remText = wt.unmastered > 0
            ? "未掌握 " + wt.unmastered + ((wt.weaknessCount || 0) > 0 ? " · 错因 " + wt.weaknessCount : "") + " →"
            : "待巩固 " + (wt.weaknessCount || 0) + " →";
          return (
            '<button type="button" class="prof-weak-row" data-dash-jump="topic" data-jump-subj="' +
            CM.utils.escapeHtml(wt.subjectKey) +
            '" data-jump-topic="' +
            CM.utils.escapeHtml(wt.topicId) +
            '">' +
            '<div class="prof-weak-left">' +
            '<span class="prof-weak-subj">' + CM.utils.escapeHtml(wt.subjectLabel) + "</span>" +
            '<span class="prof-weak-title">' + dwBadge + CM.utils.escapeHtml(wt.title) + "</span>" +
            "</div>" +
            '<div class="prof-weak-right">' +
            '<span class="prof-weak-pct">' + wt.weightedPct + "%</span>" +
            '<span class="prof-weak-rem">' + CM.utils.escapeHtml(remText) + "</span>" +
            "</div>" +
            "</button>"
          );
        }).join("")
      : '<div class="prof-empty-hint">全专题已全面掌握！建议前往复盘队列巩固高轮次记忆。</div>';

    const radarSectionHtml =
      '<div class="prof-radar-grid">' +
      '<div class="prof-radar-panel">' +
      '<div class="prof-section-head"><span>SIX-AXIS RADAR // 考研六维能力雷达</span><span class="prof-section-note">双科加权实时评估</span></div>' +
      '<div class="prof-radar-svg-wrap">' + CM.progression.buildRadarSvg(snap.radar, 320) + "</div>" +
      '<div class="prof-axis-list">' +
      snap.radar.map(function (ax) {
        return (
          '<button type="button" class="prof-axis-chip" data-dash-jump="axis" data-axis-key="' +
          CM.utils.escapeHtml(ax.key) +
          '" title="' + CM.utils.escapeHtml(ax.detail) + ' · 点击前往特训">' +
          '<div class="prof-axis-top"><span>' + CM.utils.escapeHtml(ax.label) + '</span><span class="prof-axis-score">' + ax.score + "%</span></div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + Math.max(3, ax.score) + '%;"></div></div>' +
          "</button>"
        );
      }).join("") +
      "</div>" +
      "</div>" +
      '<div class="prof-diag-panel">' +
      '<div class="prof-section-head"><span>TACTICAL DIAGNOSIS // 短板诊断与一键特训</span></div>' +
      '<div class="prof-diag-callout">' +
      '<div class="prof-diag-kicker">当前最弱能力维</div>' +
      '<div class="prof-diag-title">' + CM.utils.escapeHtml(weakest.label) + "（" + weakest.score + "%）</div>" +
      '<div class="prof-diag-desc">' + CM.utils.escapeHtml(weakest.detail) + "</div>" +
      '<div class="prof-diag-actions">' +
      '<button type="button" class="sao-chamfer-btn is-primary" data-dash-jump="axis" data-axis-key="' +
      CM.utils.escapeHtml(weakest.key) +
      '"><span>一键攻克「' + CM.utils.escapeHtml(weakest.label) + "」</span></button>" +
      (snap.totalDueAll > 0
        ? '<button type="button" class="sao-chamfer-btn" data-dash-jump="due_reviews"><span>清理到期复盘 (' + snap.totalDueAll + ")</span></button>"
        : "") +
      "</div>" +
      "</div>" +
      '<div class="prof-section-head prof-sub-head"><span>WEAKEST SECTORS // 最薄弱专题直达（未掌握）</span></div>' +
      '<div class="prof-weak-list">' + weakTopicsHtml + "</div>" +
      "</div>" +
      "</div>";

    const titleGalleryHtml =
      '<div class="prof-title-gallery">' +
      '<div class="prof-section-head">' +
      "<span>SAO TITLES // 阶梯称号切换（已解锁 " + snap.unlockedTitles.length + " / " + snap.allTitles.length + "）</span>" +
      '<button type="button" class="sao-win-mini-btn' + (snap.selectedTitleId === "auto" ? " is-active" : "") + '" data-select-title="auto">跟随最高等级</button>' +
      "</div>" +
      '<div class="prof-title-grid">' +
      snap.allTitles.map(function (t) {
        const unlocked = snap.level >= t.minLv;
        const equipped = snap.activeTitle.id === t.id;
        return (
          '<button type="button" class="prof-title-card' +
          (unlocked ? " is-unlocked" : " is-locked") +
          (equipped ? " is-equipped" : "") +
          '" data-select-title="' + CM.utils.escapeHtml(t.id) + '"' +
          (unlocked ? "" : " disabled") +
          ' title="' + CM.utils.escapeHtml(t.desc) + '">' +
          '<div class="prof-title-card-top"><span>LV.' + t.minLv + '</span><span>' + (equipped ? "佩戴中" : unlocked ? "已解锁" : "未解锁") + "</span></div>" +
          '<div class="prof-title-card-name">' + CM.utils.escapeHtml(t.name) + "</div>" +
          "</button>"
        );
      }).join("") +
      "</div>" +
      "</div>";

    return heroHtml + radarSectionHtml + titleGalleryHtml;
  }

  function renderDashboardChaptersTab(subjKey, snap) {
    const targetSubj = CM.cfg.SUBJECT_CONFIG[subjKey] ? subjKey : CM.state.activeSubject;
    const cfg = CM.cfg.SUBJECT_CONFIG[targetSubj];
    const st = snap && snap.subjectStats ? snap.subjectStats[targetSubj] : null;

    const switcherHtml =
      '<div class="prof-chap-toolbar">' +
      '<div class="mode-segmented">' +
      ["math_analysis", "advanced_algebra"].map(function (sk) {
        const c = CM.cfg.SUBJECT_CONFIG[sk];
        return (
          '<button type="button" class="mode-seg-btn' + (sk === targetSubj ? " active" : "") + '" data-dash-subj="' + sk + '">' +
          CM.utils.escapeHtml(c.shortName) +
          "</button>"
        );
      }).join("") +
      "</div>" +
      '<span class="prof-section-note">点击任意章节行可直达该章融合书本流</span>' +
      "</div>";

    if (!st || !st.loaded) {
      return switcherHtml + '<div class="empty-state"><p>正在后台加载「' + CM.utils.escapeHtml(cfg.shortName) + '」数据，请稍候...</p></div>';
    }

    const kpiHtml =
      '<div class="dash-kpi-grid">' +
      '<div><div class="dash-kpi-label">总条目</div><div class="dash-kpi-value">' + st.total + "</div></div>" +
      '<div><div class="dash-kpi-label">已掌握</div><div class="dash-kpi-value">' + st.mastered + " (" + st.pct + "%)</div></div>" +
      '<div><div class="dash-kpi-label">待复盘 / 到期</div><div class="dash-kpi-value">' + st.review + (st.due > 0 ? " / " + st.due : "") + "</div></div>" +
      '<div><div class="dash-kpi-label">收藏</div><div class="dash-kpi-value">' + st.starred + "</div></div>" +
      '<div><div class="dash-kpi-label">笔记</div><div class="dash-kpi-value">' + st.notes + "</div></div>" +
      "</div>";

    const rowsHtml =
      '<div class="dash-chap-list">' +
      (st.chapterRows || []).map(function (c) {
        return (
          '<div class="dash-chap-row" data-jump-chap="' +
          CM.utils.escapeHtml(c.slug) +
          '" data-jump-subj="' +
          CM.utils.escapeHtml(targetSubj) +
          '">' +
          '<div><div class="dash-chap-name">' +
          CM.utils.escapeHtml(c.title) +
          '</div><div class="dash-chap-sub">' +
          CM.utils.escapeHtml(c.volume) +
          " · " + c.knowledgeCount + " 知识 / " + c.problemCount + " 题 · 待复盘 " + c.review +
          (c.due > 0 ? "（到期 " + c.due + "）" : "") +
          "</div></div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + c.pct + '%;"></div></div>' +
          '<div class="dash-chap-nums">' + c.mastered + " / " + c.totalCount + " (" + c.pct + "%)</div>" +
          "</div>"
        );
      }).join("") +
      "</div>";

    return switcherHtml + kpiHtml + rowsHtml;
  }

  function renderDashboardRulesTab(snap) {
    const expCardsHtml =
      '<div class="dash-kpi-grid">' +
      '<div><div class="dash-kpi-label">核心掌握经验 (90%主体)</div><div class="dash-kpi-value">' + snap.coreEarnedExp + " / " + snap.coreMaxExp + "</div></div>" +
      '<div><div class="dash-kpi-label">额外经验生效 / 上限</div><div class="dash-kpi-value">' + snap.bonusEffectiveExp + " / " + snap.bonusCap + "</div></div>" +
      '<div><div class="dash-kpi-label">连续打卡累计</div><div class="dash-kpi-value">' + snap.checkInRawExp + " EXP</div></div>" +
      '<div><div class="dash-kpi-label">按时复盘加分</div><div class="dash-kpi-value">' + snap.timelyReviewRawExp + " EXP</div></div>" +
      '<div><div class="dash-kpi-label">个人笔记沉淀</div><div class="dash-kpi-value">' + snap.noteRawExp + " EXP</div></div>" +
      "</div>";

    const rulesHtml =
      '<div class="prof-rules-box">' +
      '<div class="prof-section-head"><span>EXP MECHANICS // 经验与等级计算规则</span></div>' +
      '<ul class="prof-rules-list">' +
      "<li><strong>双科全局等级（LV.1–LV.100）</strong>：合并数学分析（2,786 条）与高等代数（1,159 条）统一计算；升级曲线采用前快后稳的凸函数，前期快速获得正反馈，<code>LV.100</code> 严格对应接近 100% 全库高轮次掌握。</li>" +
      "<li><strong>难度权重 × SRS 深度阶梯</strong>：条目基础分按难度区分（<code>基础 10</code> / <code>强化 16</code> / <code>压轴 25</code>）；首次点亮「已掌握」仅获 <code>50%</code>，完成第 2 / 3 / 4 / 5 轮 SRS 间隔复盘分别解锁 <code>68% / 82% / 92% / 100%</code>。</li>" +
      "<li><strong>防灌水额外经验池（封顶 ~10%）</strong>：每日首次有效学习自动记连续打卡（<code>20 + min(streak,10)×3</code> EXP）、到期复盘按时清理奖励（<code>+50% 基础分</code>）、撰写笔记（<code>+4/条</code>），均受全池 10% 上限与自身掌握分比例约束，杜绝空刷满级。</li>" +
      "</ul>" +
      "</div>";

    const logsHtml =
      '<div class="prof-log-box">' +
      '<div class="prof-section-head"><span>GROWTH LOG // 近期成长记录（最近 ' + snap.growthLog.length + " 条）</span></div>" +
      (snap.growthLog.length
        ? '<div class="prof-log-list">' +
          snap.growthLog.map(function (ev) {
            const kindLabelMap = {
              levelup: "LEVEL UP",
              checkin: "CHECK-IN",
              review: "ON-TIME SRS",
              mastered: "MASTERED",
              note: "NOTE"
            };
            return (
              '<div class="prof-log-item is-' + CM.utils.escapeHtml(ev.kind || "mastered") + '">' +
              '<span class="prof-log-badge">' + CM.utils.escapeHtml(kindLabelMap[ev.kind] || "STUDY") + "</span>" +
              '<div class="prof-log-body">' +
              '<div class="prof-log-title">' + CM.utils.escapeHtml(ev.title) + "</div>" +
              (ev.detail ? '<div class="prof-log-detail">' + CM.utils.escapeHtml(ev.detail) + "</div>" : "") +
              "</div>" +
              '<div class="prof-log-right">' +
              (ev.deltaExp > 0 ? '<span class="prof-log-exp">+' + ev.deltaExp + " EXP</span>" : "") +
              '<span class="prof-log-time">' + formatRelativeTs(ev.ts) + "</span>" +
              "</div>" +
              "</div>"
            );
          }).join("") +
          "</div>"
        : '<div class="prof-empty-hint">暂无成长日志，点亮任意条目的「已掌握」或完成复盘后将自动记录！</div>') +
      "</div>";

    return expCardsHtml + rulesHtml + logsHtml;
  }

  function renderDashboardModalBody() {
    const bodyEl = document.getElementById("dashboardModalBody");
    const titleEl = document.getElementById("dashboardTitle");
    if (!bodyEl) return;

    const snap = CM.progression
      ? CM.progression.computeProgressionSnapshot(false)
      : null;
    if (!snap) return;

    if (titleEl) {
      titleEl.textContent = "SAO 玩家档案 · LV." + snap.level + " " + snap.activeTitle.name;
    }

    const tabsHtml =
      '<div class="prof-modal-tabs" role="tablist">' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "profile" ? " active" : "") + '" data-dash-tab="profile">角色战力与六维雷达</button>' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "chapters" ? " active" : "") + '" data-dash-tab="chapters">双科各章掌握度</button>' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "rules" ? " active" : "") + '" data-dash-tab="rules">经验规则与成长日志</button>' +
      "</div>";

    let contentHtml = "";
    if (dashboardState.tab === "chapters") {
      contentHtml = renderDashboardChaptersTab(dashboardState.chapSubject, snap);
    } else if (dashboardState.tab === "rules") {
      contentHtml = renderDashboardRulesTab(snap);
    } else {
      contentHtml = renderDashboardProfileTab(snap);
    }

    bodyEl.innerHTML = tabsHtml + contentHtml;
  }

  function openDashboardModal(initialTab) {
    if (initialTab === "profile" || initialTab === "chapters" || initialTab === "rules") {
      dashboardState.tab = initialTab;
    } else if (!dashboardState.tab) {
      dashboardState.tab = "profile";
    }
    dashboardState.chapSubject = CM.state.activeSubject;
    renderDashboardModalBody();
    const modal = document.getElementById("dashboardModal");
    if (modal) modal.classList.add("open");
  }

  async function jumpFromDiagnosis(jumpOpts) {
    const modal = document.getElementById("dashboardModal");
    if (modal) modal.classList.remove("open");

    if (jumpOpts.subjectKey && jumpOpts.subjectKey !== CM.state.activeSubject) {
      await CM.actions.switchSubject(jumpOpts.subjectKey);
    }

    CM.state.focusedEntryId = null;
    CM.state.searchQuery = "";
    const searchInp = document.getElementById("searchInput");
    if (searchInp) searchInp.value = "";
    CM.state.selectedSource = "all";
    CM.state.selectedType = "all";
    CM.state.selectedDiff = jumpOpts.diff || "all";
    CM.state.selectedVol = "all";
    CM.state.selectedChap = jumpOpts.chap || "all";
    CM.state.selectedSec = "all";
    CM.state.selectedTopic = jumpOpts.topic || "all";
    CM.state.selectedStage = "all";
    CM.state.selectedTag = "all";
    CM.state.statusFilter = jumpOpts.statusFilter || "all";
    CM.state.currentPage = 1;
    CM.state.singleIndex = 0;

    CM.actions.switchAppMode(jumpOpts.mode || "book", {
      practiceNavBy: jumpOpts.practiceNavBy || "topic",
      selectedTopic: jumpOpts.topic || "all",
      selectedChap: jumpOpts.chap || "all"
    });
    setLayerDepth("desk");
  }

  async function handleDashboardModalClick(e) {
    const tabBtn = e.target.closest("[data-dash-tab]");
    if (tabBtn) {
      dashboardState.tab = tabBtn.getAttribute("data-dash-tab") || "profile";
      CM.utils.playSaoSfx("select");
      renderDashboardModalBody();
      const modalBody = document.getElementById("dashboardModalBody");
      if (modalBody) modalBody.scrollTop = 0;
      return;
    }

    const subjBtn = e.target.closest("[data-dash-subj]");
    if (subjBtn) {
      const sk = subjBtn.getAttribute("data-dash-subj");
      if (sk && CM.cfg.SUBJECT_CONFIG[sk]) {
        dashboardState.chapSubject = sk;
        CM.utils.playSaoSfx("select");
        if (!CM.state.datasets[sk]) {
          renderDashboardModalBody();
          try {
            await CM.filter.ensureSubjectLoaded(sk);
          } catch (err) {}
        }
        renderDashboardModalBody();
      }
      return;
    }

    const titleBtn = e.target.closest("[data-select-title]");
    if (titleBtn && !titleBtn.disabled) {
      const tid = titleBtn.getAttribute("data-select-title");
      if (CM.progression && CM.progression.setSelectedTitle(tid)) {
        CM.utils.playSaoSfx("select");
        CM.storage.saveUserProgress(true);
        renderDashboardModalBody();
        CM.utils.showToast("已切换佩戴称号");
      }
      return;
    }

    const jumpBtn = e.target.closest("[data-dash-jump]");
    if (jumpBtn) {
      const jKind = jumpBtn.getAttribute("data-dash-jump");
      const snap = CM.progression ? CM.progression.computeProgressionSnapshot(false) : null;
      CM.utils.playSaoSfx("select");

      if (jKind === "due_reviews") {
        // 优先跳转到有到期复盘的学科
        const targetSubj =
          snap && snap.subjectStats[CM.state.activeSubject].due > 0
            ? CM.state.activeSubject
            : snap && snap.subjectStats.math_analysis.due > 0
              ? "math_analysis"
              : "advanced_algebra";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: "book",
          statusFilter: "review"
        });
        return;
      }

      if (jKind === "topic") {
        const targetSubj = jumpBtn.getAttribute("data-jump-subj") || CM.state.activeSubject;
        const targetTopicId = jumpBtn.getAttribute("data-jump-topic") || "all";
        const matchedTopic = snap && snap.weakTopics.find(function (wt) {
          return wt.subjectKey === targetSubj && wt.topicId === targetTopicId;
        });
        const targetMode = matchedTopic && matchedTopic.knowledgeUnmastered === 0 && matchedTopic.problemUnmastered > 0
          ? "practice"
          : "framework";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: targetMode,
          practiceNavBy: "topic",
          topic: targetTopicId,
          statusFilter: matchedTopic && matchedTopic.unmastered === 0 && (matchedTopic.weaknessCount || 0) > 0 ? "all" : "unmastered"
        });
        return;
      }

      if (jKind === "axis") {
        const axKey = jumpBtn.getAttribute("data-axis-key");
        if (axKey === "retentionPower") {
          const targetSubj =
            snap && snap.subjectStats[CM.state.activeSubject].due > 0
              ? CM.state.activeSubject
              : snap && snap.subjectStats.math_analysis.due > 0
                ? "math_analysis"
                : "advanced_algebra";
          await jumpFromDiagnosis({
            subjectKey: targetSubj,
            mode: "book",
            statusFilter: snap && snap.totalReviewAll > 0 ? "review" : "mastered"
          });
          return;
        }
        if (axKey === "hardPower") {
          const orderSubjs = [CM.state.activeSubject, CM.state.activeSubject === "math_analysis" ? "advanced_algebra" : "math_analysis"];
          let pickedSubj = CM.state.activeSubject;
          let pickedDiff = "压轴";
          let found = false;
          ["压轴", "强化"].forEach(function (df) {
            if (found) return;
            orderSubjs.forEach(function (sk) {
              if (found) return;
              const ds = CM.state.datasets[sk];
              const list = (ds && ds.entries) || [];
              if (list.some(function (it) { return it.category === "problem" && it.difficulty === df && CM.state.userProgress.status[it.id] !== "mastered"; })) {
                pickedSubj = sk;
                pickedDiff = df;
                found = true;
              }
            });
          });
          await jumpFromDiagnosis({
            subjectKey: pickedSubj,
            mode: "practice",
            practiceNavBy: "topic",
            diff: pickedDiff,
            statusFilter: "unmastered"
          });
          return;
        }
        if (axKey === "theoryPower") {
          const weakT = snap && (snap.weakTopics.find(function (wt) { return wt.knowledgeUnmastered > 0; }) || snap.weakTopics[0]);
          await jumpFromDiagnosis({
            subjectKey: weakT ? weakT.subjectKey : CM.state.activeSubject,
            mode: "framework",
            topic: weakT ? weakT.topicId : "all",
            statusFilter: "unmastered"
          });
          return;
        }
        if (axKey === "problemPower") {
          const weakT = snap && (snap.weakTopics.find(function (wt) { return wt.problemUnmastered > 0; }) || snap.weakTopics[0]);
          await jumpFromDiagnosis({
            subjectKey: weakT ? weakT.subjectKey : CM.state.activeSubject,
            mode: "practice",
            practiceNavBy: "topic",
            topic: weakT ? weakT.topicId : "all",
            statusFilter: "unmastered"
          });
          return;
        }
        const targetSubj = axKey === "aaPower" ? "advanced_algebra" : "math_analysis";
        const subjWeakTopic = snap && snap.weakTopics.find(function (wt) { return wt.subjectKey === targetSubj; });
        const subjMode = subjWeakTopic && subjWeakTopic.knowledgeUnmastered === 0 && subjWeakTopic.problemUnmastered > 0
          ? "practice"
          : "framework";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: subjMode,
          practiceNavBy: "topic",
          topic: subjWeakTopic ? subjWeakTopic.topicId : "all",
          statusFilter: "unmastered"
        });
      }
      return;
    }

    const row = e.target.closest("[data-jump-chap]");
    if (row) {
      const chapSlug = row.getAttribute("data-jump-chap") || "all";
      const subj = row.getAttribute("data-jump-subj") || CM.state.activeSubject;
      CM.utils.playSaoSfx("select");
      await jumpFromDiagnosis({
        subjectKey: subj,
        mode: "book",
        chap: chapSlug,
        statusFilter: "all"
      });
    }
  }


  function openPdfSettingModal() {
    const input = document.getElementById("pdfBaseDirInput");
    if (input) input.value = CM.state.pdfBaseDir;
    document.getElementById("pdfSettingModal").classList.add("open");
  }


  function toAnkiMathJaxHtml(raw) {
    if (!raw) return "";
    const store = [];
    let text = String(raw);
    text = text.replace(/\$\$([\s\S]*?)\$\$/g, function (_, tex) {
      const idx = store.length;
      store.push("\\[" + CM.utils.escapeHtml(tex.trim()) + "\\]");
      return "\u0000AM" + idx + "\u0000";
    });
    text = text.replace(/\$([^\n$]+?)\$/g, function (_, tex) {
      const idx = store.length;
      store.push("\\(" + CM.utils.escapeHtml(tex.trim()) + "\\)");
      return "\u0000AM" + idx + "\u0000";
    });
    text = CM.utils.escapeHtml(text);
    text = text.replace(/\*\*([^*]+?)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/(^|[^\*])\*([^\s*][^*]*?[^\s*]|[^\s*])\*(?!\*)/g, "$1<em>$2</em>");
    text = text.replace(/`([^`]+?)`/g, "<code>$1</code>");
    text = text.replace(/^#{1,4}\s+(.+)$/gm, "<strong>$1</strong>");
    const paras = text
      .split(/\n{2,}/)
      .map(function (b) {
        const t = b.trim();
        if (!t) return "";
        if (/^(?:-{3,}|\*{3,})$/.test(t)) return "<hr>";
        const lines = t.split("\n");
        if (lines.every(function (ln) { return /^[-*•]\s+/.test(ln.trim()); })) {
          return "<ul>" + lines.map(function (ln) { return "<li>" + ln.trim().replace(/^[-*•]\s+/, "") + "</li>"; }).join("") + "</ul>";
        }
        if (lines.length >= 2 && lines.every(function (ln) { return /^\d+\.\s+/.test(ln.trim()); })) {
          return "<ol>" + lines.map(function (ln) { return "<li>" + ln.trim().replace(/^\d+\.\s+/, "") + "</li>"; }).join("") + "</ol>";
        }
        return "<p>" + lines.join("<br>") + "</p>";
      })
      .join("");
    return paras.replace(/\u0000AM(\d+)\u0000/g, function (_, i) {
      return store[Number(i)] || "";
    });
  }

  function exportCurrentToAnkiTsv() {
    const items = CM.filter.getFilteredEntries();
    if (!items.length) {
      CM.utils.showToast("当前列表为空，无可导出的 Anki 卡片");
      return;
    }
    const subjZh = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject].shortName;
    const header = ["#separator:tab", "#html:true", "#deck column:1", "#tags column:4"];
    const rows = items.map(function (it) {
      const deck = ("考研数学导出::" + subjZh + "::" + it.chapterTitle).replace(/[\t\r\n]+/g, " ");
      const meta = CM.utils.escapeHtml(
        [it.sourceLabel, it.type, it.chapterTitle + " " + it.sectionTitle, it.origin].filter(Boolean).join(" · ")
      );
      const front = (
        '<div class="meta">' +
        meta +
        '</div><div class="title">' +
        toAnkiMathJaxHtml(it.title) +
        '</div><div class="body">' +
        toAnkiMathJaxHtml(it.primary) +
        "</div>"
      ).replace(/[\t\r\n]+/g, " ");
      const back = (
        '<div class="proof">' +
        toAnkiMathJaxHtml(it.secondary || "（主线核心表述 / 融合深化注记）") +
        '<div class="qed">□</div></div>'
      ).replace(/[\t\r\n]+/g, " ");
      const tags = [subjZh, it.sourceLabel, it.type]
        .concat(it.tags || [])
        .map(function (t) {
          return String(t || "").trim().replace(/\s+/g, "_");
        })
        .filter(Boolean)
        .join(" ");
      return [deck, front, back, tags].join("\t");
    });

    const blob = new Blob([header.concat(rows).join("\n") + "\n"], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "anki_" + CM.state.activeSubject + "_" + items.length + "cards.txt";
    a.click();
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1000);
    CM.utils.showToast("已导出 " + items.length + " 张 Anki MathJax 卡片 (.txt)");
  }

  function loadLastFloor() {
    try {
      const raw = localStorage.getItem(CM.cfg.LAST_FLOOR_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") CM.state.lastVisitedFloor = parsed;
      }
    } catch (e) {}
  }

  function saveLastFloor() {
    if (CM.state.layerDepth !== "desk" || CM.state.focusedEntryId) return;
    const ds = CM.getActiveDataset();
    let payload = null;
    if (CM.filter.isTopicNavActive(CM.state) && CM.state.selectedTopic !== "all") {
      const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
      if (tp) {
        payload = {
          subject: CM.state.activeSubject,
          mode: CM.state.appMode,
          practiceNavBy: CM.state.practiceNavBy,
          selectedTopic: tp.id,
          selectedChap: "all",
          label: "FL." + (tp.order < 10 ? "0" + tp.order : tp.order) + " " + tp.title
        };
      }
    } else if (!CM.filter.isTopicNavActive(CM.state) && CM.state.selectedChap !== "all") {
      const ch = ds.chapterMap ? ds.chapterMap.get(CM.state.selectedChap) : null;
      if (ch) {
        payload = {
          subject: CM.state.activeSubject,
          mode: CM.state.appMode,
          practiceNavBy: CM.state.practiceNavBy,
          selectedTopic: "all",
          selectedChap: ch.slug,
          label: ch.title
        };
      }
    }
    if (!payload) return;
    CM.state.lastVisitedFloor = payload;
    try {
      localStorage.setItem(CM.cfg.LAST_FLOOR_KEY, JSON.stringify(payload));
    } catch (e) {}
  }

  function openCascadePanel(panelId) {
    const dock = document.getElementById("saoCascadeDock");
    if (!dock) return;
    const wasSame = CM.state.activeCascadePanel === panelId;
    closeCascadePanel();
    if (wasSame || !panelId) return;
    const target = document.getElementById(panelId);
    if (!target) return;
    target.classList.add("open");
    CM.state.activeCascadePanel = panelId;
    const rail = document.getElementById("saoActionRail");
    if (rail) rail.classList.add("has-open-cascade");
    document.querySelectorAll("[data-rail-panel]").forEach(function (btn) {
      btn.classList.toggle("is-panel-open", btn.getAttribute("data-rail-panel") === panelId);
    });
    CM.utils.playSaoSfx("open");
  }

  function closeCascadePanel() {
    const dock = document.getElementById("saoCascadeDock");
    if (dock) {
      dock.querySelectorAll(".sao-cascade-panel").forEach(function (p) {
        p.classList.remove("open");
      });
    }
    const rail = document.getElementById("saoActionRail");
    if (rail) rail.classList.remove("has-open-cascade");
    document.querySelectorAll("[data-rail-panel]").forEach(function (btn) {
      btn.classList.remove("is-panel-open");
    });
    CM.state.activeCascadePanel = null;
  }

  function setLayerDepth(depth) {
    const nextDepth = depth === "desk" ? "desk" : "hub";
    CM.state.layerDepth = nextDepth;
    CM.state.layer2Floating = false;
    const shell = document.getElementById("hakoniwaShell");
    if (shell) shell.setAttribute("data-depth", nextDepth);
    document.body.classList.toggle("is-desk-mode", nextDepth === "desk");

    const hubOrb = document.getElementById("railHubBtn");
    if (hubOrb) hubOrb.classList.toggle("is-active", nextDepth === "hub");

    if (nextDepth === "hub") {
      CM.state.preFocusScope = null;
      resetSinglePracticeTimer();
      closeLayer4Drawer();
      renderLayer1Hub();
      renderSpatialBreadcrumb();
    } else {
      saveLastFloor();
      renderMainContent();
      const scrollEl = document.getElementById("contentScroll");
      if (scrollEl) scrollEl.scrollTop = 0;
    }
  }

  function toggleLayer2Structure() {
    const scrollEl = document.getElementById("contentScroll");
    const st = scrollEl ? scrollEl.scrollTop : 0;
    if (st > 80) {
      CM.state.layer2Floating = !CM.state.layer2Floating;
      if (CM.state.layer2Floating) CM.state.layer2Collapsed = false;
    } else {
      CM.state.layer2Floating = false;
      CM.state.layer2Collapsed = !CM.state.layer2Collapsed;
    }
    syncLayer2StructurePanel();
    CM.utils.playSaoSfx("select");
  }

  function syncLayer2StructurePanel() {
    const panel = document.getElementById("layer2StructurePanel");
    if (!panel) return;
    const overviewEl = document.getElementById("chapterOverviewContainer");
    const subEl = document.getElementById("subfilterBar");
    const activeEl = document.getElementById("activeFiltersBar");
    const hasOverview = Boolean(overviewEl && overviewEl.innerHTML.trim());
    const hasSub = Boolean(subEl && subEl.innerHTML.trim());
    const hasActive = Boolean(activeEl && activeEl.innerHTML.trim());
    const isEmpty = !hasOverview && !hasSub && !hasActive;

    panel.classList.toggle("is-empty-structure", isEmpty);
    panel.classList.toggle("is-collapsed", Boolean(CM.state.layer2Collapsed));
    panel.classList.toggle("is-floating-l2", Boolean(CM.state.layer2Floating) && !isEmpty);

    const collapseBtn = document.getElementById("collapseLayer2Btn");
    if (collapseBtn) {
      collapseBtn.textContent = CM.state.layer2Floating ? "UNPIN" : CM.state.layer2Collapsed ? "EXPAND" : "FOLD";
    }

    const scrollEl = document.getElementById("contentScroll");
    const isScrolledDown = Boolean(scrollEl && scrollEl.scrollTop > 80);
    const toggleStructBtn = document.getElementById("toggleStructureBtn");
    if (toggleStructBtn) {
      toggleStructBtn.style.display = isEmpty ? "none" : "";
      const isActive = isScrolledDown ? Boolean(CM.state.layer2Floating) : !CM.state.layer2Collapsed;
      toggleStructBtn.classList.toggle("is-active", isActive);
    }

    const ds = CM.getActiveDataset();
    const codeEl = document.getElementById("layer2FloorCode");
    const titleEl = document.getElementById("layer2FloorTitle");
    const modeTagEl = document.getElementById("layer3ModeTag");

    if (modeTagEl) {
      const mTagMap = {
        framework: "LAYER 03 // READING DESK",
        practice: CM.state.practiceLayout === "single" ? "LAYER 03 // TRIAL ARENA" : "LAYER 03 // PRACTICE DESK",
        book: "LAYER 03 // TEXTBOOK DESK"
      };
      modeTagEl.textContent = mTagMap[CM.state.appMode] || "LAYER 03 // READING DESK";
    }

    if (CM.state.focusedEntryId) {
      if (codeEl) codeEl.textContent = "LAYER 02 // FOCUS TARGET";
      if (titleEl) titleEl.textContent = "图谱定向追踪";
      return;
    }

    if (CM.filter.isTopicNavActive(CM.state) && CM.state.selectedTopic !== "all") {
      const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
      if (codeEl) codeEl.textContent = tp ? "LAYER 02 // FL." + (tp.order < 10 ? "0" + tp.order : tp.order) : "LAYER 02 // STRUCTURE";
      if (titleEl) titleEl.textContent = tp ? tp.title + " · 逻辑骨架与桥梁" : "当前楼层结构";
    } else if (!CM.filter.isTopicNavActive(CM.state) && CM.state.selectedChap !== "all") {
      const ch = ds.chapterMap ? ds.chapterMap.get(CM.state.selectedChap) : null;
      if (codeEl) codeEl.textContent = "LAYER 02 // CHAPTER";
      if (titleEl) titleEl.textContent = ch ? ch.title + " · 章节导览与页码" : "章节结构";
    } else {
      if (codeEl) codeEl.textContent = "LAYER 02 // ACTIVE FILTERS";
      if (titleEl) titleEl.textContent = "跨楼层筛选与检索状态";
    }
  }

  function renderSpatialBreadcrumb() {
    const nav = document.getElementById("spatialBreadcrumb");
    if (!nav) return;
    const ds = CM.getActiveDataset();
    const subjCode = CM.state.activeSubject === "advanced_algebra" ? "AA" : "MA";
    const modCode = CM.state.appMode === "practice" ? "PRAC" : CM.state.appMode === "book" ? "BOOK" : "KB";

    const nodes = [];
    nodes.push(
      '<button type="button" class="crumb-node' +
        (CM.state.layerDepth === "hub" ? " is-current" : "") +
        '" data-crumb-depth="hub">' +
        subjCode +
        " · " +
        modCode +
        " // LAYER 01 HUB</button>"
    );

    if (CM.state.layerDepth === "desk") {
      let flLabel = "ALL FLOORS";
      if (CM.state.focusedEntryId) {
        flLabel = "TARGET LOCATOR";
      } else if (CM.filter.isTopicNavActive(CM.state) && CM.state.selectedTopic !== "all") {
        const tp = ds.topicMap ? ds.topicMap.get(CM.state.selectedTopic) : null;
        if (tp) flLabel = "FL." + (tp.order < 10 ? "0" + tp.order : tp.order) + " " + tp.title;
      } else if (!CM.filter.isTopicNavActive(CM.state) && CM.state.selectedChap !== "all") {
        const ch = ds.chapterMap ? ds.chapterMap.get(CM.state.selectedChap) : null;
        if (ch) flLabel = ch.title;
      } else if (CM.state.statusFilter !== "all") {
        const qNames = {
          unmastered: "未掌握",
          review: "待复盘队列",
          starred: "重点收藏",
          mastered: "已掌握",
          notes: "个人笔记"
        };
        flLabel = qNames[CM.state.statusFilter] || "队列视图";
      }

      nodes.push('<span class="crumb-sep">/</span>');
      nodes.push(
        '<button type="button" class="crumb-node" data-crumb-action="toggle-l2" title="展开或折叠 Layer 02 结构">' +
          "L2 · " +
          CM.utils.escapeHtml(flLabel) +
          "</button>"
      );
      nodes.push('<span class="crumb-sep">/</span>');
      nodes.push(
        '<button type="button" class="crumb-node' +
          (!CM.state.layer4Open ? " is-current" : "") +
          '" data-crumb-action="focus-l3">L3 · DESK</button>'
      );

      if (CM.state.layer4Open) {
        nodes.push('<span class="crumb-sep">/</span>');
        nodes.push(
          '<button type="button" class="crumb-node is-current" data-crumb-action="focus-l4">L4 · INSPECTOR</button>'
        );
      }
    }

    nav.innerHTML = nodes.join("");
  }

  function drawSpireBridgeLines(mapWrap, topics) {
    if (!mapWrap) return;
    const svg = mapWrap.querySelector(".spire-bridge-svg");
    if (!svg) return;
    const wrapRect = mapWrap.getBoundingClientRect();
    if (wrapRect.width < 20 || wrapRect.height < 20) return;

    const nodeCenters = {};
    mapWrap.querySelectorAll("[data-hub-topic]").forEach(function (el) {
      const tid = el.getAttribute("data-hub-topic");
      const r = el.getBoundingClientRect();
      nodeCenters[tid] = {
        x: r.left - wrapRect.left + r.width / 2,
        y: r.top - wrapRect.top + r.height / 2
      };
    });

    const drawn = new Set();
    const paths = [];
    (topics || []).forEach(function (tp) {
      (tp.bridges || []).forEach(function (b) {
        const fromId = b.direction === "in" ? b.targetTopicId : tp.id;
        const toId = b.direction === "in" ? tp.id : b.targetTopicId;
        const pairKey = [fromId, toId].sort().join("--");
        if (drawn.has(pairKey)) return;
        const p1 = nodeCenters[fromId];
        const p2 = nodeCenters[toId];
        if (!p1 || !p2) return;
        drawn.add(pairKey);
        const mx = (p1.x + p2.x) / 2;
        const my = (p1.y + p2.y) / 2 - 22;
        paths.push(
          '<path class="spire-bridge-path" data-from="' +
            CM.utils.escapeHtml(fromId) +
            '" data-to="' +
            CM.utils.escapeHtml(toId) +
            '" d="M ' +
            p1.x.toFixed(1) +
            " " +
            p1.y.toFixed(1) +
            " Q " +
            mx.toFixed(1) +
            " " +
            my.toFixed(1) +
            " " +
            p2.x.toFixed(1) +
            " " +
            p2.y.toFixed(1) +
            '" />'
        );
      });
    });

    svg.setAttribute("viewBox", "0 0 " + Math.round(wrapRect.width) + " " + Math.round(wrapRect.height));
    svg.innerHTML = paths.join("");
  }

  function renderLayer1Hub() {
    const spireContainer = document.getElementById("hubSpireContainer");
    if (!spireContainer) return;

    const ds = CM.getActiveDataset();
    const cfg = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject];
    const entries = ds.entries || [];

    const eyebrowEl = document.getElementById("hubSectorEyebrow");
    const titleEl = document.getElementById("hubSectorTitle");
    const modTitleMap = {
      framework: "统一知识框架",
      practice: CM.state.practiceNavBy === "topic" ? "专题刷题试炼" : "章节刷题试炼",
      book: "多书融合主线目录"
    };
    if (eyebrowEl) {
      eyebrowEl.textContent =
        "AINCRAD SECTOR // " +
        (CM.state.activeSubject === "advanced_algebra" ? "ADVANCED ALGEBRA" : "MATHEMATICAL ANALYSIS") +
        " · " +
        (CM.state.appMode === "practice" ? "PRACTICE" : CM.state.appMode === "book" ? "TEXTBOOK" : "KNOWLEDGE BASE");
    }
    if (titleEl) {
      titleEl.textContent = cfg.shortName + " · " + (modTitleMap[CM.state.appMode] || "统一知识框架");
    }

    const resumeBtn = document.getElementById("hubResumeBtn");
    const resumeLbl = document.getElementById("hubResumeLabel");
    if (resumeBtn && resumeLbl) {
      if (CM.state.lastVisitedFloor && CM.state.lastVisitedFloor.label) {
        resumeBtn.style.display = "";
        resumeLbl.textContent = CM.state.lastVisitedFloor.label;
      } else {
        resumeBtn.style.display = "none";
      }
    }

    // 统计各专题/各章掌握度
    const topicStats = {};
    const chapStats = {};
    for (let i = 0; i < entries.length; i++) {
      const e = entries[i];
      const isMas = CM.state.userProgress.status[e.id] === "mastered";
      if (e.topicId) {
        if (!topicStats[e.topicId]) topicStats[e.topicId] = { total: 0, mastered: 0, kTotal: 0, pTotal: 0 };
        topicStats[e.topicId].total++;
        if (e.category === "knowledge") topicStats[e.topicId].kTotal++;
        else topicStats[e.topicId].pTotal++;
        if (isMas) topicStats[e.topicId].mastered++;
      }
      if (e.chapterSlug) {
        if (!chapStats[e.chapterSlug]) chapStats[e.chapterSlug] = { total: 0, mastered: 0 };
        chapStats[e.chapterSlug].total++;
        if (isMas) chapStats[e.chapterSlug].mastered++;
      }
    }

    if (CM.filter.isTopicNavActive(CM.state)) {
      const topics = (ds.topics || []).slice().sort(function (a, b) {
        return (a.order || 0) - (b.order || 0);
      });

      const rows = [];
      for (let i = 0; i < topics.length; i += 2) {
        const pair = topics.slice(i, i + 2);
        const tierIdx = Math.floor(i / 2);
        const offsetCls = tierIdx % 2 === 1 ? " is-offset-right" : tierIdx > 0 ? " is-offset-left" : "";
        const cardsHtml = pair
          .map(function (tp) {
            const st = topicStats[tp.id] || { total: 0, mastered: 0 };
            const pct = st.total > 0 ? Math.round((st.mastered / st.total) * 100) : 0;
            const flCode = tp.order < 10 ? "0" + tp.order : String(tp.order);
            const cntLabel =
              CM.state.appMode === "framework"
                ? tp.knowledgeCount + " 识"
                : tp.problemCount + " 题";
            return (
              '<button type="button" class="spire-floor-node" data-hub-topic="' +
              CM.utils.escapeHtml(tp.id) +
              '">' +
              '<div class="spire-floor-badge">' +
              '<span class="spire-fl-num">FL.' +
              flCode +
              "</span>" +
              '<span class="spire-fl-tag">SECTOR</span>' +
              "</div>" +
              '<div class="spire-floor-content">' +
              '<div class="spire-floor-head">' +
              '<span class="spire-floor-title">' +
              CM.utils.escapeHtml(tp.title) +
              "</span>" +
              '<span class="spire-floor-counts">' +
              cntLabel +
              "</span>" +
              "</div>" +
              '<div class="spire-floor-sub">' +
              CM.render.renderInlineMathText(tp.subtitle || "", "") +
              "</div>" +
              '<div class="spire-floor-foot">' +
              '<div class="spire-clearance-track"><div class="spire-clearance-fill" style="width:' +
              Math.max(2, pct) +
              '%;"></div></div>' +
              '<span class="spire-clearance-pct">' +
              pct +
              "%</span>" +
              "</div>" +
              "</div>" +
              "</button>"
            );
          })
          .join("");
        rows.push('<div class="spire-tier-row' + offsetCls + '">' + cardsHtml + "</div>");
      }

      spireContainer.innerHTML =
        '<div class="spire-map-wrap" id="spireMapWrap">' +
        '<svg class="spire-bridge-svg" xmlns="http://www.w3.org/2000/svg"></svg>' +
        '<div class="spire-lanes">' +
        rows.join("") +
        "</div></div>";

      const mapWrap = document.getElementById("spireMapWrap");
      requestAnimationFrame(function () {
        drawSpireBridgeLines(mapWrap, topics);
      });
      return;
    }

    // 书本 / 按章节视角：分卷塔层架
    const chapters = ds.chapters || [];
    const volGroups = cfg.volTabs.filter(function (v) {
      return v.key !== "all";
    });
    const volHtml = volGroups
      .map(function (vg, vIdx) {
        const chapsInVol = chapters.filter(function (c) {
          return c.volGroup === vg.key;
        });
        if (!chapsInVol.length) return "";
        const tilesHtml = chapsInVol
          .map(function (c, cIdx) {
            const st = chapStats[c.slug] || { total: 0, mastered: 0 };
            const pct = st.total > 0 ? Math.round((st.mastered / st.total) * 100) : 0;
            const codeNum = vIdx * 15 + cIdx + 1;
            const chCode = "CH." + (codeNum < 10 ? "0" + codeNum : codeNum);
            const cntTxt =
              CM.state.appMode === "practice"
                ? (c.problemCount || 0) + " 题"
                : (c.knowledgeCount || 0) + " 识 · " + (c.problemCount || 0) + " 题";
            return (
              '<button type="button" class="spire-chap-tile" data-hub-chap="' +
              CM.utils.escapeHtml(c.slug) +
              '">' +
              '<div class="spire-chap-top">' +
              '<span class="spire-chap-code">' +
              chCode +
              "</span>" +
              '<span class="spire-chap-cnt">' +
              cntTxt +
              "</span>" +
              "</div>" +
              '<div class="spire-chap-name">' +
              CM.utils.escapeHtml(c.title) +
              "</div>" +
              '<div class="spire-floor-foot">' +
              '<div class="spire-clearance-track"><div class="spire-clearance-fill" style="width:' +
              Math.max(2, pct) +
              '%;"></div></div>' +
              '<span class="spire-clearance-pct">' +
              pct +
              "%</span>" +
              "</div>" +
              "</button>"
            );
          })
          .join("");

        return (
          '<section class="spire-vol-section">' +
          '<div class="spire-vol-head">' +
          '<span class="spire-vol-title">VOL.' +
          (vIdx === 0 ? "I" : "II") +
          " // " +
          CM.utils.escapeHtml(vg.label) +
          "</span>" +
          '<span class="spire-chap-cnt">' +
          chapsInVol.length +
          " 章</span>" +
          "</div>" +
          '<div class="spire-chap-grid">' +
          tilesHtml +
          "</div></section>"
        );
      })
      .join("");

    spireContainer.innerHTML = '<div class="spire-chapters-wrap">' + volHtml + "</div>";
  }

  function openLayer4Inspector(entryId, tab) {
    const drawer = document.getElementById("layer4ExtensionDrawer");
    if (!drawer) return;
    if (entryId) CM.state.layer4EntryId = entryId;
    if (tab) CM.state.layer4Tab = tab;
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

    renderSpatialBreadcrumb();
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
    renderSpatialBreadcrumb();
  }

  async function renderLayer4Content() {
    const bodyEl = document.getElementById("layer4Body");
    const titleEl = document.getElementById("layer4Title");
    if (!bodyEl) return;

    if (CM.state.layer4Tab === "tutor" && CM.tutor && typeof CM.tutor.renderTutorTab === "function") {
      CM.tutor.renderTutorTab(bodyEl, titleEl);
      return;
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

    bodyEl.innerHTML =
      '<div class="l4-inspector-section">' +
      stepperHtml +
      '<div class="l4-sec-label">TARGET ENTRY // 详览对照</div>' +
      '<div class="l4-entry-title">' +
      CM.render.renderInlineMathText(l4DisplayTitle, "") +
      "</div>" +
      '<div class="l4-entry-meta">' +
      l4MetaHtml +
      "</div>" +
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
          openCascadePanel(panelId);
          return;
        }
        if (action === "hub") {
          closeCascadePanel();
          setLayerDepth("hub");
          CM.utils.playSaoSfx("open");
          CM.actions.closeMobileSidebar();
        } else if (action === "graph") {
          closeCascadePanel();
          CM.utils.playSaoSfx("open");
          CM.graph.openGraphModal();
        } else if (action === "dashboard") {
          closeCascadePanel();
          CM.utils.playSaoSfx("open");
          openDashboardModal();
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
        closeCascadePanel();
        setLayerDepth("desk");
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
          setLayerDepth("hub");
          return;
        }
        const act = btn.getAttribute("data-crumb-action");
        if (act === "toggle-l2") {
          toggleLayer2Structure();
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
        setLayerDepth("desk");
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
        syncNavModeButtons();
        renderSidebarFilters();
        setLayerDepth("desk");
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
          syncNavModeButtons();
          renderSidebarFilters();
          renderSubfilterBar();
          setLayerDepth("desk");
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
          syncNavModeButtons();
          renderSidebarFilters();
          renderSubfilterBar();
          setLayerDepth("desk");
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
        setLayerDepth("hub");
      });
    }

    const collapseL2Btn = document.getElementById("collapseLayer2Btn");
    if (collapseL2Btn) {
      collapseL2Btn.addEventListener("click", function () {
        if (CM.state.layer2Floating) {
          CM.state.layer2Floating = false;
          syncLayer2StructurePanel();
          CM.utils.playSaoSfx("back");
        } else {
          CM.state.layer2Collapsed = !CM.state.layer2Collapsed;
          syncLayer2StructurePanel();
          CM.utils.playSaoSfx("select");
        }
      });
    }

    const toggleStructBtn = document.getElementById("toggleStructureBtn");
    if (toggleStructBtn) {
      toggleStructBtn.addEventListener("click", toggleLayer2Structure);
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
          syncLayer2StructurePanel();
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
                renderMainContent();
              }
              setTimeout(function () {
                const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(targetItem.id) + '"]');
                if (cardEl) cardEl.scrollIntoView({ behavior: "smooth", block: "center" });
              }, 30);
            }
          }
          return;
        }

        const l4Act = e.target.closest("[data-l4-action]");
        if (l4Act) {
          const act = l4Act.getAttribute("data-l4-action");
          const eid = l4Act.getAttribute("data-id");
          if (!eid) return;
          if (act === "star") {
            applyToggleStar(eid);
          } else if (act === "mastered") {
            applyMarkMastered(eid);
          } else if (act === "review") {
            applyMarkReview(eid);
          } else if (act === "copy") {
            copyEntryMarkdown(eid);
          } else if (act === "add-note-image") {
            CM.state.pendingNoteImageEntryId = eid;
            const imgInput = document.getElementById("noteImageFileInput");
            if (imgInput) imgInput.click();
          } else if (act === "toggle-note-preview") {
            toggleNotePreview(eid, null);
          } else if (act === "reveal-proof") {
            const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(eid) + '"]');
            const itemObj = CM.state.entryIndex.get(eid);
            if (cardEl && itemObj) {
              if (!CM.state.expandedIds.has(eid)) toggleCardProof(cardEl, itemObj);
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
        handleNoteInputDebounced(eid, ta.value, cardEl);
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
        if (mapWrap && ds) drawSpireBridgeLines(mapWrap, ds.topics || []);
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
        openDashboardModal("profile");
      });
    }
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

  async function jumpToEntryById(entryId, opts) {
    if (!entryId) return false;
    const o = opts || {};
    savePreFocusScopeIfNeeded();
    const inferredSubj =
      String(entryId).indexOf("AA-") === 0 || String(entryId).indexOf("WANG-") === 0
        ? "advanced_algebra"
        : "math_analysis";
    const targetSubj = o.subjectKey || inferredSubj;

    if (targetSubj && targetSubj !== CM.state.activeSubject && CM.actions && typeof CM.actions.switchSubject === "function") {
      await CM.actions.switchSubject(targetSubj);
    } else if (!CM.state.datasets[targetSubj] && CM.filter && typeof CM.filter.ensureSubjectLoaded === "function") {
      await CM.filter.ensureSubjectLoaded(targetSubj);
    }

    if (!CM.state.entryIndex.has(entryId)) {
      CM.utils.showToast("未在当前词库找到条目：" + entryId);
      return false;
    }

    CM.state.statusFilter = "all";
    CM.state.selectedTopic = "all";
    CM.state.selectedStage = "all";
    CM.state.selectedSource = "all";
    CM.state.selectedType = "all";
    CM.state.selectedDiff = "all";
    CM.state.selectedVol = "all";
    CM.state.selectedChap = "all";
    CM.state.selectedSec = "all";
    CM.state.selectedTag = "all";
    CM.state.searchQuery = "";
    const searchInput = document.getElementById("searchInput");
    if (searchInput) searchInput.value = "";

    CM.state.focusedEntryId = entryId;
    CM.state.currentPage = 1;
    if (o.expandProof !== false) {
      CM.state.expandedIds.add(entryId);
    }

    syncNavModeButtons();
    renderSidebarFilters();
    renderSubfilterBar();
    setLayerDepth("desk");

    if (o.openLayer4Tab) {
      openLayer4Inspector(entryId, o.openLayer4Tab);
    }

    const scrollEl = document.getElementById("contentScroll");
    if (scrollEl) scrollEl.scrollTop = 0;

    setTimeout(function () {
      const cardEl = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(entryId) + '"]');
      if (cardEl) {
        cardEl.scrollIntoView({ behavior: "smooth", block: "center" });
        cardEl.classList.remove("is-flash-target");
        void cardEl.offsetWidth;
        cardEl.classList.add("is-flash-target");
      }
    }, 30);

    if (o.toastMsg !== null) {
      CM.utils.showToast(o.toastMsg || ("已定位条目：" + entryId));
    }
    return true;
  }

  function toggleNotePreview(id, cardEl) {
    if (!id) return;
    if (CM.state.previewNoteIds.has(id)) CM.state.previewNoteIds.delete(id);
    else CM.state.previewNoteIds.add(id);
    const item = CM.state.entryIndex.get(id);
    if (cardEl && item) syncCardNoteUI(cardEl, item);
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === id) {
      renderLayer4Content();
    }
  }

  Object.assign(CM.ui, {
    updateSubjectHeaderUI, updateProgressUI, renderChapterListOnly, renderSidebarFilters,
    renderActiveFiltersBar, renderSubfilterBar, renderChapterOverview, buildProofInnerHtml,
    buildNoteDrawerHtml, buildCardHtml, resetSinglePracticeTimer, toggleSinglePracticeTimer,
    syncToolbarModeUI, renderMainContent, syncNavModeButtons, resetAllFilters,
    toggleCardProof, syncCardNoteUI, syncCardStatusDOM, applyMarkMastered,
    applyMarkReview, applyToggleStar, copyEntryMarkdown, toggleNotePreview,
    handleCardInteraction, handleNoteInputDebounced,
    openDashboardModal, handleDashboardModalClick, showLevelUpBanner, openPdfSettingModal, toAnkiMathJaxHtml, exportCurrentToAnkiTsv,
    loadLastFloor, saveLastFloor, openCascadePanel, closeCascadePanel, setLayerDepth,
    toggleLayer2Structure, syncLayer2StructurePanel, renderSpatialBreadcrumb,
    drawSpireBridgeLines, renderLayer1Hub, openLayer4Inspector, closeLayer4Drawer,
    renderLayer4Content, bindHakoniwaEvents, hasCrossFloorQuery, ensureActiveScopeOrHub,
    savePreFocusScopeIfNeeded, restoreScopeAfterFocus, jumpToEntryById
  });
})();
