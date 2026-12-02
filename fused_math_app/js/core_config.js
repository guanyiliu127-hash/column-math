/**
 * core_config.js — 应用配置常量、全局状态容器与基础纯工具函数
 */
(function () {
  "use strict";

  const CM = (window.ColumnMath = window.ColumnMath || {
    cfg: {},
    state: null,
    utils: {},
    pdf: {},
    storage: {},
    render: {},
    filter: {},
    graph: {},
    progression: {},
    ui: {},
    actions: {}
  });

  const STORAGE_KEY = "fused_math_workbench_state_v1";
  const THEME_KEY = "fused_math_workbench_theme_v1";
  const SUBJECT_KEY = "fused_math_workbench_subject_v1";
  const PDF_DIR_KEY = "fused_math_workbench_pdf_dir_v1";
  const WALLPAPER_KEY = "column_math_wallpaper_v7";
  const DEFAULT_WALLPAPER_URL = "assets/wallpaper_234.jpg";
  const SAO_WALLPAPER_PRESETS = [
    {
      id: "asuna_kob",
      title: "血盟骑士 · 亚丝娜",
      sector: "SAO // AINCRAD",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpaper_234.jpg",
      paper: 26,
      vivid: 92,
      posY: 50
    },
    {
      id: "alice_golden",
      title: "整合骑士 · 爱丽丝",
      sector: "ALICIZATION",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpapers/alice_golden_light.webp",
      paper: 44,
      vivid: 90,
      posY: 46
    },
    {
      id: "aincrad_streets",
      title: "初始之街 · 亚丝娜&莉兹",
      sector: "AINCRAD // TOWN",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpapers/aincrad_town_streets.webp",
      paper: 68,
      vivid: 88,
      posY: 42
    },
    {
      id: "asuna_ripple",
      title: "水波涟漪 · 亚丝娜",
      sector: "SAO // AZURE",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpapers/asuna_water_ripple.webp",
      paper: 68,
      vivid: 88,
      posY: 38
    },
    {
      id: "yuuki_asuna_sky",
      title: "圣母圣咏 · 有纪&亚丝娜",
      sector: "ALO // SKY",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpapers/yuuki_asuna_sky.webp",
      paper: 70,
      vivid: 86,
      posY: 35
    },
    {
      id: "floor22_lake",
      title: "第22层 · 翠湖天柱",
      sector: "AINCRAD // FL.22",
      tone: "light",
      toneLabel: "浅色",
      url: "assets/wallpapers/floor22_lake.webp",
      paper: 70,
      vivid: 86,
      posY: 50
    },
    {
      id: "aincrad_horizon",
      title: "夕凪海平 · 双影余晖",
      sector: "FL.75 // HORIZON",
      tone: "both",
      toneLabel: "通用",
      url: "assets/wallpapers/aincrad_horizon_sunset.webp",
      paper: 66,
      vivid: 88,
      posY: 48
    },
    {
      id: "aincrad_stairs",
      title: "浮游城 · 夕照石阶",
      sector: "AINCRAD // DUSK",
      tone: "both",
      toneLabel: "通用",
      url: "assets/wallpapers/aincrad_stone_stairs.webp",
      paper: 72,
      vivid: 86,
      posY: 40
    },
    {
      id: "aincrad_reunion",
      title: "破晓全员 · 艾恩葛朗特",
      sector: "SAO // KEY ART",
      tone: "dark",
      toneLabel: "深色",
      url: "assets/wallpapers/aincrad_reunion_4k.webp",
      paper: 72,
      vivid: 88,
      posY: 45
    },
    {
      id: "aincrad_citadel",
      title: "浮游城 · 城堡剪影",
      sector: "CITADEL",
      tone: "dark",
      toneLabel: "深色",
      url: "assets/wallpapers/aincrad_citadel.webp",
      paper: 72,
      vivid: 88,
      posY: 45
    },
    {
      id: "crossed_swords",
      title: "星夜双剑 · 归宿",
      sector: "FL.22 // NIGHT",
      tone: "dark",
      toneLabel: "深色",
      url: "assets/wallpapers/crossed_swords_night.webp",
      paper: 68,
      vivid: 90,
      posY: 52
    },
    {
      id: "dual_blades_dark",
      title: "二刀流 · 黑衣剑士",
      sector: "BLACK SWORDSMAN",
      tone: "dark",
      toneLabel: "深色",
      url: "assets/wallpapers/dual_blades_dark.webp",
      paper: 74,
      vivid: 88,
      posY: 42
    }
  ];
  const DEFAULT_WALLPAPER_CFG = {
    enabled: true,
    presetId: "asuna_kob",
    fit: "cover",
    zoom: 100,
    posY: 50,
    vivid: 92,
    paper: 26,
    blur: 0,
    customDataUrl: ""
  };

  const DAY_MS = 24 * 60 * 60 * 1000;
  const SRS_INTERVALS = [1, 3, 7, 15, 30];

  const THEOREM_FAMILY_TYPES = new Set(["定理", "命题", "推论/引理"]);
  const KNOWLEDGE_ONLY_TYPES = new Set(["定理", "定理+命题+推论", "命题", "推论/引理", "定义/概念", "深化/注记", "讲义/方法", "反例/辨析"]);
  const PROBLEM_ONLY_TYPES = new Set(["例题/典例", "练习/习题", "补充/总习题"]);
  const IDB_NAME = "fused_math_workbench_db_v1";
  const IDB_STORE = "kv";
  const IDB_PROGRESS_KEY = "userProgress";

  // 工作区 11 本原书 PDF 文件精准映射表（相对于工作区根目录）
  const PDF_FILES = {
    ecnu_vol1: "01_原书PDF资料/01_数学分析教材/华东师范大学数学分析+第5版+上+华东师范大学数学系.pdf",
    ecnu_vol2: "01_原书PDF资料/01_数学分析教材/华东师范大学数学分析+第5版+下+华东师范大学数学系.pdf",
    xie_vol1: "01_原书PDF资料/02_数学分析习题与答案/【习题集】谢惠民第二版-上-加书签、颜色加深、清晰化.pdf",
    xie_vol2: "01_原书PDF资料/02_数学分析习题与答案/【习题集】谢惠民第二版-下-加书签、颜色加深、修复.pdf",
    xie_ans: "01_原书PDF资料/02_数学分析习题与答案/【答案】谢惠民答案-重排.pdf",
    cheng_vol1: "01_原书PDF资料/01_数学分析教材/数学分析讲义（第一册） (程艺、陈卿、李平) (Z-Library).pdf",
    cheng_vol2: "01_原书PDF资料/01_数学分析教材/数学分析讲义（第二册） (程艺，陈卿，李平) (Z-Library).pdf",
    cheng_vol3: "01_原书PDF资料/01_数学分析教材/数学分析讲义（第三册） (程艺，陈卿，李平，许斌) (Z-Library).pdf",
    liyang_ma1: "01_原书PDF资料/04_李扬强化讲义PDF/2027李扬+数学分析强化讲义上册_new0815.pdf",
    liyang_ma2: "01_原书PDF资料/04_李扬强化讲义PDF/27李扬_数学分析强化讲义下册_1006.pdf",
    wang_aa: "01_原书PDF资料/03_高等代数教材/高等代数+第五版+王萼芳(缺206,207页).pdf"
  };

  const KATEX_MACROS = {
    "\\arccot": "\\operatorname{arccot}",
    "\\arcsec": "\\operatorname{arcsec}",
    "\\arccsc": "\\operatorname{arccsc}",
    "\\sh": "\\operatorname{sh}",
    "\\ch": "\\operatorname{ch}",
    "\\th": "\\operatorname{th}",
    "\\sgn": "\\operatorname{sgn}",
    "\\rank": "\\operatorname{rank}",
    "\\tr": "\\operatorname{tr}",
    "\\diag": "\\operatorname{diag}",
    "\\xlongequal": "\\stackrel{#1}{=}",
    "\\varlimsup": "\\limsup",
    "\\varliminf": "\\liminf",
    "\\Box": "\\square",
    "\\leqslant": "\\leq",
    "\\geqslant": "\\geq",
    "\\iiiint": "\\int\\!\\!\\!\\int\\!\\!\\!\\int\\!\\!\\!\\int",
    "\\idotsint": "\\int\\!\\!\\cdots\\!\\!\\int"
  };

  const SUBJECT_CONFIG = {
    math_analysis: {
      shortName: "数学分析",
      globalVar: "__FUSED_MA_GZ_B64__",
      scriptFile: "data_ma.js",
      volTabs: [
        { key: "all", label: "全书" },
        { key: "上册", label: "上册" },
        { key: "下册", label: "下册" }
      ],
      sources: [
        { key: "all", label: "全部" },
        { key: "core", label: "华师大主线" },
        { key: "fusion", label: "多书深化" },
        { key: "xie", label: "谢惠民" },
        { key: "cheng", label: "程艺" },
        { key: "liyang", label: "李扬强化" }
      ],
      types: [
        { key: "all", label: "全部" },
        { key: "定理", label: "定理" },
        { key: "定理+命题+推论", label: "定理+命题+推论" },
        { key: "命题", label: "命题" },
        { key: "推论/引理", label: "推论/引理" },
        { key: "定义/概念", label: "定义/概念" },
        { key: "深化/注记", label: "深化注记" },
        { key: "讲义/方法", label: "讲义/方法" },
        { key: "反例/辨析", label: "反例" },
        { key: "例题/典例", label: "例题/典例" },
        { key: "练习/习题", label: "练习/习题" }
      ]
    },
    advanced_algebra: {
      shortName: "高等代数",
      globalVar: "__FUSED_AA_GZ_B64__",
      scriptFile: "data_aa.js",
      volTabs: [
        { key: "all", label: "全书" },
        { key: "第1–5章", label: "1–5章" },
        { key: "第6–10章及附录", label: "6–10+附" }
      ],
      sources: [
        { key: "all", label: "全部" },
        { key: "core", label: "王高代主线" },
        { key: "fusion", label: "多书深化" },
        { key: "wang", label: "王高代原书" },
        { key: "liyang", label: "李扬强化" }
      ],
      types: [
        { key: "all", label: "全部" },
        { key: "定理", label: "定理" },
        { key: "定理+命题+推论", label: "定理+命题+推论" },
        { key: "命题", label: "命题" },
        { key: "推论/引理", label: "推论/引理" },
        { key: "定义/概念", label: "定义/概念" },
        { key: "深化/注记", label: "深化注记" },
        { key: "讲义/方法", label: "讲义/方法" },
        { key: "例题/典例", label: "例题/典例" },
        { key: "补充/总习题", label: "补充/总习题" },
        { key: "练习/习题", label: "课后习题" }
      ]
    }
  };

  const APP_MODE_KEY = "fused_math_app_mode_v1";
  const LAST_FLOOR_KEY = "column_math_last_floor_v1";
  const VALID_APP_MODES = new Set(["practice", "framework", "book"]);

  function playSaoSfx(kind) {
    try {
      if (window.ColumnMathAudio && typeof window.ColumnMathAudio.playSfx === "function") {
        window.ColumnMathAudio.playSfx(kind);
      }
    } catch (e) {}
  }

  const state = {
    datasets: {
      math_analysis: null,
      advanced_algebra: null
    },
    entryIndex: new Map(),
    activeSubject: "math_analysis",
    pdfBaseDir: "../",
    wallpaper: Object.assign({}, DEFAULT_WALLPAPER_CFG),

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
    singleIndex: 0,
    singleTimerSec: 0,
    singleTimerRunning: false,
    singleTimerHandle: null,

    selectedSource: "all",
    selectedType: "all",
    selectedDiff: "all",
    selectedVol: "all",
    selectedChap: "all",
    selectedSec: "all",
    selectedTag: "all",
    searchQuery: "",
    focusedEntryId: null,

    currentPage: 1,
    pageSize: 30,
    expandAllOnPage: false,
    expandedIds: new Set(),
    openNoteIds: new Set(),
    previewNoteIds: new Set(),

    pendingImportData: null,
    pendingNoteImageEntryId: null,
    desktopServerMode: false,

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

  /* ==========================================================================
     工具函数与持久化
     ========================================================================== */
  function normalizePdfBaseDir(raw) {
    let s = String(raw || "").trim();
    if (!s) return "../";
    // 兼容 Windows 盘符路径（如 D:\Books\ -> file:///D:/Books/）
    if (/^[a-zA-Z]:[\\/]/.test(s)) {
      s = "file:///" + s.replace(/\\/g, "/");
    } else {
      s = s.replace(/\\/g, "/");
      if (s.indexOf("/") === -1 && s.indexOf("file:") === -1) {
        s = "../";
      }
    }
    if (!s.endsWith("/")) s += "/";
    return s;
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById("toastMsg");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.classList.remove("show");
    }, 2400);
  }

  function escapeHtml(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function debounce(fn, delay) {
    let t = null;
    return function () {
      const args = arguments;
      const ctx = this;
      if (t) clearTimeout(t);
      t = setTimeout(function () {
        fn.apply(ctx, args);
      }, delay);
    };
  }

  /* ==========================================================================
     本地 PDF 精准页码跳转（支持 ../ 相对路径与 file:///D:/Books/ 自定义目录）
     ========================================================================== */
  function resolvePdfFileByHint(hintText, fallbackFile) {
    const s = String(hintText || "");
    if (s.indexOf("谢惠民") !== -1) {
      if (s.indexOf("答案") !== -1) return PDF_FILES.xie_ans;
      if (s.indexOf("下") !== -1) return PDF_FILES.xie_vol2;
      return PDF_FILES.xie_vol1;
    }
    if (s.indexOf("程艺") !== -1) {
      if (s.indexOf("第三") !== -1 || s.indexOf("三册") !== -1) return PDF_FILES.cheng_vol3;
      if (s.indexOf("第二") !== -1 || s.indexOf("二册") !== -1) return PDF_FILES.cheng_vol2;
      return PDF_FILES.cheng_vol1;
    }
    if (s.indexOf("王萼芳") !== -1 || s.indexOf("王高代") !== -1) {
      return PDF_FILES.wang_aa;
    }
    if (s.indexOf("华师大") !== -1 || s.indexOf("华东师") !== -1) {
      return s.indexOf("下") !== -1 ? PDF_FILES.ecnu_vol2 : PDF_FILES.ecnu_vol1;
    }
    if (s.indexOf("李扬") !== -1) {
      if (s.indexOf("高等代数") !== -1) return "";
      if (s.indexOf("下") !== -1) return PDF_FILES.liyang_ma2;
      if (s.indexOf("上") !== -1) return PDF_FILES.liyang_ma1;
    }
    return fallbackFile || "";
  }

  function buildPdfHref(pdfFilename, pageNum) {
    if (!pdfFilename) return "";
    const base = normalizePdfBaseDir(state.pdfBaseDir);
    const relPath = base === "../"
      ? String(pdfFilename)
      : String(pdfFilename).split("/").pop();
    const encodedName = relPath
      .split("/")
      .map(function (seg) { return encodeURIComponent(seg); })
      .join("/");
    const pg = parseInt(pageNum, 10);
    return base + encodedName + (pg > 0 ? "#page=" + pg : "");
  }

  function makePdfAnchor(pdfFilename, pageNum, label) {
    const href = buildPdfHref(pdfFilename, pageNum);
    if (!href) return escapeHtml(label);
    const displayFile = String(pdfFilename).split("/").pop();
    return (
      '<a class="pdf-link" href="' +
      escapeHtml(href) +
      '" target="_blank" rel="noopener" title="打开本地 PDF：' +
      escapeHtml(displayFile) +
      " 第 " +
      escapeHtml(pageNum) +
      ' 页">' +
      escapeHtml(label) +
      "</a>"
    );
  }

  // 把形如 "18-28, 84-86" 的多段页码渲染成各自可点击的 PDF 链接
  function renderPdfPageRangesHtml(pdfFilename, rangesStr, prefixLabel) {
    if (!rangesStr) return "";
    const raw = String(rangesStr).trim();
    if (!pdfFilename || !/\d/.test(raw)) return escapeHtml(prefixLabel ? prefixLabel + raw : raw);

    const parts = raw.split(/([,，、;；]\s*)/);
    const out = parts
      .map(function (seg) {
        const m = seg.match(/^(\d+)(?:\s*[-–—~]\s*(\d+))?$/);
        if (m) {
          const text = "p." + seg;
          return makePdfAnchor(pdfFilename, m[1], text);
        }
        return escapeHtml(seg);
      })
      .join("");
    return (prefixLabel ? escapeHtml(prefixLabel) : "") + out;
  }

  // 将一段原书出处文本中的 "PDF p.20-25"、"答案 PDF p.7-10" 自动转换为精准超链接
  function linkifyOriginPdfPages(originText, defaultPdfFile) {
    if (!originText) return "";
    const raw = String(originText);
    const mainFile = resolvePdfFileByHint(raw, defaultPdfFile);

    // 匹配 "答案 PDF p.7-10" 或 "PDF p.20-25"（兼容多段如 PDF p.20-25, 30）
    const re = /(答案\s*)?PDF\s*p\.?\s*(\d+(?:\s*[-–—~]\s*\d+)?)/gi;
    let lastIdx = 0;
    let out = "";
    let match;

    while ((match = re.exec(raw)) !== null) {
      if (match.index > lastIdx) {
        out += escapeHtml(raw.slice(lastIdx, match.index));
      }
      const isAns = Boolean(match[1]);
      const pageRange = match[2];
      const firstPage = pageRange.match(/\d+/)[0];
      const targetFile = isAns ? PDF_FILES.xie_ans : mainFile;
      out += makePdfAnchor(targetFile, firstPage, match[0]);
      lastIdx = re.lastIndex;
    }
    if (lastIdx < raw.length) {
      out += escapeHtml(raw.slice(lastIdx));
    }
    return out;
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

  function formatTimer(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
  }


  state.progressRev = 0;
  CM.bumpProgressRev = function () {
    state.progressRev = (state.progressRev || 0) + 1;
  };

  Object.assign(CM.cfg, {
    STORAGE_KEY, THEME_KEY, SUBJECT_KEY, PDF_DIR_KEY, WALLPAPER_KEY,
    DEFAULT_WALLPAPER_URL, SAO_WALLPAPER_PRESETS, DEFAULT_WALLPAPER_CFG, DAY_MS, SRS_INTERVALS,
    THEOREM_FAMILY_TYPES, KNOWLEDGE_ONLY_TYPES, PROBLEM_ONLY_TYPES,
    IDB_NAME, IDB_STORE, IDB_PROGRESS_KEY, PDF_FILES, KATEX_MACROS,
    SUBJECT_CONFIG, APP_MODE_KEY, LAST_FLOOR_KEY, VALID_APP_MODES
  });
  CM.state = state;
  Object.assign(CM.utils, {
    playSaoSfx, showToast, escapeHtml, debounce, formatTimer
  });
  Object.assign(CM.pdf, {
    normalizePdfBaseDir, resolvePdfFileByHint, buildPdfHref,
    makePdfAnchor, renderPdfPageRangesHtml, linkifyOriginPdfPages
  });
  CM.getActiveDataset = getActiveDataset;
})();
