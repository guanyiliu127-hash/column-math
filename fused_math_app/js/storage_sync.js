/**
 * storage_sync.js — IndexedDB / localStorage / 桌面硬盘备份 / 壁纸 / 图片附件与导入导出
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;
  const IDB_WALLPAPER_KEY = "customWallpaper";
  const GLASS_BLUR_KEY = "column_math_glass_blur_v1";
  const DEFAULT_GLASS_BLUR = 12;
  const MAX_GLASS_BLUR = 18;
  let _idbPromise = null;

  function loadGlassBlurPref() {
    try {
      const raw = localStorage.getItem(GLASS_BLUR_KEY);
      if (raw !== null && raw !== "") {
        const parsed = Number(raw);
        if (!isNaN(parsed)) {
          const clamped = Math.max(0, Math.min(MAX_GLASS_BLUR, Math.round(parsed)));
          if (clamped !== parsed) {
            try {
              localStorage.setItem(GLASS_BLUR_KEY, String(clamped));
            } catch (_e2) {}
          }
          return clamped;
        }
      }
    } catch (_e) {}
    return DEFAULT_GLASS_BLUR;
  }

  function applyGlassBlur(val, persist) {
    const num = Number(val);
    const v = isNaN(num) ? DEFAULT_GLASS_BLUR : Math.max(0, Math.min(MAX_GLASS_BLUR, Math.round(num)));
    const sat = v === 0 ? "100%" : Math.round(115 + (v / MAX_GLASS_BLUR) * 30) + "%";
    const root = document.documentElement;
    root.style.setProperty("--glass-blur", v + "px");
    root.style.setProperty("--glass-sat", sat);
    root.classList.toggle("glass-off", v === 0);

    const rangeEl = document.getElementById("wpGlassBlurRange");
    const valEl = document.getElementById("wpGlassBlurVal");
    if (rangeEl) rangeEl.value = String(v);
    if (valEl) valEl.textContent = v === 0 ? "0px（关闭）" : v + "px";

    if (persist) {
      try {
        localStorage.setItem(GLASS_BLUR_KEY, String(v));
      } catch (_e) {}
    }
    return v;
  }

  function fallbackXpProfileShape(rawProfile) {
    const src = rawProfile && typeof rawProfile === "object" ? rawProfile : {};
    const bonusSrc = src.bonusExp && typeof src.bonusExp === "object" ? src.bonusExp : {};
    return {
      bonusExp: {
        checkIn: Math.max(0, Math.round(Number(bonusSrc.checkIn) || 0)),
        timelyReview: Math.max(0, Math.round(Number(bonusSrc.timelyReview) || 0))
      },
      streakDays: Math.max(0, Math.round(Number(src.streakDays) || 0)),
      lastCheckInDate: typeof src.lastCheckInDate === "string" ? src.lastCheckInDate : "",
      selectedTitleId: typeof src.selectedTitleId === "string" && src.selectedTitleId ? src.selectedTitleId : "auto",
      lastKnownLevel: Math.max(0, Math.round(Number(src.lastKnownLevel) || 0)),
      growthLog: Array.isArray(src.growthLog) ? src.growthLog.slice(0, 40) : []
    };
  }

  function ensureProgressShape(rawObj) {
    const src = rawObj && typeof rawObj === "object" ? rawObj : {};
    const metaSrc = src.meta && typeof src.meta === "object" ? src.meta : {};
    const shapeXp = CM.progression && typeof CM.progression.ensureXpProfileShape === "function"
      ? CM.progression.ensureXpProfileShape
      : fallbackXpProfileShape;
    return {
      starred: src.starred && typeof src.starred === "object" ? src.starred : {},
      status: src.status && typeof src.status === "object" ? src.status : {},
      notes: src.notes && typeof src.notes === "object" ? src.notes : {},
      noteImages: src.noteImages && typeof src.noteImages === "object" ? src.noteImages : {},
      reviewMeta: src.reviewMeta && typeof src.reviewMeta === "object" ? src.reviewMeta : {},
      xpProfile: shapeXp(src.xpProfile),
      meta: {
        updatedAt: Number(metaSrc.updatedAt) || 0,
        lastExportAt: Number(metaSrc.lastExportAt) || 0,
        changesSinceExport: Number(metaSrc.changesSinceExport) || 0
      }
    };
  }

  function hasEntryNote(id) {
    const txt = CM.state.userProgress.notes && CM.state.userProgress.notes[id];
    const imgs = CM.state.userProgress.noteImages && CM.state.userProgress.noteImages[id];
    return Boolean((txt && String(txt).trim()) || (Array.isArray(imgs) && imgs.length > 0));
  }

  function countProgressItems(prog) {
    if (!prog || typeof prog !== "object") return 0;
    return (
      Object.keys(prog.starred || {}).length +
      Object.keys(prog.status || {}).length +
      Object.keys(prog.notes || {}).length +
      Object.keys(prog.noteImages || {}).length
    );
  }

  function openProgressIDB() {
    if (_idbPromise) return _idbPromise;
    _idbPromise = new Promise(function (resolve, reject) {
      if (typeof indexedDB === "undefined") {
        _idbPromise = null;
        reject(new Error("IndexedDB unavailable"));
        return;
      }
      const req = indexedDB.open(CM.cfg.IDB_NAME, 1);
      req.onupgradeneeded = function () {
        const db = req.result;
        if (!db.objectStoreNames.contains(CM.cfg.IDB_STORE)) {
          db.createObjectStore(CM.cfg.IDB_STORE);
        }
      };
      req.onsuccess = function () {
        const db = req.result;
        db.onversionchange = function () {
          try { db.close(); } catch (e) {}
          _idbPromise = null;
        };
        db.onclose = function () {
          _idbPromise = null;
        };
        resolve(db);
      };
      req.onerror = function () {
        _idbPromise = null;
        reject(req.error || new Error("IndexedDB open failed"));
      };
    });
    return _idbPromise;
  }

  async function idbGetKV(key) {
    try {
      const db = await openProgressIDB();
      return await new Promise(function (resolve) {
        const tx = db.transaction(CM.cfg.IDB_STORE, "readonly");
        const req = tx.objectStore(CM.cfg.IDB_STORE).get(key);
        req.onsuccess = function () {
          resolve(req.result !== undefined ? req.result : null);
        };
        req.onerror = function () {
          resolve(null);
        };
      });
    } catch (e) {
      return null;
    }
  }

  async function idbSetKV(key, value) {
    try {
      const db = await openProgressIDB();
      return await new Promise(function (resolve) {
        const tx = db.transaction(CM.cfg.IDB_STORE, "readwrite");
        tx.objectStore(CM.cfg.IDB_STORE).put(value, key);
        tx.oncomplete = function () {
          resolve(true);
        };
        tx.onerror = function () {
          resolve(false);
        };
      });
    } catch (e) {
      return false;
    }
  }

  async function idbDeleteKV(key) {
    try {
      const db = await openProgressIDB();
      return await new Promise(function (resolve) {
        const tx = db.transaction(CM.cfg.IDB_STORE, "readwrite");
        tx.objectStore(CM.cfg.IDB_STORE).delete(key);
        tx.oncomplete = function () {
          resolve(true);
        };
        tx.onerror = function () {
          resolve(false);
        };
      });
    } catch (e) {
      return false;
    }
  }

  function idbGetProgress() {
    return idbGetKV(CM.cfg.IDB_PROGRESS_KEY);
  }

  function idbSetProgress(progressObj) {
    return idbSetKV(CM.cfg.IDB_PROGRESS_KEY, progressObj);
  }

  function writeSlimProgressToLocalStorage(prog) {
    try {
      const slim = {
        starred: prog.starred,
        status: prog.status,
        notes: prog.notes,
        reviewMeta: prog.reviewMeta,
        xpProfile: prog.xpProfile,
        meta: prog.meta
      };
      localStorage.setItem(CM.cfg.STORAGE_KEY, JSON.stringify(slim));
    } catch (e) {}
  }

  function syncBackupReminderUI() {
    const dot = document.getElementById("backupReminderDot");
    const desktopStatus = document.getElementById("desktopBackupStatus");
    const changes = (CM.state.userProgress.meta && CM.state.userProgress.meta.changesSinceExport) || 0;
    if (dot) {
      dot.style.display = !CM.state.desktopServerMode && changes >= 8 ? "" : "none";
    }
    if (desktopStatus) {
      desktopStatus.style.display = CM.state.desktopServerMode ? "" : "none";
      if (CM.state.desktopServerMode) {
        desktopStatus.textContent = "本地硬盘自动同步 · 累计改动 " + changes + " 项";
      }
    }
  }

  let desktopBackupTimer = null;
  let desktopBackupDirty = false;
  function buildBackupPayloadString() {
    return JSON.stringify({
      updatedAt: (CM.state.userProgress.meta && CM.state.userProgress.meta.updatedAt) || Date.now(),
      userProgress: CM.state.userProgress
    });
  }

  function flushDesktopBackupBeacon() {
    if (!CM.state.desktopServerMode || !desktopBackupDirty) return;
    desktopBackupDirty = false;
    if (desktopBackupTimer) {
      clearTimeout(desktopBackupTimer);
      desktopBackupTimer = null;
    }
    try {
      if (navigator.sendBeacon) {
        const blob = new Blob([buildBackupPayloadString()], { type: "application/json" });
        navigator.sendBeacon("/api/backup", blob);
      }
    } catch (e) {}
  }

  function scheduleDesktopBackupPush() {
    if (!CM.state.desktopServerMode) return;
    desktopBackupDirty = true;
    if (desktopBackupTimer) clearTimeout(desktopBackupTimer);
    desktopBackupTimer = setTimeout(function () {
      desktopBackupTimer = null;
      desktopBackupDirty = false;
      fetch("/api/backup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: buildBackupPayloadString()
      }).catch(function () {});
    }, 1000);
  }

  window.addEventListener("pagehide", flushDesktopBackupBeacon);

  function isSafeImageDataUrl(s) {
    return typeof s === "string" && /^data:image\/(?:png|jpe?g|webp|gif);base64,/i.test(s);
  }

  function resolveRedirectTarget(redirectsMap, id) {
    let cur = id;
    const seen = new Set();
    while (cur && redirectsMap[cur] && redirectsMap[cur] !== cur && !seen.has(cur)) {
      seen.add(cur);
      cur = redirectsMap[cur];
    }
    return cur;
  }

  function applyIdRedirects(redirectsMap) {
    if (!redirectsMap || typeof redirectsMap !== "object") return false;
    let changed = false;
    ["starred", "status", "notes", "noteImages", "reviewMeta"].forEach(function (bucket) {
      const mapObj = CM.state.userProgress[bucket];
      if (!mapObj || typeof mapObj !== "object") return;
      const keys = Object.keys(mapObj);
      for (let i = 0; i < keys.length; i++) {
        const oldId = keys[i];
        const newId = resolveRedirectTarget(redirectsMap, oldId);
        if (!newId || newId === oldId) continue;
        if (mapObj[newId] === undefined) {
          mapObj[newId] = mapObj[oldId];
        } else if (bucket === "notes" && typeof mapObj[oldId] === "string" && mapObj[oldId].trim()) {
          const curNote = String(mapObj[newId] || "").trim();
          if (!curNote) {
            mapObj[newId] = mapObj[oldId];
          } else if (curNote.indexOf(mapObj[oldId].trim()) === -1) {
            mapObj[newId] = curNote + "\n\n---\n" + mapObj[oldId].trim();
          }
        } else if (bucket === "noteImages" && Array.isArray(mapObj[oldId])) {
          const curImgs = Array.isArray(mapObj[newId]) ? mapObj[newId] : [];
          const seenIds = new Set(curImgs.map(function (x) { return x && x.id; }));
          mapObj[oldId].forEach(function (im) {
            if (im && im.id && !seenIds.has(im.id)) {
              curImgs.push(im);
              seenIds.add(im.id);
            }
          });
          mapObj[newId] = curImgs;
        }
        delete mapObj[oldId];
        changed = true;
      }
    });

    if (changed) {
      saveUserProgress(true);
    }
    return changed;
  }

  function syncWindowThemeColor(themeVal) {
    const t = themeVal === "dark" ? "dark" : "light";
    const meta = document.getElementById("themeColorMeta");
    if (meta) {
      meta.setAttribute("content", t === "dark" ? "#141413" : "#faf9f6");
    }
    if (CM.state.desktopServerMode) {
      fetch("/api/theme", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ theme: t })
      }).catch(function () {});
    }
  }

  function loadUserProgress() {
    try {
      const raw = localStorage.getItem(CM.cfg.STORAGE_KEY);
      if (raw) {
        CM.state.userProgress = ensureProgressShape(JSON.parse(raw));
      }
    } catch (_e) {}
    try {
      const savedTheme = localStorage.getItem(CM.cfg.THEME_KEY);
      if (savedTheme === "dark" || savedTheme === "light") {
        document.documentElement.setAttribute("data-theme", savedTheme);
      }
      syncWindowThemeColor(document.documentElement.getAttribute("data-theme"));
      const savedSubj = localStorage.getItem(CM.cfg.SUBJECT_KEY);
      if (savedSubj === "math_analysis" || savedSubj === "advanced_algebra") {
        CM.state.activeSubject = savedSubj;
      }
      const savedMode = localStorage.getItem(CM.cfg.APP_MODE_KEY);
      if (savedMode && CM.cfg.VALID_APP_MODES.has(savedMode)) {
        CM.state.appMode = savedMode;
      } else {
        CM.state.appMode = "framework";
      }
      const savedPdfDir = localStorage.getItem(CM.cfg.PDF_DIR_KEY);
      if (savedPdfDir !== null) {
        CM.state.pdfBaseDir = CM.pdf.normalizePdfBaseDir(savedPdfDir);
      }
    } catch (_e) {}
    try {
      const savedWp = localStorage.getItem(CM.cfg.WALLPAPER_KEY);
      if (savedWp) {
        const wpObj = JSON.parse(savedWp);
        if (wpObj && typeof wpObj === "object") {
          CM.state.wallpaper = Object.assign({}, CM.cfg.DEFAULT_WALLPAPER_CFG, wpObj);
        }
      }
    } catch (_e) {}
    applyWallpaperUI({ skipPresets: true });
    syncBackupReminderUI();
  }

  async function hydrateAsyncStorageAndDesktopSync() {
    // 0. 若自定义壁纸存于 IndexedDB，异步恢复
    if (CM.state.wallpaper && CM.state.wallpaper.customDataUrl === "__IDB__") {
      const wpDataUrl = await idbGetKV(IDB_WALLPAPER_KEY);
      if (typeof wpDataUrl === "string" && wpDataUrl) {
        CM.state.wallpaper.customDataUrl = wpDataUrl;
        applyWallpaperUI({ skipPresets: true });
      } else {
        CM.state.wallpaper.customDataUrl = "";
        applyWallpaperUI({ skipPresets: true });
      }
    }

    // 1. 从 IndexedDB 恢复（完整含大图附图与草稿图）
    const idbData = await idbGetProgress();
    if (idbData && typeof idbData === "object") {
      const shaped = ensureProgressShape(idbData);
      const idbUpdated = shaped.meta.updatedAt || 0;
      const lsUpdated = (CM.state.userProgress.meta && CM.state.userProgress.meta.updatedAt) || 0;
      if (idbUpdated >= lsUpdated || countProgressItems(shaped) > countProgressItems(CM.state.userProgress)) {
        CM.state.userProgress = shaped;
      }
    }

    // 2. 探测本地桌面端启动器（http://127.0.0.1:...），启用静默硬盘自动备份与空库自愈
    if (location.protocol === "http:" || location.protocol === "https:") {
      try {
        const pingRes = await fetch("/api/ping", { cache: "no-store" });
        if (pingRes.ok) {
          const pingInfo = await pingRes.json();
          if (pingInfo && pingInfo.ok && pingInfo.mode === "desktop") {
            CM.state.desktopServerMode = true;
            syncWindowThemeColor(document.documentElement.getAttribute("data-theme"));
            const bkRes = await fetch("/api/backup", { cache: "no-store" });
            if (bkRes.ok) {
              const bkJson = await bkRes.json();
              const diskProg = bkJson && bkJson.userProgress ? ensureProgressShape(bkJson.userProgress) : null;
              if (diskProg && countProgressItems(diskProg) > 0) {
                const diskTs = diskProg.meta.updatedAt || bkJson.updatedAt || 0;
                const localTs = (CM.state.userProgress.meta && CM.state.userProgress.meta.updatedAt) || 0;
                const localEmpty = countProgressItems(CM.state.userProgress) === 0;
                if (localEmpty || diskTs > localTs) {
                  CM.state.userProgress = diskProg;
                  await idbSetProgress(CM.state.userProgress);
                  writeSlimProgressToLocalStorage(CM.state.userProgress);
                  CM.utils.showToast("已从本地硬盘自动同步最新进度与笔记");
                }
              } else if (countProgressItems(CM.state.userProgress) > 0) {
                scheduleDesktopBackupPush();
              }
            }
          }
        }
      } catch (e) {}
    }

    syncBackupReminderUI();
  }

  function saveWallpaperConfig() {
    const wp = CM.state.wallpaper || CM.cfg.DEFAULT_WALLPAPER_CFG;
    const rawCustom = wp.customDataUrl || "";
    const useIdb = rawCustom && rawCustom !== "__IDB__" && rawCustom.length > 200000;

    if (useIdb) {
      idbSetKV(IDB_WALLPAPER_KEY, rawCustom);
    } else if (!rawCustom) {
      idbDeleteKV(IDB_WALLPAPER_KEY);
    }

    try {
      const toStore = useIdb ? Object.assign({}, wp, { customDataUrl: "__IDB__" }) : wp;
      localStorage.setItem(CM.cfg.WALLPAPER_KEY, JSON.stringify(toStore));
    } catch (e) {
      if (rawCustom && rawCustom !== "__IDB__") {
        idbSetKV(IDB_WALLPAPER_KEY, rawCustom).then(function (ok) {
          if (ok) {
            try {
              localStorage.setItem(CM.cfg.WALLPAPER_KEY, JSON.stringify(Object.assign({}, wp, { customDataUrl: "__IDB__" })));
              return;
            } catch (e2) {}
          }
          CM.utils.showToast("自定义图片体积过大，本次仅临时生效");
        });
      }
    }
  }

  function getWallpaperPreset(presetId) {
    const presets = CM.cfg.SAO_WALLPAPER_PRESETS || [];
    for (let i = 0; i < presets.length; i++) {
      if (presets[i].id === presetId) return presets[i];
    }
    return presets[0] || null;
  }

  function resolveWallpaperUrl(wp) {
    if (wp && wp.customDataUrl) return wp.customDataUrl;
    const preset = wp && wp.presetId ? getWallpaperPreset(wp.presetId) : null;
    return (preset && preset.url) || CM.cfg.DEFAULT_WALLPAPER_URL;
  }

  function renderWallpaperPresets() {
    const host = document.getElementById("wpPresetGallery");
    if (!host) return;
    const presets = CM.cfg.SAO_WALLPAPER_PRESETS || [];
    const wp = CM.state.wallpaper || CM.cfg.DEFAULT_WALLPAPER_CFG;
    const activeId = wp.customDataUrl ? "" : wp.presetId || "asuna_kob";

    host.innerHTML = presets
      .map(function (p) {
        const isAct = p.id === activeId;
        return (
          '<button type="button" class="wp-preset-card' +
          (isAct ? " is-active" : "") +
          '" data-wp-preset="' +
          CM.utils.escapeHtml(p.id) +
          '" role="option" aria-selected="' +
          (isAct ? "true" : "false") +
          '" title="' +
          CM.utils.escapeHtml(p.title + " (" + p.sector + ")") +
          '">' +
          '<div class="wp-preset-thumb-wrap">' +
          '<img class="wp-preset-thumb" src="' +
          CM.utils.escapeHtml(p.url) +
          '" alt="' +
          CM.utils.escapeHtml(p.title) +
          '" loading="lazy" decoding="async">' +
          '<span class="wp-preset-tone is-' +
          CM.utils.escapeHtml(p.tone) +
          '">' +
          CM.utils.escapeHtml(p.toneLabel) +
          "</span>" +
          (isAct ? '<span class="wp-preset-active-badge">ACTIVE</span>' : "") +
          "</div>" +
          '<div class="wp-preset-meta">' +
          '<div class="wp-preset-sector">' +
          CM.utils.escapeHtml(p.sector) +
          "</div>" +
          '<div class="wp-preset-title">' +
          CM.utils.escapeHtml(p.title) +
          "</div>" +
          "</div>" +
          "</button>"
        );
      })
      .join("");
  }

  function selectWallpaperPreset(presetId) {
    const preset = getWallpaperPreset(presetId);
    if (!preset) return;
    CM.state.wallpaper.enabled = true;
    CM.state.wallpaper.presetId = preset.id;
    CM.state.wallpaper.customDataUrl = "";
    CM.state.wallpaper.paper = preset.paper;
    CM.state.wallpaper.vivid = preset.vivid;
    CM.state.wallpaper.posY = preset.posY;
    applyWallpaperUI();
    saveWallpaperConfig();
    CM.utils.playSaoSfx("select");
    CM.utils.showToast("已切换壁纸：" + preset.title);
  }

  function applyWallpaperUI(opts) {
    const wp = CM.state.wallpaper || CM.cfg.DEFAULT_WALLPAPER_CFG;
    wp.enabled = true;
    const root = document.documentElement;
    document.body.classList.add("has-wallpaper");

    const imgUrl = wp.customDataUrl === "__IDB__" ? resolveWallpaperUrl({ presetId: wp.presetId }) : resolveWallpaperUrl(wp);
    const cssUrl = imgUrl.indexOf("data:") === 0 || imgUrl.indexOf("http") === 0 || imgUrl.indexOf("/") === 0 ? imgUrl : "../" + imgUrl;
    root.style.setProperty("--wp-image", 'url("' + cssUrl.replace(/"/g, '\\"') + '")');
    const previewBox = document.getElementById("wpPreviewBox");
    if (previewBox) {
      previewBox.style.backgroundImage = 'url("' + imgUrl.replace(/"/g, '\\"') + '")';
    }

    const fitMode = wp.fit === "contain" ? "contain" : "cover";
    const zoomPct = Math.max(60, Math.min(130, Number(wp.zoom) || 100));
    const posY = Math.max(0, Math.min(100, wp.posY === undefined ? 50 : Number(wp.posY)));
    const vivid = Math.max(15, Math.min(100, Number(wp.vivid) || 92));
    const scrimLight = (1 - vivid / 100).toFixed(2);
    const scrimDark = Math.min(0.86, 1 - (vivid / 100) * 0.78).toFixed(2);
    const paperRaw = wp.paper === undefined ? 26 : Number(wp.paper);
    const paperAlpha = (Math.max(0, Math.min(95, isNaN(paperRaw) ? 26 : paperRaw)) / 100).toFixed(2);
    const blurPx = Math.max(0, Math.min(14, Number(wp.blur) || 0));

    root.style.setProperty("--wp-size", fitMode);
    root.style.setProperty("--wp-pos-y", posY + "%");
    root.style.setProperty("--wp-scrim-light", scrimLight);
    root.style.setProperty("--wp-scrim-dark", scrimDark);
    root.style.setProperty("--wp-paper-alpha", paperAlpha);

    // 原生 <img> HiDPI 渲染：blur=0 与 zoom=100 时彻底禁用 filter/transform，避免浏览器降采样变糊
    const wpImg = document.getElementById("wallpaperImg");
    if (wpImg) {
      if (document.documentElement.classList.contains("boot-playing")) {
        wpImg.dataset.src = imgUrl;
      } else if (wpImg.getAttribute("src") !== imgUrl) {
        wpImg.setAttribute("src", imgUrl);
      }
      wpImg.style.objectFit = fitMode;
      wpImg.style.objectPosition = "center " + posY + "%";
      wpImg.style.filter = blurPx > 0 ? "blur(" + blurPx + "px)" : "none";
      if (zoomPct === 100 && blurPx === 0) {
        wpImg.style.transform = "none";
      } else {
        const baseScale = zoomPct / 100;
        const finalScale = blurPx > 0 ? baseScale * (1 + blurPx * 0.004) : baseScale;
        wpImg.style.transform = "scale(" + finalScale.toFixed(3) + ")";
      }
    }

    const zoomEl = document.getElementById("wpZoomRange");
    const posYEl = document.getElementById("wpPosYRange");
    const vividEl = document.getElementById("wpVividRange");
    const paperEl = document.getElementById("wpPaperRange");
    const blurEl = document.getElementById("wpBlurRange");
    const zoomVal = document.getElementById("wpZoomVal");
    const posYVal = document.getElementById("wpPosYVal");
    const vividVal = document.getElementById("wpVividVal");
    const paperVal = document.getElementById("wpPaperVal");
    const blurVal = document.getElementById("wpBlurVal");

    document.querySelectorAll("[data-wp-fit]").forEach(function (btn) {
      btn.classList.toggle("active", btn.getAttribute("data-wp-fit") === fitMode);
    });
    if (zoomEl) zoomEl.value = String(zoomPct);
    if (posYEl) posYEl.value = String(posY);
    if (vividEl) vividEl.value = String(vivid);
    if (paperEl) paperEl.value = String(Math.round(Number(paperAlpha) * 100));
    if (blurEl) blurEl.value = String(blurPx);
    if (zoomVal) zoomVal.textContent = zoomPct + "%";
    if (posYVal) posYVal.textContent = posY + "%";
    if (vividVal) vividVal.textContent = vivid + "%";
    if (paperVal) paperVal.textContent = Math.round(Number(paperAlpha) * 100) + "%";
    if (blurVal) blurVal.textContent = blurPx + "px";
    applyGlassBlur(loadGlassBlurPref(), false);
    if (!(opts && opts.skipPresets)) {
      renderWallpaperPresets();
    }
  }

  function saveUserProgress(skipChangeBump) {
    CM.bumpProgressRev();
    if (!CM.state.userProgress.meta) {
      CM.state.userProgress.meta = { updatedAt: 0, lastExportAt: 0, changesSinceExport: 0 };
    }
    CM.state.userProgress.meta.updatedAt = Date.now();
    if (!skipChangeBump) {
      CM.state.userProgress.meta.changesSinceExport = (CM.state.userProgress.meta.changesSinceExport || 0) + 1;
    }

    // 1. 主存储：IndexedDB（支持大容量笔记附图与手写演草图）
    idbSetProgress(CM.state.userProgress);

    // 2. 兼容镜像：localStorage（存在附图时跳过重型 base64 序列化，避免主线程卡顿与配额异常）
    const imgBuckets = CM.state.userProgress.noteImages;
    const hasImages = Boolean(imgBuckets && Object.keys(imgBuckets).length > 0);
    if (hasImages && typeof indexedDB !== "undefined") {
      writeSlimProgressToLocalStorage(CM.state.userProgress);
    } else {
      try {
        localStorage.setItem(CM.cfg.STORAGE_KEY, JSON.stringify(CM.state.userProgress));
      } catch (e) {
        writeSlimProgressToLocalStorage(CM.state.userProgress);
      }
    }

    // 3. 桌面端静默自动硬盘备份
    scheduleDesktopBackupPush();
    syncBackupReminderUI();
    CM.ui.updateProgressUI();
  }

  function compressImageBlobToDataUrl(blob, maxDim, quality) {
    const limit = maxDim || 1400;
    const q = quality || 0.84;
    return new Promise(function (resolve, reject) {
      const reader = new FileReader();
      reader.onerror = function () {
        reject(new Error("读取图片失败"));
      };
      reader.onload = function () {
        const img = new Image();
        img.onerror = function () {
          reject(new Error("解码图片失败"));
        };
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
          let outUrl = "";
          try {
            outUrl = canvas.toDataURL("image/webp", q);
          } catch (e) {}
          if (!outUrl || outUrl.indexOf("data:image/webp") !== 0) {
            outUrl = canvas.toDataURL("image/jpeg", q);
          }
          resolve(outUrl);
        };
        img.src = String(reader.result || "");
      };
      reader.readAsDataURL(blob);
    });
  }

  function attachImageToNote(entryId, dataUrl, cardEl) {
    if (!entryId || !dataUrl) return;
    const hadBefore = hasEntryNote(entryId);
    const beforeSnap = !hadBefore && CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
      ? CM.progression.computeProgressionSnapshot(true)
      : null;
    if (!Array.isArray(CM.state.userProgress.noteImages[entryId])) {
      CM.state.userProgress.noteImages[entryId] = [];
    }
    CM.state.userProgress.noteImages[entryId].push({
      id: "img_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6),
      dataUrl: dataUrl,
      createdAt: Date.now()
    });
    CM.state.openNoteIds.add(entryId);
    const item = CM.state.entryIndex.get(entryId);
    if (!hadBefore && CM.progression && typeof CM.progression.recordStudyEvent === "function") {
      CM.progression.recordStudyEvent({ beforeSnap: beforeSnap, triggerCheckIn: true, noteItem: item || { id: entryId } });
    }
    saveUserProgress();
    const targetCards = cardEl
      ? [cardEl]
      : Array.from(document.querySelectorAll('.entry-item[data-entry-id="' + CSS.escape(entryId) + '"]'));
    targetCards.forEach(function (c) {
      if (item) CM.ui.syncCardNoteUI(c, item);
    });
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === entryId) {
      CM.ui.renderLayer4Content();
    }
  }

  function triggerPrint(isModal) {
    if (isModal) document.body.classList.add("printing-modal");
    else document.body.classList.remove("printing-modal");
    const cleanup = function () {
      document.body.classList.remove("printing-modal");
      window.removeEventListener("afterprint", cleanup);
    };
    window.addEventListener("afterprint", cleanup);
    window.print();
    setTimeout(cleanup, 1500);
  }

  function buildExportPayload() {
    const payload = {
      schema: "fused_math_workbench_v4",
      exportedAt: new Date().toISOString(),
      userProgress: CM.state.userProgress
    };
    if (CM.tutor && typeof CM.tutor.getExportMemory === "function") {
      const mem = CM.tutor.getExportMemory();
      if (mem && typeof mem === "object") {
        payload.tutorMemory = mem;
      }
    }
    return payload;
  }

  function openImportModeModal(incomingData, fileName, incomingTutorMemory) {
    CM.state.pendingImportData = incomingData;
    CM.state.pendingImportTutorMemory = incomingTutorMemory && typeof incomingTutorMemory === "object" ? incomingTutorMemory : null;
    const starCnt = Object.keys(incomingData.starred || {}).filter(function (k) {
      return incomingData.starred[k];
    }).length;
    const statusObj = incomingData.status || {};
    const masteredCnt = Object.keys(statusObj).filter(function (k) {
      return statusObj[k] === "mastered";
    }).length;
    const reviewCnt = Object.keys(statusObj).filter(function (k) {
      return statusObj[k] === "review";
    }).length;
    const notesObj = incomingData.notes || {};
    const notesCnt = Object.keys(notesObj).filter(function (k) {
      return notesObj[k] && String(notesObj[k]).trim();
    }).length;
    const imgsObj = incomingData.noteImages || {};
    const imgCnt = Object.keys(imgsObj).reduce(function (acc, k) {
      return acc + (Array.isArray(imgsObj[k]) ? imgsObj[k].length : 0);
    }, 0);
    const srsCnt = Object.keys(incomingData.reviewMeta || {}).length;
    const mem = CM.state.pendingImportTutorMemory;
    const memDwCnt = mem && mem.profile && Array.isArray(mem.profile.weaknesses) ? mem.profile.weaknesses.length : 0;
    const memTrCnt = mem && Array.isArray(mem.traces) ? mem.traces.length : 0;

    document.getElementById("importSummaryBox").innerHTML =
      "备份文件：<strong>" +
      CM.utils.escapeHtml(fileName || "progress.json") +
      "</strong><br>收藏 " +
      starCnt +
      " · 已掌握 " +
      masteredCnt +
      " · 待复盘 " +
      reviewCnt +
      " · 笔记 " +
      notesCnt +
      (imgCnt > 0 ? " · 附图 " + imgCnt : "") +
      " · SRS " +
      srsCnt +
      (memDwCnt > 0 || memTrCnt > 0 ? " · 错因 " + memDwCnt + " / 轨迹 " + memTrCnt : "");
    document.getElementById("importModeModal").classList.add("open");
  }

  function executeImport(mode) {
    const incoming = CM.state.pendingImportData;
    const incomingTutorMem = CM.state.pendingImportTutorMemory;
    if (!incoming) return;

    if (mode === "replace") {
      CM.state.userProgress = ensureProgressShape({
        starred: Object.assign({}, incoming.starred || {}),
        status: Object.assign({}, incoming.status || {}),
        notes: Object.assign({}, incoming.notes || {}),
        noteImages: Object.assign({}, incoming.noteImages || {}),
        reviewMeta: Object.assign({}, incoming.reviewMeta || {}),
        xpProfile: incoming.xpProfile || {},
        meta: { updatedAt: Date.now(), lastExportAt: Date.now(), changesSinceExport: 0 }
      });
      CM.state.userProgress.xpProfile.lastKnownLevel = 0;
      CM.utils.showToast("已完全覆盖进度、笔记与附图");
    } else {
      Object.assign(CM.state.userProgress.starred, incoming.starred || {});
      Object.assign(CM.state.userProgress.status, incoming.status || {});
      Object.assign(CM.state.userProgress.notes, incoming.notes || {});
      Object.assign(CM.state.userProgress.reviewMeta, incoming.reviewMeta || {});
      const curXp = fallbackXpProfileShape(CM.state.userProgress.xpProfile);
      const inXp = fallbackXpProfileShape(incoming.xpProfile);
      const mergedLogMap = new Map();
      curXp.growthLog.concat(inXp.growthLog).forEach(function (ev) {
        if (!ev) return;
        const k = (ev.ts || 0) + "|" + (ev.title || "");
        if (!mergedLogMap.has(k)) mergedLogMap.set(k, ev);
      });
      const mergedLogs = Array.from(mergedLogMap.values())
        .sort(function (a, b) { return (b.ts || 0) - (a.ts || 0); })
        .slice(0, 40);
      CM.state.userProgress.xpProfile = ensureProgressShape({
        xpProfile: {
          bonusExp: {
            checkIn: Math.max(curXp.bonusExp.checkIn, inXp.bonusExp.checkIn),
            timelyReview: Math.max(curXp.bonusExp.timelyReview, inXp.bonusExp.timelyReview)
          },
          streakDays: Math.max(curXp.streakDays, inXp.streakDays),
          lastCheckInDate: curXp.lastCheckInDate >= inXp.lastCheckInDate ? curXp.lastCheckInDate : inXp.lastCheckInDate,
          selectedTitleId: curXp.selectedTitleId !== "auto" ? curXp.selectedTitleId : inXp.selectedTitleId,
          lastKnownLevel: 0,
          growthLog: mergedLogs
        }
      }).xpProfile;
      const inImgs = incoming.noteImages || {};
      Object.keys(inImgs).forEach(function (k) {
        if (!Array.isArray(inImgs[k])) return;
        const cur = Array.isArray(CM.state.userProgress.noteImages[k]) ? CM.state.userProgress.noteImages[k] : [];
        const seen = new Set(cur.map(function (x) { return x.id; }));
        inImgs[k].forEach(function (im) {
          if (im && isSafeImageDataUrl(im.dataUrl) && !seen.has(im.id)) {
            cur.push(im);
            seen.add(im.id);
          }
        });
        if (cur.length > 0) CM.state.userProgress.noteImages[k] = cur;
      });
      CM.utils.showToast("已合并导入进度、笔记与附图");
    }

    // 导入旧版备份时也自动执行 ID 重定向迁移
    Object.keys(CM.state.datasets).forEach(function (k) {
      if (CM.state.datasets[k] && CM.state.datasets[k].idRedirects) {
        applyIdRedirects(CM.state.datasets[k].idRedirects);
      }
    });

    CM.state.pendingImportData = null;
    CM.state.pendingImportTutorMemory = null;
    document.getElementById("importModeModal").classList.remove("open");
    if (incomingTutorMem && CM.tutor && typeof CM.tutor.applyImportedMemory === "function") {
      CM.tutor.applyImportedMemory(incomingTutorMem, mode);
    }
    if (CM.progression && typeof CM.progression.syncLevelBaselineSilently === "function") {
      CM.progression.syncLevelBaselineSilently();
    }
    saveUserProgress(true);
    CM.ui.renderSidebarFilters();
    CM.ui.renderMainContent();
  }

  function deleteNoteImage(entryId, imgId, cardEl) {
    const list = CM.state.userProgress.noteImages && CM.state.userProgress.noteImages[entryId];
    if (!Array.isArray(list) || !imgId) return;
    const nextList = list.filter(function (img) {
      return img.id !== imgId;
    });
    if (nextList.length > 0) CM.state.userProgress.noteImages[entryId] = nextList;
    else delete CM.state.userProgress.noteImages[entryId];
    saveUserProgress();
    const item = CM.state.entryIndex.get(entryId);
    const targets = cardEl
      ? [cardEl]
      : Array.from(document.querySelectorAll('.entry-item[data-entry-id="' + CSS.escape(entryId) + '"]'));
    targets.forEach(function (c) {
      if (item) CM.ui.syncCardNoteUI(c, item);
    });
    if (CM.state.layer4Open && CM.state.layer4Tab === "inspector" && CM.state.layer4EntryId === entryId) {
      CM.ui.renderLayer4Content();
    }
    CM.utils.showToast("已删除该笔记附图");
  }

  function handleNoteImagePaste(e, entryId, cardEl, toastMsg) {
    if (!e.clipboardData || !e.clipboardData.items || !entryId) return false;
    const items = e.clipboardData.items;
    for (let i = 0; i < items.length; i++) {
      if (items[i].type && items[i].type.indexOf("image/") === 0) {
        e.preventDefault();
        const blob = items[i].getAsFile();
        if (!blob) return true;
        compressImageBlobToDataUrl(blob, 1400, 0.84)
          .then(function (dataUrl) {
            attachImageToNote(entryId, dataUrl, cardEl || null);
            CM.utils.showToast(toastMsg || "已粘贴笔记附图（点击可放大）");
          })
          .catch(function () {
            CM.utils.showToast("图片粘贴失败");
          });
        return true;
      }
    }
    return false;
  }

  function bindWallpaperControls() {
    const openWpBtn = document.getElementById("openWallpaperSettingBtn");
    if (openWpBtn) {
      openWpBtn.addEventListener("click", function () {
        CM.actions.closeAllPopovers();
        applyWallpaperUI();
        const modal = document.getElementById("wallpaperSettingModal");
        if (modal) modal.classList.add("open");
      });
    }

    const wpGallery = document.getElementById("wpPresetGallery");
    if (wpGallery) {
      wpGallery.addEventListener("click", function (e) {
        const card = e.target.closest("[data-wp-preset]");
        if (!card) return;
        selectWallpaperPreset(card.getAttribute("data-wp-preset"));
      });
    }

    const wpMatchThemeBtn = document.getElementById("wpMatchThemeBtn");
    if (wpMatchThemeBtn) {
      wpMatchThemeBtn.addEventListener("click", function () {
        const isDark = document.documentElement.getAttribute("data-theme") === "dark";
        const targetId = isDark ? "crossed_swords" : "alice_golden";
        selectWallpaperPreset(targetId);
      });
    }

    const saveWallpaperDebounced = CM.utils.debounce(saveWallpaperConfig, 200);
    const rangeSpecs = [
      { id: "wpZoomRange", prop: "zoom", fallback: 100 },
      { id: "wpPosYRange", prop: "posY", fallback: 50, allowZero: true },
      { id: "wpVividRange", prop: "vivid", fallback: 92 },
      { id: "wpPaperRange", prop: "paper", fallback: 26, allowZero: true },
      { id: "wpBlurRange", prop: "blur", fallback: 0, allowZero: true }
    ];
    rangeSpecs.forEach(function (spec) {
      const el = document.getElementById(spec.id);
      if (!el) return;
      el.addEventListener("input", function () {
        const num = Number(el.value);
        CM.state.wallpaper[spec.prop] = (spec.allowZero ? isNaN(num) : !num) ? spec.fallback : num;
        applyWallpaperUI({ skipPresets: true });
        saveWallpaperDebounced();
      });
      el.addEventListener("change", function () {
        saveWallpaperConfig();
      });
    });

    const glassRangeEl = document.getElementById("wpGlassBlurRange");
    if (glassRangeEl) {
      glassRangeEl.addEventListener("input", function () {
        applyGlassBlur(glassRangeEl.value, true);
      });
      glassRangeEl.addEventListener("change", function () {
        applyGlassBlur(glassRangeEl.value, true);
      });
    }

    const wpFitModeEl = document.getElementById("wpFitModeGroup");
    if (wpFitModeEl) {
      wpFitModeEl.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-wp-fit]");
        if (!btn) return;
        CM.state.wallpaper.fit = btn.getAttribute("data-wp-fit") === "cover" ? "cover" : "contain";
        applyWallpaperUI({ skipPresets: true });
        saveWallpaperConfig();
      });
    }

    const wpFileInput = document.getElementById("wpFileInput");
    const wpUploadBtn = document.getElementById("wpUploadBtn");
    if (wpUploadBtn && wpFileInput) {
      wpUploadBtn.addEventListener("click", function () {
        wpFileInput.click();
      });
      wpFileInput.addEventListener("change", function () {
        const file = wpFileInput.files && wpFileInput.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = function () {
          CM.state.wallpaper.customDataUrl = String(reader.result || "");
          CM.state.wallpaper.enabled = true;
          applyWallpaperUI();
          saveWallpaperConfig();
          CM.utils.showToast("已更换自定义壁纸");
          wpFileInput.value = "";
        };
        reader.readAsDataURL(file);
      });
    }

    const wpResetBtn = document.getElementById("wpResetBtn");
    if (wpResetBtn) {
      wpResetBtn.addEventListener("click", function () {
        CM.state.wallpaper = Object.assign({}, CM.cfg.DEFAULT_WALLPAPER_CFG);
        applyGlassBlur(DEFAULT_GLASS_BLUR, true);
        applyWallpaperUI();
        saveWallpaperConfig();
        CM.utils.showToast("已恢复默认壁纸与透明度");
      });
    }
  }

  Object.assign(CM.storage, {
    ensureProgressShape, hasEntryNote, countProgressItems, openProgressIDB,
    idbGetProgress, idbSetProgress, syncBackupReminderUI, scheduleDesktopBackupPush,
    applyIdRedirects, syncWindowThemeColor, loadUserProgress,
    hydrateAsyncStorageAndDesktopSync, saveWallpaperConfig, applyWallpaperUI,
    applyGlassBlur, loadGlassBlurPref,
    selectWallpaperPreset, bindWallpaperControls, saveUserProgress, compressImageBlobToDataUrl,
    attachImageToNote, deleteNoteImage, handleNoteImagePaste, triggerPrint,
    buildExportPayload, openImportModeModal, executeImport
  });
})();
