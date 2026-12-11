/**
 * ui_hub.js — Layer 01/02 箱庭导航、专题骨架、跨模块桥梁、级联面板与全局进度 HUD
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  function updateSubjectHeaderUI() {
    document.querySelectorAll("[data-subject]").forEach(function (btn) {
      const isAct = btn.getAttribute("data-subject") === CM.state.activeSubject;
      btn.classList.toggle("active", isAct);
      btn.setAttribute("aria-selected", isAct ? "true" : "false");
    });
  }

  function updateProgressCountersOnly() {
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
  }

  function updateProgressUI() {
    updateProgressCountersOnly();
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

  function patchFilterPills(container, attrName, items, counts, activeKey) {
    if (!container) return;
    const existing = container.children;
    let canPatch = existing.length === items.length && items.length > 0;
    if (canPatch) {
      for (let i = 0; i < items.length; i++) {
        if (existing[i].getAttribute(attrName) !== items[i].key) {
          canPatch = false;
          break;
        }
      }
    }
    if (canPatch) {
      for (let i = 0; i < items.length; i++) {
        const btn = existing[i];
        const key = items[i].key;
        const cnt = counts[key] || 0;
        const isAct = activeKey === key;
        btn.classList.toggle("active", isAct);
        btn.classList.toggle("is-zero", cnt === 0 && !isAct);
        const cntEl = btn.querySelector(".pill-cnt");
        if (cntEl) cntEl.textContent = String(cnt);
      }
      return;
    }
    container.innerHTML = items
      .map(function (it) {
        const cnt = counts[it.key] || 0;
        const act = activeKey === it.key ? " active" : "";
        const zeroCls = cnt === 0 && !act ? " is-zero" : "";
        return (
          '<button type="button" class="pill-btn' +
          act +
          zeroCls +
          '" ' +
          attrName +
          '="' +
          CM.utils.escapeHtml(it.key) +
          '">' +
          CM.utils.escapeHtml(it.label) +
          '<span class="pill-cnt">' +
          cnt +
          "</span></button>"
        );
      })
      .join("");
  }

  function patchVolTabs(container, items, activeKey) {
    if (!container) return;
    const existing = container.children;
    let canPatch = existing.length === items.length && items.length > 0;
    if (canPatch) {
      for (let i = 0; i < items.length; i++) {
        if (existing[i].getAttribute("data-vol-filter") !== items[i].key) {
          canPatch = false;
          break;
        }
      }
    }
    if (canPatch) {
      for (let i = 0; i < items.length; i++) {
        existing[i].classList.toggle("active", items[i].key === activeKey);
      }
      return;
    }
    container.innerHTML = items
      .map(function (v) {
        const act = activeKey === v.key ? " active" : "";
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

  function renderSidebarFilters() {
    const cfg = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject];
    const facets = CM.filter.computeFacetCounts();

    const srcSec = document.getElementById("sourceFilterSection");
    const tierSec = document.getElementById("tierFilterSection");
    const diffSec = document.getElementById("diffFilterSection");
    const srcLbl = document.getElementById("sourceFilterLabel");
    const hasTieredData = Boolean(
      facets.tierCounts && (facets.tierCounts.core || facets.tierCounts.challenge || facets.tierCounts.archive)
    );
    if (srcSec) srcSec.style.display = CM.state.appMode === "framework" ? "none" : "";
    if (tierSec) tierSec.style.display = CM.state.appMode === "framework" || !hasTieredData ? "none" : "";
    if (diffSec) diffSec.style.display = CM.state.appMode === "framework" ? "none" : "";
    if (srcLbl) srcLbl.textContent = CM.state.appMode === "practice" ? "题目来源" : "书目来源";

    // 1. 来源胶囊（知识库模式完全隐藏；刷题模式仅展示含题目的书源，避免空分类）
    const srcEl = document.getElementById("sourcePillsContainer");
    if (srcEl) {
      const visibleSources = cfg.sources.filter(function (s) {
        if (s.key === "all") return true;
        if (CM.state.appMode === "practice" && (s.key === "core" || s.key === "fusion")) return false;
        return true;
      });
      patchFilterPills(srcEl, "data-source-filter", visibleSources, facets.sourceCounts, CM.state.selectedSource);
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
      patchFilterPills(typeEl, "data-type-filter", visibleTypes, facets.typeCounts, CM.state.selectedType);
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

    // 2C. 三态精刷范围分段按钮（精刷核心 / 含进阶 / 全库）
    const tierEl = document.getElementById("tierPillsContainer");
    if (tierEl && CM.cfg.PROBLEM_TIER_SCOPE_OPTIONS) {
      patchFilterPills(
        tierEl,
        "data-tier-scope",
        CM.cfg.PROBLEM_TIER_SCOPE_OPTIONS,
        facets.tierCounts || { all: 0 },
        CM.state.problemTierScope || "core"
      );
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
      patchFilterPills(diffEl, "data-diff-filter", diffs, facets.diffCounts, CM.state.selectedDiff);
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
      patchVolTabs(volEl, cfg.volTabs, CM.state.selectedVol);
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

    // 2. 模式一（刷题模式）：紧凑提示条 + 分层速筛条 + 返回对应知识专题框架
    if (CM.state.appMode === "practice") {
      const facets = CM.filter.computeFacetCounts();
      const tc = facets.tierCounts || {};
      const hasTiers = Boolean(tc.core || tc.challenge || tc.archive);
      const tierStripHtml = hasTiers && CM.cfg.PROBLEM_TIER_SCOPE_OPTIONS
        ? '<div class="practice-tier-strip" aria-label="精刷范围切换">' +
          '<span class="practice-tier-label">精刷范围</span>' +
          CM.cfg.PROBLEM_TIER_SCOPE_OPTIONS.map(function (opt) {
            const cnt = tc[opt.key] || 0;
            const act = (CM.state.problemTierScope || "core") === opt.key ? " active" : "";
            return (
              '<button type="button" class="pill-btn' +
              act +
              (cnt === 0 && !act ? " is-zero" : "") +
              '" data-tier-scope="' +
              CM.utils.escapeHtml(opt.key) +
              '">' +
              CM.utils.escapeHtml(opt.label) +
              '<span class="pill-cnt">' +
              cnt +
              "</span></button>"
            );
          }).join("") +
          "</div>"
        : "";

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
            "</div>" +
            tierStripHtml +
            "</div>";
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
            "</div></div>" +
            tierStripHtml +
            "</div>";
          return;
        }
      }
      container.innerHTML = tierStripHtml ? '<div class="practice-banner-card">' + tierStripHtml + "</div>" : "";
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
  function syncNavModeButtons() {
    document.querySelectorAll("[data-app-mode]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-app-mode") === CM.state.appMode);
    });
    document.querySelectorAll("[data-status-filter]").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-status-filter") === CM.state.statusFilter);
    });
    CM.ui.syncToolbarModeUI();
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
    if (CM.store && typeof CM.store.resetFilters === "function") {
      CM.store.resetFilters({ keepScope: true, keepMode: true });
    } else {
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
    }

    const searchInput = document.getElementById("searchInput");
    if (searchInput) searchInput.value = "";

    const hasScope = prevFocus
      ? restoreScopeAfterFocus(prevFocus, true)
      : ensureActiveScopeOrHub(true);
    syncNavModeButtons();
    renderSidebarFilters();
    renderSubfilterBar();
    if (hasScope) {
      CM.ui.renderMainContent();
    }
  }

  function loadLastFloor() {
    if (CM.store && typeof CM.store.loadLastFloor === "function") {
      return CM.store.loadLastFloor();
    }
    try {
      const raw = localStorage.getItem(CM.cfg.LAST_FLOOR_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") CM.state.lastVisitedFloor = parsed;
      }
    } catch (e) {}
  }

  function saveLastFloor() {
    if (CM.store && typeof CM.store.saveLastFloor === "function") {
      return CM.store.saveLastFloor();
    }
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
      CM.ui.resetSinglePracticeTimer();
      CM.ui.closeLayer4Drawer();
      renderLayer1Hub();
      renderSpatialBreadcrumb();
    } else {
      saveLastFloor();
      CM.ui.renderMainContent();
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
      CM.ui.openLayer4Inspector(entryId, o.openLayer4Tab);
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


  Object.assign(CM.ui, {
    updateSubjectHeaderUI,
    updateProgressCountersOnly,
    updateProgressUI,
    renderChapterListOnly,
    renderSidebarFilters,
    renderActiveFiltersBar,
    renderSubfilterBar,
    renderChapterOverview,
    syncNavModeButtons,
    hasCrossFloorQuery,
    ensureActiveScopeOrHub,
    savePreFocusScopeIfNeeded,
    restoreScopeAfterFocus,
    resetAllFilters,
    loadLastFloor,
    saveLastFloor,
    openCascadePanel,
    closeCascadePanel,
    setLayerDepth,
    toggleLayer2Structure,
    syncLayer2StructurePanel,
    renderSpatialBreadcrumb,
    drawSpireBridgeLines,
    renderLayer1Hub,
    jumpToEntryById
  });
})();
