/**
 * store.js — 统一状态管理器（Single Store）
 * 职责：
 *   1. 收拢全应用三模式状态、筛选条件、分页/单题流/箱庭层级与用户进度状态；
 *   2. 显式定义 framework / practice / book 三模式的合法筛选白名单与切换重置规则，
 *      严禁点击筛选项时隐式强切 appMode；
 *   3. 统一管理偏好持久化读写（localStorage）与状态变更订阅（pub/sub）。
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  const MODE_FILTER_WHITELIST = {
    framework: {
      allowedFilters: new Set([
        "statusFilter", "searchQuery", "selectedTopic", "selectedStage", "selectedKp", "selectedType", "selectedTag"
      ]),
      allowSource: false,
      disallowedSources: new Set(),
      allowDiff: false,
      allowTier: false,
      allowBookQuickBar: false,
      allowPracticeNav: false,
      allowPracticeLayout: false,
      isTypeAllowed: function (t, subjectKey) {
        if (!t || t === "all") return true;
        if (!CM.cfg.KNOWLEDGE_ONLY_TYPES.has(t)) return false;
        if (t === "定理+命题+推论") return true;
        const cfg = CM.cfg.SUBJECT_CONFIG[subjectKey || state.activeSubject];
        return Boolean(cfg && cfg.types.some(function (x) { return x.key === t; }));
      }
    },
    practice: {
      allowedFilters: new Set([
        "statusFilter", "searchQuery", "practiceNavBy", "practiceLayout",
        "selectedTopic", "selectedStage", "selectedKp", "selectedVol", "selectedChap", "selectedSec",
        "selectedSource", "selectedType", "selectedDiff", "selectedTag", "selectedMethodTag", "singleIndex"
      ]),
      allowSource: true,
      disallowedSources: new Set(["core", "fusion"]),
      allowDiff: true,
      allowTier: true,
      allowBookQuickBar: false,
      allowPracticeNav: true,
      allowPracticeLayout: true,
      isTypeAllowed: function (t) {
        return !t || t === "all" || CM.cfg.PROBLEM_ONLY_TYPES.has(t);
      }
    },
    book: {
      allowedFilters: new Set([
        "statusFilter", "searchQuery", "selectedVol", "selectedChap", "selectedSec",
        "selectedSource", "selectedType", "selectedDiff", "selectedTag"
      ]),
      allowSource: true,
      disallowedSources: new Set(),
      allowDiff: true,
      allowTier: true,
      allowBookQuickBar: true,
      allowPracticeNav: false,
      allowPracticeLayout: false,
      isTypeAllowed: function (t, subjectKey) {
        if (!t || t === "all" || t === "定理+命题+推论") return true;
        const cfg = CM.cfg.SUBJECT_CONFIG[subjectKey || state.activeSubject];
        return Boolean(cfg && cfg.types.some(function (x) { return x.key === t; }));
      }
    }
  };

  const state = {
    datasets: {
      math_analysis: null,
      advanced_algebra: null
    },
    entryIndex: new Map(),
    variantsByCoreId: new Map(),
    problemsByKnowledgeId: new Map(),
    dependentsByKnowledgeId: new Map(),
    refutersByKnowledgeId: new Map(),
    notationMap: new Map(),
    selectedProofTab: new Map(),
    unlockedGraphSpoilers: new Set(),
    activeSubject: "math_analysis",
    pdfBaseDir: "../",
    wallpaper: Object.assign({}, CM.cfg.DEFAULT_WALLPAPER_CFG),

    layerDepth: "hub",
    layer2Collapsed: false,
    layer2Floating: false,
    layer4Open: false,
    layer4Tab: "inspector",
    layer4EntryId: null,
    activeCascadePanel: null,
    lastVisitedFloor: null,

    appMode: "framework",
    statusFilter: "all",
    practiceNavBy: "topic",
    practiceLayout: "list",
    selectedTopic: "all",
    selectedStage: "all",
    selectedKp: "all",
    includeSecondaryKp: false,
    selectedDiffLevels: [],
    showVariantsInList: false,
    selectedMethodTag: "all",
    openVariantGroups: new Set(),
    v3Overrides: (function () {
      try {
        const raw = localStorage.getItem(CM.cfg.V3_OVERRIDES_STORAGE_KEY);
        const parsed = raw ? JSON.parse(raw) : null;
        return parsed && typeof parsed === "object" ? parsed : {};
      } catch (e) { return {}; }
    })(),
    singleIndex: 0,
    singleTimerSec: 0,
    singleTimerRunning: false,
    singleTimerHandle: null,

    selectedSource: "all",
    selectedType: "all",
    selectedDiff: "all",
    problemTierScope: (function () {
      try {
        const v = localStorage.getItem(CM.cfg.PROBLEM_TIER_SCOPE_KEY);
        return v === "core_challenge" || v === "all" ? v : "core";
      } catch (e) { return "core"; }
    })(),
    selectedVol: "all",
    selectedChap: "all",
    selectedSec: "all",
    selectedTag: "all",
    searchQuery: "",
    focusedEntryId: null,
    preFocusScope: null,

    currentPage: 1,
    pageSize: 30,
    expandAllOnPage: false,
    expandedIds: new Set(),
    openHintIds: new Set(),
    openNoteIds: new Set(),
    previewNoteIds: new Set(),

    pendingImportData: null,
    pendingImportTutorMemory: null,
    pendingNoteImageEntryId: null,
    desktopServerMode: false,
    progressRev: 0,

    userProgress: {
      starred: {},
      status: {},
      notes: {},
      noteImages: {},
      reviewMeta: {},
      xpProfile: {
        bonusExp: {
          checkIn: 0,
          timelyReview: 0
        },
        streakDays: 0,
        lastCheckInDate: "",
        selectedTitleId: "auto",
        lastKnownLevel: 0,
        growthLog: []
      },
      meta: {
        updatedAt: 0,
        lastExportAt: 0,
        changesSinceExport: 0
      }
    }
  };

  const listeners = new Set();

  function subscribe(fn) {
    if (typeof fn !== "function") return function () {};
    listeners.add(fn);
    return function () {
      listeners.delete(fn);
    };
  }

  function notify(eventType, detail) {
    listeners.forEach(function (fn) {
      try {
        fn(eventType || "state", detail || null, state);
      } catch (e) {}
    });
  }

  function readPref(key, fallback) {
    try {
      const val = localStorage.getItem(key);
      return val !== null ? val : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function writePref(key, val) {
    try {
      if (val === null || val === undefined) {
        localStorage.removeItem(key);
      } else {
        localStorage.setItem(key, String(val));
      }
    } catch (e) {}
  }

  function getModeRules(mode) {
    return MODE_FILTER_WHITELIST[mode || state.appMode] || MODE_FILTER_WHITELIST.framework;
  }

  /**
   * 按当前模式的合法筛选白名单净化筛选状态，杜绝跨模式残留或空分类冲突。
   */
  function sanitizeFiltersForMode(mode) {
    const m = mode || state.appMode;
    const rules = getModeRules(m);

    if (!rules.allowSource) {
      state.selectedSource = "all";
    } else if (state.selectedSource !== "all" && rules.disallowedSources && rules.disallowedSources.has(state.selectedSource)) {
      state.selectedSource = "all";
    }

    if (!rules.allowDiff) {
      state.selectedDiff = "all";
      state.selectedDiffLevels = [];
    }

    if (!rules.allowedFilters.has("selectedKp")) {
      state.selectedKp = "all";
      state.includeSecondaryKp = false;
    }

    if (!rules.allowedFilters.has("selectedMethodTag")) {
      state.selectedMethodTag = "all";
    }

    if (m !== "practice") {
      state.selectedDiffLevels = [];
      state.includeSecondaryKp = false;
    }

    if (!rules.isTypeAllowed(state.selectedType, state.activeSubject)) {
      state.selectedType = "all";
    }

    // 书本模式下：若同时选了仅知识类类型与具体题目难度/分层，互斥清理另一项（绝不强切模式）
    if (m === "book" && CM.cfg.KNOWLEDGE_ONLY_TYPES.has(state.selectedType)) {
      if (state.selectedDiff !== "all") state.selectedDiff = "all";
    }

    if (!rules.allowPracticeNav) {
      // 保留用户偏好的 practiceNavBy 供下次回到刷题模式使用，但不污染当前模式
    }
  }

  function setSubject(subjectKey) {
    if (!CM.cfg.SUBJECT_CONFIG[subjectKey]) return false;
    state.activeSubject = subjectKey;
    writePref(CM.cfg.SUBJECT_KEY, subjectKey);
    state.focusedEntryId = null;
    state.preFocusScope = null;
    state.selectedTopic = "all";
    state.selectedStage = "all";
    state.selectedKp = "all";
    state.selectedMethodTag = "all";
    state.selectedSource = "all";
    state.selectedType = "all";
    state.selectedDiff = "all";
    state.selectedVol = "all";
    state.selectedChap = "all";
    state.selectedSec = "all";
    state.selectedTag = "all";
    state.currentPage = 1;
    state.singleIndex = 0;
    state.expandAllOnPage = false;
    state.expandedIds.clear();
    state.openHintIds.clear();
    state.selectedKp = "all";
    state.includeSecondaryKp = false;
    state.selectedMethodTag = "all";
    state.selectedDiffLevels = [];
    sanitizeFiltersForMode(state.appMode);
    notify("subject", { subject: subjectKey });
    return true;
  }

  function setMode(nextMode, opts) {
    if (!CM.cfg.VALID_APP_MODES.has(nextMode)) return false;
    const o = opts || {};
    state.focusedEntryId = null;
    state.preFocusScope = null;
    state.appMode = nextMode;
    writePref(CM.cfg.APP_MODE_KEY, nextMode);

    state.expandAllOnPage = false;
    state.expandedIds.clear();
    state.openHintIds.clear();
    state.selectedKp = "all";
    state.includeSecondaryKp = false;
    state.selectedMethodTag = "all";
    state.selectedDiffLevels = [];

    if (o.practiceNavBy === "topic" || o.practiceNavBy === "chapter") {
      state.practiceNavBy = o.practiceNavBy;
    }
    if (o.practiceLayout === "list" || o.practiceLayout === "single") {
      state.practiceLayout = o.practiceLayout;
    }
    if (o.selectedTopic !== undefined) {
      state.selectedTopic = o.selectedTopic;
      state.selectedStage = "all";
      state.selectedKp = "all";
    }
    if (o.selectedChap !== undefined) {
      state.selectedChap = o.selectedChap;
      state.selectedSec = "all";
    }
    if (o.selectedVol !== undefined) {
      state.selectedVol = o.selectedVol;
    }

    sanitizeFiltersForMode(nextMode);
    state.currentPage = 1;
    state.singleIndex = 0;
    notify("mode", { mode: nextMode, opts: o });
    return true;
  }

  /**
   * 更新单项筛选条件（严格在当前模式白名单内生效，严禁隐式切换 appMode）。
   */
  function setFilter(key, value) {
    const rules = getModeRules(state.appMode);
    const val = value == null ? "all" : value;
    state.focusedEntryId = null;

    if (key === "searchQuery") {
      state.searchQuery = String(value || "");
      state.currentPage = 1;
      state.singleIndex = 0;
      notify("filter", { key: key, value: state.searchQuery });
      return { applied: true, note: "" };
    }

    if (!rules.allowedFilters.has(key)) {
      return { applied: false, note: "当前模式不支持该筛选项" };
    }

    let note = "";
    if (key === "selectedSource") {
      if (!rules.allowSource || (rules.disallowedSources && rules.disallowedSources.has(val))) {
        return { applied: false, note: "当前模式下该来源无匹配条目" };
      }
      state.selectedSource = val;
    } else if (key === "selectedType") {
      if (!rules.isTypeAllowed(val, state.activeSubject)) {
        return { applied: false, note: "当前模式下不适用该条目类型" };
      }
      state.selectedType = val;
      if (state.appMode === "book" && CM.cfg.KNOWLEDGE_ONLY_TYPES.has(val) && state.selectedDiff !== "all") {
        state.selectedDiff = "all";
        note = "已清空题目难度限制";
      }
    } else if (key === "selectedDiff") {
      if (!rules.allowDiff) {
        return { applied: false, note: "知识库模式无题目难度筛选" };
      }
      state.selectedDiff = val;
      if (state.appMode === "book" && val !== "all" && CM.cfg.KNOWLEDGE_ONLY_TYPES.has(state.selectedType)) {
        state.selectedType = "all";
        note = "已清空理论类型限制";
      }
    } else if (key === "selectedVol") {
      state.selectedVol = val;
      state.selectedChap = "all";
      state.selectedSec = "all";
    } else if (key === "selectedChap") {
      state.selectedChap = val;
      state.selectedSec = "all";
    } else if (key === "selectedTopic") {
      state.selectedTopic = val;
      state.selectedStage = "all";
      state.selectedKp = "all";
    } else if (key === "selectedStage") {
      state.selectedStage = val;
      state.selectedKp = "all";
    } else {
      state[key] = val;
    }

    state.currentPage = 1;
    state.singleIndex = 0;
    notify("filter", { key: key, value: state[key], note: note });
    return { applied: true, note: note };
  }

  function resetFilters(scope) {
    state.focusedEntryId = null;
    state.selectedSource = "all";
    state.selectedType = "all";
    state.selectedDiff = "all";
    state.selectedDiffLevels = [];
    state.selectedTag = "all";
    state.selectedMethodTag = "all";
    state.includeSecondaryKp = false;
    const isKeepScopeObj = scope && typeof scope === "object" && scope.keepScope;
    if (scope === "all" || isKeepScopeObj) {
      state.statusFilter = "all";
      state.searchQuery = "";
      state.selectedStage = "all";
      state.selectedKp = "all";
      state.selectedVol = "all";
      state.selectedSec = "all";
    }
    if (scope === "all") {
      state.selectedTopic = "all";
      state.selectedChap = "all";
      state.preFocusScope = null;
    }
    state.currentPage = 1;
    state.singleIndex = 0;
    sanitizeFiltersForMode(state.appMode);
    notify("resetFilters", { scope: isKeepScopeObj ? "keepScope" : (scope || "popover") });
  }

  function setPracticeNavBy(nextNav) {
    if (nextNav !== "topic" && nextNav !== "chapter") return false;
    state.focusedEntryId = null;
    state.practiceNavBy = nextNav;
    state.currentPage = 1;
    state.singleIndex = 0;
    notify("practiceNav", { practiceNavBy: nextNav });
    return true;
  }

  function setPracticeLayout(nextLayout) {
    if (nextLayout !== "list" && nextLayout !== "single") return false;
    state.practiceLayout = nextLayout;
    if (nextLayout === "single") {
      state.singleIndex = (state.currentPage - 1) * state.pageSize;
    } else {
      state.currentPage = Math.floor(state.singleIndex / state.pageSize) + 1;
    }
    notify("practiceLayout", { practiceLayout: nextLayout });
    return true;
  }

  function setProblemTierScope(scope) {
    const valid = ["core", "core_challenge", "all"];
    const next = valid.indexOf(scope) !== -1 ? scope : "core";
    state.problemTierScope = next;
    writePref(CM.cfg.PROBLEM_TIER_SCOPE_KEY, next);
    state.currentPage = 1;
    state.singleIndex = 0;
    notify("tierScope", { problemTierScope: next });
    return true;
  }

  function setTheme(theme) {
    const next = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    if (CM.storage && typeof CM.storage.syncWindowThemeColor === "function") {
      CM.storage.syncWindowThemeColor(next);
    }
    writePref(CM.cfg.THEME_KEY, next);
    notify("theme", { theme: next });
    return next;
  }

  function setPdfBaseDir(rawDir) {
    state.pdfBaseDir = CM.pdf.normalizePdfBaseDir(rawDir);
    writePref(CM.cfg.PDF_DIR_KEY, state.pdfBaseDir);
    notify("pdfBaseDir", { pdfBaseDir: state.pdfBaseDir });
    return state.pdfBaseDir;
  }

  function loadLastFloor() {
    const raw = readPref(CM.cfg.LAST_FLOOR_KEY, null);
    if (!raw) return null;
    try {
      const parsed = JSON.parse(raw);
      if (parsed && typeof parsed === "object" && parsed.subject && parsed.appMode) {
        state.lastVisitedFloor = parsed;
        return parsed;
      }
    } catch (e) {}
    return null;
  }

  function saveLastFloor() {
    const isTopic = CM.filter && CM.filter.isTopicNavActive(state);
    const ds = getActiveDataset();
    let label = "";
    if (isTopic && state.selectedTopic !== "all") {
      const tp = ds.topicMap ? ds.topicMap.get(state.selectedTopic) : null;
      label = tp ? "FL." + (tp.order < 10 ? "0" + tp.order : tp.order) + " " + tp.title : state.selectedTopic;
    } else if (!isTopic && state.selectedChap !== "all") {
      const ch = ds.chapterMap ? ds.chapterMap.get(state.selectedChap) : null;
      label = ch ? ch.title : state.selectedChap;
    } else {
      return;
    }
    state.lastVisitedFloor = {
      subject: state.activeSubject,
      appMode: state.appMode,
      practiceNavBy: state.practiceNavBy,
      selectedTopic: state.selectedTopic,
      selectedChap: state.selectedChap,
      label: label,
      ts: Date.now()
    };
    writePref(CM.cfg.LAST_FLOOR_KEY, JSON.stringify(state.lastVisitedFloor));
    notify("lastFloor", state.lastVisitedFloor);
  }

  function getActiveDataset() {
    return state.datasets[state.activeSubject] || {
      chapters: [],
      topics: [],
      entries: [],
      chapterMap: new Map(),
      topicMap: new Map()
    };
  }

  function bumpProgressRev() {
    state.progressRev = (state.progressRev || 0) + 1;
    notify("progressRev", { progressRev: state.progressRev });
  }

  CM.state = state;
  CM.bumpProgressRev = bumpProgressRev;
  CM.getActiveDataset = getActiveDataset;
  CM.store = {
    state: state,
    MODE_FILTER_WHITELIST: MODE_FILTER_WHITELIST,
    getModeRules: getModeRules,
    subscribe: subscribe,
    notify: notify,
    readPref: readPref,
    writePref: writePref,
    sanitizeFiltersForMode: sanitizeFiltersForMode,
    setSubject: setSubject,
    setMode: setMode,
    setFilter: setFilter,
    resetFilters: resetFilters,
    setPracticeNavBy: setPracticeNavBy,
    setPracticeLayout: setPracticeLayout,
    setProblemTierScope: setProblemTierScope,
    setTheme: setTheme,
    setPdfBaseDir: setPdfBaseDir,
    loadLastFloor: loadLastFloor,
    saveLastFloor: saveLastFloor,
    getActiveDataset: getActiveDataset,
    bumpProgressRev: bumpProgressRev
  };
})();
