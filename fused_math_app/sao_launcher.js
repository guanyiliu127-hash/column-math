/**
 * sao_launcher.js — Column math · 刀剑神域 (Aincrad) 过场选单与音频引擎
 *
 * 职责：
 *   1. 开机动画结束后（或未开启开机动画时启动即进入）展示两步式 SAO 浮空光幕选单：
 *      Step 1 学科选择（数学分析 / 高等代数） -> Step 2 模式选择（知识库 / 刷题 / 融合书本） -> Link Start 传送进入工作台。
 *   2. 离线/在线通用 SAO 音频引擎：
 *      - 自动检测 assets/boot/sao_bgm.mp3（若用户自备原声 MP3 则优先使用）
 *      - 否则使用多声部 Web Audio 合成艾恩葛朗特风格竖琴琶音 + 温暖弦乐循环 BGM
 *      - 全套 SAO 经典水晶菜单音效（展开 / 悬停 / 确认 / 返回 / Link Start 传送光束）
 *      - 进入正文后 BGM 平滑淡出，主界面菜单保留「背景音乐」与「SAO 导航大厅」入口
 */
(function () {
  "use strict";

  const SUBJECT_KEY = "fused_math_workbench_subject_v1";
  const APP_MODE_KEY = "fused_math_app_mode_v1";
  const WORKSPACE_BGM_KEY = "column_math_workspace_bgm_v1";
  const PORTAL_BGM_KEY = "column_math_portal_bgm_v1";

  function safeGet(key) {
    try {
      return localStorage.getItem(key);
    } catch (e) {
      return null;
    }
  }

  function safeSet(key, val) {
    try {
      localStorage.setItem(key, val);
    } catch (e) {}
  }

  /* ==========================================================================
     1. SAO 风格 Web Audio 音效与 BGM 合成引擎（支持自定义 sao_bgm.mp3 优先）
     ========================================================================== */
  class SaoAudioEngine {
    constructor() {
      this.ctx = null;
      this.masterGain = null;
      this.bgmGain = null;
      this.sfxGain = null;

      this.portalBgmEnabled = safeGet(PORTAL_BGM_KEY) !== "0";
      this.workspaceBgmEnabled = safeGet(WORKSPACE_BGM_KEY) === "1";

      this.isPlayingBgm = false;
      this.isFadingOutBgm = false;
      this.bgmSourceMode = "none"; // "mp3" | "synth" | "none"
      this.mp3Audio = null;
      this.mp3Available = null; // null = unknown, true/false
      this.mp3ProbePromise = null;

      this.synthTimer = null;
      this.synthStep = 0;
      this.padOscs = [];
      this.fadeTimer = null;
      this.fadeOutTimeout = null;
      this.sfxCache = {};
      this.sfxSources = {
        open: "assets/sao/fadeIn.wav",
        select: "assets/sao/press.wav",
        hover: "assets/sao/press.wav",
        back: "assets/sao/fadeOut.wav",
        teleport: "assets/sao/fadeIn.wav"
      };
    }

    ensureContext() {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return null;
        this.ctx = new AudioCtx();

        this.masterGain = this.ctx.createGain();
        this.masterGain.gain.value = 1.0;
        this.masterGain.connect(this.ctx.destination);

        this.bgmGain = this.ctx.createGain();
        this.bgmGain.gain.value = 0.0001;
        this.bgmGain.connect(this.masterGain);

        this.sfxGain = this.ctx.createGain();
        this.sfxGain.gain.value = 0.72;
        this.sfxGain.connect(this.masterGain);
      }
      if (this.ctx.state === "suspended") {
        this.ctx.resume().catch(() => {});
      }
      return this.ctx;
    }

    unlock() {
      const ctx = this.ensureContext();
      if (ctx && ctx.state === "suspended") {
        ctx.resume().catch(() => {});
      }
      if (this.isPlayingBgm && this.bgmSourceMode === "mp3" && this.mp3Audio && this.mp3Audio.paused) {
        this.mp3Audio.play().catch(() => {});
      }
    }

    probeCustomMp3() {
      if (this.mp3Available !== null) return Promise.resolve(this.mp3Available);
      if (this.mp3ProbePromise) return this.mp3ProbePromise;

      this.mp3ProbePromise = new Promise((resolve) => {
        try {
          const probe = new Audio("assets/boot/sao_bgm.mp3");
          probe.preload = "auto";
          let settled = false;
          const finish = (ok) => {
            if (settled) return;
            settled = true;
            this.mp3Available = ok;
            if (ok) {
              probe.loop = true;
              probe.volume = 0.36;
              this.mp3Audio = probe;
            }
            resolve(ok);
          };
          probe.addEventListener("canplay", () => finish(true), { once: true });
          probe.addEventListener("canplaythrough", () => finish(true), { once: true });
          probe.addEventListener("error", () => finish(false), { once: true });
          setTimeout(() => finish(false), 1200);
        } catch (e) {
          this.mp3Available = false;
          resolve(false);
        }
      });
      return this.mp3ProbePromise;
    }

    playSaoWav(kind, volume) {
      const src = this.sfxSources[kind];
      if (!src) return false;
      try {
        let entry = this.sfxCache[src];
        if (!entry) {
          const pool = [];
          for (let i = 0; i < 3; i++) {
            const a = new Audio(src);
            a.preload = "auto";
            pool.push(a);
          }
          entry = { pool: pool, idx: 0 };
          this.sfxCache[src] = entry;
        }
        const clip = entry.pool[entry.idx];
        entry.idx = (entry.idx + 1) % entry.pool.length;
        if (clip.readyState > 0) {
          clip.pause();
          clip.currentTime = 0;
        }
        clip.volume = Math.max(0, Math.min(1, volume));
        clip.play().catch(() => {});
        return true;
      } catch (e) {
        return false;
      }
    }

    /* ---------- SAO 经典菜单音效（真实 WAV 素材 + Web Audio 传送共鸣） ---------- */
    playSfx(kind) {
      if (kind === "hover") {
        this.playSaoWav("hover", 0.14);
        return;
      }
      if (kind === "select") {
        this.playSaoWav("select", 0.56);
        return;
      }
      if (kind === "back") {
        this.playSaoWav("back", 0.5);
        return;
      }
      if (kind === "open") {
        this.playSaoWav("open", 0.52);
        return;
      }
      if (kind === "teleport") {
        this.playSaoWav("teleport", 0.62);
      }

      const ctx = this.ensureContext();
      if (!ctx || !this.sfxGain) return;
      if (ctx.state === "suspended") {
        ctx.resume().catch(() => {});
      }
      const now = ctx.currentTime;

      const ping = (freq, startOffset, dur, vol, type = "sine") => {
        const osc = ctx.createOscillator();
        const g = ctx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq, now + startOffset);
        g.gain.setValueAtTime(0.0001, now + startOffset);
        g.gain.exponentialRampToValueAtTime(vol, now + startOffset + 0.008);
        g.gain.exponentialRampToValueAtTime(0.0001, now + startOffset + dur);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(now + startOffset);
        osc.stop(now + startOffset + dur + 0.02);
      };

      if (kind === "teleport") {
        // Link Start 传送光柱：升调共鸣和弦 + 空气滤噪光束
        [523.25, 783.99, 1046.5, 1318.51, 1567.98, 2093.0].forEach((f, idx) => {
          ping(f, idx * 0.045, 0.55 - idx * 0.04, 0.11, idx % 2 === 0 ? "sine" : "triangle");
        });
        const bufSize = Math.floor(ctx.sampleRate * 0.55);
        const buf = ctx.createBuffer(1, bufSize, ctx.sampleRate);
        const data = buf.getChannelData(0);
        for (let i = 0; i < bufSize; i++) {
          data[i] = (Math.random() * 2 - 1) * (1 - i / bufSize);
        }
        const noise = ctx.createBufferSource();
        noise.buffer = buf;
        const filter = ctx.createBiquadFilter();
        filter.type = "bandpass";
        filter.frequency.setValueAtTime(600, now);
        filter.frequency.exponentialRampToValueAtTime(3400, now + 0.5);
        filter.Q.value = 1.6;
        const ng = ctx.createGain();
        ng.gain.setValueAtTime(0.001, now);
        ng.gain.linearRampToValueAtTime(0.14, now + 0.14);
        ng.gain.exponentialRampToValueAtTime(0.0001, now + 0.55);
        noise.connect(filter);
        filter.connect(ng);
        ng.connect(this.sfxGain);
        noise.start(now);
      }
    }

    /* ---------- 艾恩葛朗特柔和竖琴弦乐循环 BGM ---------- */
    async startBgm() {
      if (this.fadeTimer) {
        clearInterval(this.fadeTimer);
        this.fadeTimer = null;
      }
      if (this.fadeOutTimeout) {
        clearTimeout(this.fadeOutTimeout);
        this.fadeOutTimeout = null;
      }
      if (this.isPlayingBgm && !this.isFadingOutBgm) return;
      const wasFadingOut = this.isFadingOutBgm;
      this.isFadingOutBgm = false;
      this.isPlayingBgm = true;

      if (wasFadingOut && this.bgmSourceMode === "mp3" && this.mp3Audio) {
        try {
          if (this.mp3Audio.paused) await this.mp3Audio.play();
          let v = Math.max(0.01, this.mp3Audio.volume || 0.01);
          this.fadeTimer = setInterval(() => {
            v = Math.min(0.38, v + 0.03);
            if (this.mp3Audio) this.mp3Audio.volume = v;
            if (v >= 0.38) {
              clearInterval(this.fadeTimer);
              this.fadeTimer = null;
            }
          }, 60);
        } catch (e) {}
        return;
      }
      if (wasFadingOut && this.bgmSourceMode === "synth" && this.ctx && this.bgmGain) {
        const now = this.ctx.currentTime;
        this.bgmGain.gain.cancelScheduledValues(now);
        this.bgmGain.gain.setValueAtTime(Math.max(0.0001, this.bgmGain.gain.value), now);
        this.bgmGain.gain.linearRampToValueAtTime(0.24, now + 0.6);
        return;
      }

      const hasMp3 = await this.probeCustomMp3();
      if (!this.isPlayingBgm) return;

      if (hasMp3 && this.mp3Audio) {
        this.bgmSourceMode = "mp3";
        try {
          this.mp3Audio.volume = 0.01;
          await this.mp3Audio.play();
          let v = 0.01;
          this.fadeTimer = setInterval(() => {
            v = Math.min(0.38, v + 0.03);
            if (this.mp3Audio) this.mp3Audio.volume = v;
            if (v >= 0.38) {
              clearInterval(this.fadeTimer);
              this.fadeTimer = null;
            }
          }, 60);
        } catch (e) {
          // 若自动播放受阻，待用户首次交互 unlock() 续播
        }
        return;
      }

      this.bgmSourceMode = "synth";
      this._startSynthLoop();
    }

    _startSynthLoop() {
      const ctx = this.ensureContext();
      if (!ctx || !this.bgmGain) return;

      const now = ctx.currentTime;
      this.bgmGain.gain.cancelScheduledValues(now);
      this.bgmGain.gain.setValueAtTime(Math.max(0.0001, this.bgmGain.gain.value), now);
      this.bgmGain.gain.linearRampToValueAtTime(0.24, now + 1.4);

      // 温暖 Aincrad 城镇 / 温情弦乐和声进行（E大调 / C#小调 8 小节循环，76 BPM）
      const chords = [
        { bass: 138.59, pad: [277.18, 329.63, 415.3], arp: [277.18, 415.3, 493.88, 659.25, 493.88, 415.3, 329.63, 415.3] }, // C#m7
        { bass: 110.0, pad: [220.0, 277.18, 329.63], arp: [220.0, 329.63, 440.0, 554.37, 440.0, 329.63, 277.18, 329.63] },  // Aadd9
        { bass: 164.81, pad: [329.63, 415.3, 493.88], arp: [329.63, 415.3, 493.88, 659.25, 493.88, 415.3, 329.63, 493.88] }, // E
        { bass: 123.47, pad: [246.94, 369.99, 493.88], arp: [246.94, 369.99, 493.88, 622.25, 493.88, 369.99, 329.63, 369.99] } // B
      ];
      const melodyNotes = {
        0: 659.25, 3: 830.61, 6: 739.99,
        8: 659.25, 11: 554.37, 14: 659.25,
        16: 830.61, 19: 987.77, 22: 830.61,
        24: 739.99, 27: 659.25, 30: 493.88
      };

      const stepMs = 390;
      this.synthStep = 0;

      const triggerNote = (freq, dur, vol, type, lpfFreq) => {
        if (!this.ctx || !this.bgmGain || !this.isPlayingBgm) return;
        const t = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const filter = this.ctx.createBiquadFilter();
        const g = this.ctx.createGain();

        osc.type = type;
        osc.frequency.setValueAtTime(freq, t);
        filter.type = "lowpass";
        filter.frequency.setValueAtTime(lpfFreq, t);

        g.gain.setValueAtTime(0.0001, t);
        g.gain.linearRampToValueAtTime(vol, t + 0.025);
        g.gain.exponentialRampToValueAtTime(0.0001, t + dur);

        osc.connect(filter);
        filter.connect(g);
        g.connect(this.bgmGain);
        osc.start(t);
        osc.stop(t + dur + 0.05);
      };

      const triggerPad = (chord) => {
        if (!this.ctx || !this.bgmGain || !this.isPlayingBgm) return;
        const t = this.ctx.currentTime;
        [chord.bass, ...chord.pad].forEach((freq, idx) => {
          const osc = this.ctx.createOscillator();
          const filter = this.ctx.createBiquadFilter();
          const g = this.ctx.createGain();
          osc.type = idx === 0 ? "sine" : "triangle";
          osc.frequency.setValueAtTime(freq, t);
          filter.type = "lowpass";
          filter.frequency.setValueAtTime(idx === 0 ? 320 : 880, t);

          const peak = idx === 0 ? 0.14 : 0.065;
          const dur = (stepMs * 8) / 1000;
          g.gain.setValueAtTime(0.0001, t);
          g.gain.linearRampToValueAtTime(peak, t + 0.65);
          g.gain.linearRampToValueAtTime(peak * 0.72, t + dur - 0.5);
          g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.25);

          osc.connect(filter);
          filter.connect(g);
          g.connect(this.bgmGain);
          osc.start(t);
          osc.stop(t + dur + 0.3);
        });
      };

      const runStep = () => {
        if (!this.isPlayingBgm) return;
        const idx = this.synthStep % 32;
        const chordIdx = Math.floor(idx / 8);
        const subIdx = idx % 8;
        const chord = chords[chordIdx];

        if (subIdx === 0) {
          triggerPad(chord);
        }
        // 竖琴分解和弦
        triggerNote(chord.arp[subIdx], 1.55, 0.16, "triangle", 1900);
        // 清澈钟琴主旋律点缀
        if (melodyNotes[idx]) {
          triggerNote(melodyNotes[idx], 2.2, 0.09, "sine", 2600);
        }
        this.synthStep++;
      };

      runStep();
      this.synthTimer = setInterval(runStep, stepMs);
    }

    fadeOutBgm(durationMs = 800) {
      if (!this.isPlayingBgm) return;
      this.isFadingOutBgm = true;
      if (this.fadeTimer) {
        clearInterval(this.fadeTimer);
        this.fadeTimer = null;
      }
      if (this.fadeOutTimeout) {
        clearTimeout(this.fadeOutTimeout);
        this.fadeOutTimeout = null;
      }

      if (this.bgmSourceMode === "mp3" && this.mp3Audio) {
        const startVol = this.mp3Audio.volume || 0.35;
        const steps = Math.max(5, Math.floor(durationMs / 50));
        let cur = 0;
        this.fadeTimer = setInterval(() => {
          cur++;
          const ratio = Math.max(0, 1 - cur / steps);
          if (this.mp3Audio) this.mp3Audio.volume = startVol * ratio;
          if (cur >= steps) {
            this.stopBgmImmediate();
          }
        }, 50);
        return;
      }

      if (this.ctx && this.bgmGain) {
        const now = this.ctx.currentTime;
        this.bgmGain.gain.cancelScheduledValues(now);
        this.bgmGain.gain.setValueAtTime(Math.max(0.0001, this.bgmGain.gain.value), now);
        this.bgmGain.gain.exponentialRampToValueAtTime(0.0001, now + durationMs / 1000);
      }
      this.fadeOutTimeout = setTimeout(() => {
        this.fadeOutTimeout = null;
        if (!this.isPlayingBgm) return;
        this.stopBgmImmediate();
      }, durationMs + 40);
    }

    stopBgmImmediate() {
      this.isPlayingBgm = false;
      this.isFadingOutBgm = false;
      this.bgmSourceMode = "none";
      if (this.fadeTimer) {
        clearInterval(this.fadeTimer);
        this.fadeTimer = null;
      }
      if (this.synthTimer) {
        clearInterval(this.synthTimer);
        this.synthTimer = null;
      }
      if (this.mp3Audio) {
        try {
          this.mp3Audio.pause();
          this.mp3Audio.currentTime = 0;
        } catch (e) {}
      }
      if (this.ctx && this.bgmGain) {
        const now = this.ctx.currentTime;
        this.bgmGain.gain.cancelScheduledValues(now);
        this.bgmGain.gain.setValueAtTime(0.0001, now);
        if (this.ctx.state === "running") {
          this.ctx.suspend().catch(() => {});
        }
      }
      syncWorkspaceBgmMenuBtn();
    }
  }

  const audioEngine = new SaoAudioEngine();

  /* ==========================================================================
     2. SAO Aincrad 两步过场选单控制器
     ========================================================================== */
  const portalState = {
    isOpen: false,
    isTeleporting: false,
    step: 1,
    subject: safeGet(SUBJECT_KEY) === "advanced_algebra" ? "advanced_algebra" : "math_analysis",
    mode: ["practice", "framework", "book"].includes(safeGet(APP_MODE_KEY)) ? safeGet(APP_MODE_KEY) : "framework",
    hasShownInitial: false
  };

  function syncPortalStatsHud() {
    const appBridge = window.ColumnMathApp;
    const defaultTotal = portalState.subject === "advanced_algebra" ? 1159 : 2786;
    const stats = appBridge && typeof appBridge.getMasteryStats === "function"
      ? appBridge.getMasteryStats(portalState.subject)
      : { mastered: 0, total: defaultTotal, pct: 0, globalLevel: 1, activeTitleName: "起始之街旅人" };
    if (!stats.total) stats.total = defaultTotal;

    const pct = Math.max(0, Math.min(100, stats.pct || 0));
    const lv = stats.globalLevel || (1 + Math.floor((pct / 100) * 99));
    const lvEl = document.getElementById("saoLevelBadge");
    const titleEl = document.getElementById("saoTitleBadge");
    const fill = document.getElementById("saoHpFill");
    const hpText = document.getElementById("saoHpNumbers");
    if (lvEl) lvEl.textContent = "LV." + lv;
    if (titleEl && stats.activeTitleName) titleEl.textContent = stats.activeTitleName;
    if (fill) fill.style.width = Math.max(4, pct) + "%";
    if (hpText) hpText.textContent = stats.mastered + " / " + stats.total + " (" + pct + "%)";
  }

  function syncPortalBgmBtn() {
    const btn = document.getElementById("saoPortalBgmBtn");
    if (!btn) return;
    btn.textContent = audioEngine.portalBgmEnabled ? "BGM: ON" : "BGM: OFF";
    btn.classList.toggle("is-muted", !audioEngine.portalBgmEnabled);
  }

  function syncWorkspaceBgmMenuBtn() {
    const btn = document.getElementById("togglePortalBgmBtn");
    if (!btn) return;
    const isActive = Boolean(audioEngine.isPlayingBgm && !audioEngine.isFadingOutBgm);
    btn.textContent = isActive ? "背景音乐：开" : "背景音乐：关";
  }

  let preloadTimer = null;

  function scheduleSubjectPreload(subjectKey) {
    if (preloadTimer) {
      clearTimeout(preloadTimer);
      preloadTimer = null;
    }
    preloadTimer = setTimeout(() => {
      preloadTimer = null;
      if (window.ColumnMathApp && typeof window.ColumnMathApp.preloadSubject === "function") {
        window.ColumnMathApp.preloadSubject(subjectKey);
      }
    }, 200);
  }

  function renderPortalStepUI() {
    const overlay = document.getElementById("saoPortalOverlay");
    if (!overlay) return;

    const isStep2 = portalState.step === 2;
    overlay.classList.toggle("is-step-2", isStep2);

    const screen1 = document.getElementById("saoScreenDiscipline");
    const screen2 = document.getElementById("saoScreenModule");
    if (screen1) {
      screen1.hidden = isStep2;
      screen1.classList.toggle("is-active", !isStep2);
    }
    if (screen2) {
      screen2.hidden = !isStep2;
      screen2.classList.toggle("is-active", isStep2);
    }

    document.querySelectorAll("[data-sao-subject]").forEach((btn) => {
      const key = btn.getAttribute("data-sao-subject");
      const active = key === portalState.subject;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });

    document.querySelectorAll("[data-sao-mode]").forEach((btn) => {
      const m = btn.getAttribute("data-sao-mode");
      const active = m === portalState.mode;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });

    const subName = portalState.subject === "advanced_algebra" ? "Advanced Algebra" : "Mathematical Analysis";
    const modeNames = {
      framework: "Knowledge Base",
      practice: "Practice Mode",
      book: "Textbook Mode"
    };
    const subLabel = document.getElementById("saoSubpanelTitle");
    const ctaText = document.getElementById("saoLaunchSummary");
    if (subLabel) subLabel.textContent = subName;
    if (ctaText) ctaText.textContent = subName + " · " + (modeNames[portalState.mode] || "Knowledge Base");

    syncPortalStatsHud();
    // 延迟预加载至过场动画落定后执行，保证页面切换保持满帧流畅
    scheduleSubjectPreload(portalState.subject);
  }

  function openSaoPortal(opts) {
    const o = opts || {};
    const overlay = document.getElementById("saoPortalOverlay");
    if (!overlay) return;
    if (portalState.isOpen && overlay.classList.contains("is-open")) return;

    portalState.isOpen = true;
    portalState.isTeleporting = false;
    portalState.step = o.step || 1;
    portalState.subject = safeGet(SUBJECT_KEY) === "advanced_algebra" ? "advanced_algebra" : "math_analysis";
    const savedMode = safeGet(APP_MODE_KEY);
    portalState.mode = ["practice", "framework", "book"].includes(savedMode) ? savedMode : "framework";

    document.body.classList.add("sao-locked");
    syncPortalStatsHud();
    syncPortalBgmBtn();
    renderPortalStepUI();

    overlay.classList.remove("is-hidden", "is-leaving", "is-teleporting");
    overlay.classList.add("is-open");
    overlay.setAttribute("aria-hidden", "false");

    if (!o.muteAudio) {
      audioEngine.playSfx("open");
      if (audioEngine.portalBgmEnabled) {
        audioEngine.startBgm();
      }
    }
    syncWorkspaceBgmMenuBtn();
  }

  function completePortalToWorkbench(skipTeleport) {
    const overlay = document.getElementById("saoPortalOverlay");
    if (!overlay || portalState.isTeleporting) return;

    portalState.isTeleporting = true;
    const appBridge = window.ColumnMathApp;
    const alreadyReady = Boolean(
      appBridge &&
      typeof appBridge.isPortalTargetReady === "function" &&
      appBridge.isPortalTargetReady(portalState.subject, portalState.mode)
    );

    const hideOverlay = () => {
      portalState.isOpen = false;
      portalState.isTeleporting = false;
      document.body.classList.remove("sao-locked");
      overlay.classList.add("is-hidden");
      overlay.classList.remove("is-open", "is-leaving", "is-teleporting");
      overlay.setAttribute("aria-hidden", "true");

      if (!audioEngine.workspaceBgmEnabled) {
        audioEngine.fadeOutBgm(820);
      }
      syncWorkspaceBgmMenuBtn();
      window.dispatchEvent(new CustomEvent("columnmath:portal-closed"));
    };

    const finalize = async () => {
      if (!alreadyReady && appBridge && typeof appBridge.enterFromPortal === "function") {
        await appBridge.enterFromPortal(portalState.subject, portalState.mode);
      }
      hideOverlay();
    };

    // 若目标内容已预渲染就绪，直接无阻塞纯透明度淡出；否则先完成高帧率退场动画再切内容
    if (alreadyReady) {
      if (appBridge && typeof appBridge.enterFromPortal === "function") {
        appBridge.enterFromPortal(portalState.subject, portalState.mode);
      }
      document.body.classList.remove("sao-locked");
    }

    if (skipTeleport) {
      audioEngine.playSfx("back");
      overlay.classList.add("is-leaving");
      setTimeout(finalize, 180);
    } else {
      audioEngine.playSfx("teleport");
      overlay.classList.add("is-teleporting");
      setTimeout(finalize, 260);
    }
  }

  function bindPortalEvents() {
    const overlay = document.getElementById("saoPortalOverlay");
    if (!overlay || overlay.dataset.bound) return;
    overlay.dataset.bound = "1";

    const unlockOnce = () => {
      audioEngine.unlock();
    };
    overlay.addEventListener("pointerdown", unlockOnce, { passive: true });
    overlay.addEventListener("keydown", unlockOnce, { passive: true });

    // 悬停音效
    overlay.addEventListener("mouseover", (e) => {
      const btn = e.target.closest(".sao-node-btn, .sao-mode-card, .sao-link-start-btn, .sao-top-btn");
      if (btn && !btn.dataset.hovered) {
        btn.dataset.hovered = "1";
        audioEngine.playSfx("hover");
      }
    });
    overlay.addEventListener("mouseout", (e) => {
      const btn = e.target.closest(".sao-node-btn, .sao-mode-card, .sao-link-start-btn, .sao-top-btn");
      if (btn) delete btn.dataset.hovered;
    });

    // Step 1: 学科选择
    overlay.querySelectorAll("[data-sao-subject]").forEach((btn) => {
      btn.addEventListener("click", () => {
        portalState.subject = btn.getAttribute("data-sao-subject") || "math_analysis";
        portalState.step = 2;
        audioEngine.playSfx("select");
        renderPortalStepUI();
      });
    });

    // Step 2: 模式选择（单击选中，双击直接 Link Start）
    overlay.querySelectorAll("[data-sao-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        portalState.mode = btn.getAttribute("data-sao-mode") || "framework";
        audioEngine.playSfx("select");
        renderPortalStepUI();
      });
      btn.addEventListener("dblclick", () => {
        portalState.mode = btn.getAttribute("data-sao-mode") || "framework";
        renderPortalStepUI();
        completePortalToWorkbench(false);
      });
    });

    const backBtn = document.getElementById("saoBackStepBtn");
    if (backBtn) {
      backBtn.addEventListener("click", () => {
        portalState.step = 1;
        audioEngine.playSfx("back");
        renderPortalStepUI();
      });
    }

    const launchBtn = document.getElementById("saoLinkStartBtn");
    if (launchBtn) {
      launchBtn.addEventListener("click", () => {
        completePortalToWorkbench(false);
      });
    }

    const skipBtn = document.getElementById("saoPortalSkipBtn");
    if (skipBtn) {
      skipBtn.addEventListener("click", () => {
        completePortalToWorkbench(true);
      });
    }

    const bgmBtn = document.getElementById("saoPortalBgmBtn");
    if (bgmBtn) {
      bgmBtn.addEventListener("click", () => {
        audioEngine.portalBgmEnabled = !audioEngine.portalBgmEnabled;
        safeSet(PORTAL_BGM_KEY, audioEngine.portalBgmEnabled ? "1" : "0");
        if (audioEngine.portalBgmEnabled) {
          audioEngine.startBgm();
          audioEngine.playSfx("select");
        } else {
          audioEngine.fadeOutBgm(260);
          audioEngine.playSfx("back");
        }
        syncPortalBgmBtn();
      });
    }

    // 键盘支持：Enter 确认，Backspace 返回上一步，Esc 直接进入
    window.addEventListener("keydown", (e) => {
      if (!portalState.isOpen || portalState.isTeleporting) return;
      if (e.key === "Escape") {
        e.preventDefault();
        completePortalToWorkbench(true);
      } else if (e.key === "Backspace" && portalState.step === 2) {
        e.preventDefault();
        portalState.step = 1;
        audioEngine.playSfx("back");
        renderPortalStepUI();
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (portalState.step === 1) {
          portalState.step = 2;
          audioEngine.playSfx("select");
          renderPortalStepUI();
        } else {
          completePortalToWorkbench(false);
        }
      }
    });
  }

  window.ColumnMathAudio = {
    playSfx: (kind) => audioEngine.playSfx(kind),
    startBgm: () => audioEngine.startBgm(),
    fadeOutBgm: (ms) => audioEngine.fadeOutBgm(ms),
    toggleWorkspaceBgm: () => {
      audioEngine.unlock();
      if (audioEngine.isPlayingBgm && !audioEngine.isFadingOutBgm) {
        audioEngine.workspaceBgmEnabled = false;
        safeSet(WORKSPACE_BGM_KEY, "0");
        audioEngine.fadeOutBgm(420);
        audioEngine.playSfx("back");
      } else {
        audioEngine.workspaceBgmEnabled = true;
        safeSet(WORKSPACE_BGM_KEY, "1");
        audioEngine.startBgm();
        audioEngine.playSfx("select");
      }
      syncWorkspaceBgmMenuBtn();
      return Boolean(audioEngine.isPlayingBgm && !audioEngine.isFadingOutBgm);
    },
    isBgmPlaying: () => Boolean(audioEngine.isPlayingBgm && !audioEngine.isFadingOutBgm)
  };

  window.ColumnMathPortal = {
    openOnBoot: (opts) => {
      const o = opts || {};
      const q = new URLSearchParams(window.location.search);
      if (q.get("noportal") === "1") return;
      if (o.startAudio && portalState.isOpen) {
        audioEngine.playSfx("open");
        if (audioEngine.portalBgmEnabled) {
          audioEngine.startBgm();
        }
        syncWorkspaceBgmMenuBtn();
        return;
      }
      if (portalState.hasShownInitial) return;
      portalState.hasShownInitial = true;
      openSaoPortal({ step: 1, muteAudio: Boolean(o.muteAudio) });
    },
    open: (opts) => openSaoPortal(opts),
    isOpen: () => portalState.isOpen
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      bindPortalEvents();
      const bootOv = document.getElementById("bootOverlay");
      if (!bootOv || bootOv.classList.contains("is-hidden")) {
        window.ColumnMathPortal.openOnBoot();
      }
    });
  } else {
    bindPortalEvents();
    const bootOv = document.getElementById("bootOverlay");
    if (!bootOv || bootOv.classList.contains("is-hidden")) {
      window.ColumnMathPortal.openOnBoot();
    }
  }

  window.addEventListener("columnmath:ready", () => {
    if (portalState.isOpen) {
      syncPortalStatsHud();
    }
  });
})();
