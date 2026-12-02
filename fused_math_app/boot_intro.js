/**
 * boot_intro.js — Column math 沉浸式开机动画引擎 (v1.0)
 * 灵感源自 Roxy-Antigravity-Boot-Animation，结合 wallpaper_234.jpg 专属定制：
 *   Act 1 (0.0s–1.8s)  虚空线描 · 翡翠荧光线稿径向展开
 *   Act 2 (1.5s–3.5s)  霓虹充能 · 电光轮廓与数学几何星环旋转
 *   Act 3 (3.1s–5.8s)  闪光觉醒 · 夜间彩绘降临、细剑流光与横幅铭牌
 *   Act 4 (5.6s–7.4s)  星芒爆发 · 四角星芒与暖白纸张渐融进入工作台
 */
(function () {
  "use strict";

  const BOOT_AUTO_KEY = "fused_math_boot_anim_v1";
  const BOOT_SFX_KEY = "fused_math_boot_sfx_v1";
  const INTRO_DURATION = 7.4;

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const smooth = (a, b, x) => {
    const t = clamp((x - a) / (b - a));
    return t * t * (3 - 2 * t);
  };
  const smoother = (a, b, x) => {
    const t = clamp((x - a) / (b - a));
    return t * t * t * (t * (t * 6 - 15) + 10);
  };

  /* ==========================================================================
     亚丝娜原声开机音轨控制器 (assets/boot/asuna_boot.mp3)
     ========================================================================== */
  class BootAudio {
    constructor() {
      const savedSfx = safeGetStorage(BOOT_SFX_KEY);
      this.enabled = savedSfx !== "0";
      this.srcUrl = "assets/boot/asuna_boot.mp3";
      this.audio = null;
      this.started = false;
      this.blocked = false;
    }

    ensureAudio() {
      if (!this.audio) {
        this.audio = new Audio(this.srcUrl);
        this.audio.preload = "auto";
        this.audio.volume = 0.88;
      }
      return this.audio;
    }

    tryStart(t = 0) {
      if (!this.enabled || t >= 6.8) return;
      try {
        const audio = this.ensureAudio();
        audio.volume = 0.88;
        audio.currentTime = Math.max(0, Math.min(6.8, t));
        const p = audio.play();
        this.started = true;
        if (p && typeof p.catch === "function") {
          p.catch(() => {
            this.blocked = true;
            this.started = false;
          });
        }
      } catch (e) {
        this.blocked = true;
        this.started = false;
      }
    }

    unlock(t = 0) {
      if (this.enabled && !this.started && t < 6.8) {
        this.blocked = false;
        this.tryStart(t);
      }
    }

    cue(t) {
      if (!this.enabled || !this.audio) return;
      if (!this.started && !this.blocked && t >= 0.01 && t < 6.6) {
        this.tryStart(t);
      }
    }

    fadeOutAndStop() {
      if (!this.audio || this.audio.paused) {
        this.stop();
        return;
      }
      const startVol = this.audio.volume;
      const t0 = performance.now();
      const step = (now) => {
        const p = clamp((now - t0) / 280);
        if (this.audio) {
          this.audio.volume = Math.max(0, startVol * (1 - p));
        }
        if (p < 1) {
          requestAnimationFrame(step);
        } else {
          this.stop();
        }
      };
      requestAnimationFrame(step);
    }

    stop() {
      this.started = false;
      if (this.audio) {
        try {
          this.audio.pause();
          this.audio.currentTime = 0;
          this.audio.volume = 0.88;
        } catch (e) {}
      }
    }

    release() {
      this.stop();
      if (this.audio) {
        try {
          this.audio.removeAttribute("src");
          this.audio.load();
        } catch (e) {}
        this.audio = null;
      }
    }

    reset() {
      this.stop();
      if (this.enabled) {
        this.tryStart(0);
      }
    }

    toggle(t = 0) {
      this.enabled = !this.enabled;
      safeSetStorage(BOOT_SFX_KEY, this.enabled ? "1" : "0");
      if (!this.enabled) {
        this.stop();
      } else {
        this.blocked = false;
        this.tryStart(t);
      }
      return this.enabled;
    }
  }

  /* ==========================================================================
     Canvas 高阶光效引擎：翡翠星尘、SAO菱形碎片、数学符号、剑锋流光与四角星芒
     ========================================================================== */
  class BootFX {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.dpr = Math.min(window.devicePixelRatio || 1, 2);
      this.w = 1420;
      this.h = 920;

      this.motes = [];
      this.shards = [];
      this.glyphs = [];
      this.outroDust = [];

      let seed = 20261130;
      const rand = () => {
        seed = (seed * 1664525 + 1013904223) >>> 0;
        return seed / 4294967296;
      };

      // 飘浮星尘微粒
      for (let i = 0; i < 64; i++) {
        this.motes.push({
          x: rand(),
          y: rand(),
          r: 0.9 + rand() * 2.1,
          spdY: 0.014 + rand() * 0.026,
          spdX: (rand() - 0.5) * 0.012,
          phase: rand() * Math.PI * 2,
          tw: 1.6 + rand() * 2.4,
          star: rand() > 0.58,
          hue: rand() > 0.35 ? "148,255,218" : "212,246,255"
        });
      }

      // SAO 风格翡翠多边形碎片粒子
      for (let i = 0; i < 22; i++) {
        this.shards.push({
          x: 0.52 + rand() * 0.46,
          y: rand(),
          size: 5 + rand() * 11,
          rot: rand() * Math.PI * 2,
          rotSpd: (rand() - 0.5) * 0.8,
          spdY: 0.022 + rand() * 0.032,
          phase: rand() * Math.PI * 2,
          skew: 0.45 + rand() * 0.45,
          emerald: rand() > 0.25
        });
      }

      // 左侧暗空区微光数学符号（Column math 专属，按字号分桶减少每帧 font 切换）
      const symbols = ["∫", "∑", "∂", "lim", "det", "∇", "λ", "∀", "∃", "⊗", "ℝⁿ", "□"];
      const fontBuckets = [14, 18, 22];
      for (let i = 0; i < 16; i++) {
        const size = fontBuckets[i % fontBuckets.length];
        this.glyphs.push({
          text: symbols[i % symbols.length],
          x: 0.06 + rand() * 0.46,
          y: 0.10 + rand() * 0.80,
          spdY: 0.009 + rand() * 0.015,
          size: size,
          font: `italic ${size}px Georgia, "Noto Serif SC", serif`,
          phase: rand() * Math.PI * 2
        });
      }
      this.glyphs.sort((a, b) => a.size - b.size);

      // 终章向上消散星尘
      for (let i = 0; i < 52; i++) {
        this.outroDust.push({
          x: 0.14 + rand() * 0.78,
          y0: 0.20 + rand() * 0.72,
          lift: 0.14 + rand() * 0.26,
          drift: (rand() - 0.5) * 0.07,
          delay: rand() * 0.65,
          dur: 1.05 + rand() * 0.75,
          r: 0.9 + rand() * 2.0,
          star: rand() > 0.55
        });
      }

      this.resize();
      this._onResize = () => this.resize();
      window.addEventListener("resize", this._onResize);
    }

    destroy() {
      if (this._onResize) {
        window.removeEventListener("resize", this._onResize);
        this._onResize = null;
      }
    }

    resize() {
      this.dpr = Math.min(window.devicePixelRatio || 1, 1.35);
      this.w = Math.max(1, this.canvas.clientWidth || window.innerWidth);
      this.h = Math.max(1, this.canvas.clientHeight || window.innerHeight);
      const nw = Math.round(this.w * this.dpr);
      const nh = Math.round(this.h * this.dpr);
      if (this.canvas.width !== nw) this.canvas.width = nw;
      if (this.canvas.height !== nh) this.canvas.height = nh;
    }

    // 精确对齐 object-fit: cover; object-position: 66% 46% 的 16:10 (1920x1200) 图层坐标
    imgToScreen(nx, ny, px = 0, py = 0) {
      const imgAspect = 1920 / 1200;
      const viewAspect = this.w / this.h;
      let drawW, drawH, offX, offY;
      if (viewAspect > imgAspect) {
        drawW = this.w * 1.06;
        drawH = drawW / imgAspect;
        offX = (this.w - drawW) * 0.66;
        offY = (this.h - drawH) * 0.46;
      } else {
        drawH = this.h * 1.06;
        drawW = drawH * imgAspect;
        offX = (this.w - drawW) * 0.66;
        offY = (this.h - drawH) * 0.46;
      }
      return [offX + nx * drawW + px, offY + ny * drawH + py];
    }

    drawStarFlare(cx, cy, radius, intensity, anamorphic = 0, angle = 0) {
      if (intensity <= 0.004) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";

      const halo = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius * 1.18);
      halo.addColorStop(0, `rgba(255,255,255,${clamp(intensity * 0.92)})`);
      halo.addColorStop(0.18, `rgba(167,243,208,${clamp(intensity * 0.66)})`);
      halo.addColorStop(0.48, `rgba(56,189,248,${clamp(intensity * 0.24)})`);
      halo.addColorStop(1, "rgba(16,85,78,0)");
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, radius * 1.18, 0, Math.PI * 2);
      ctx.fill();

      ctx.translate(cx, cy);
      ctx.rotate(angle);
      const drawSpike = (len, thick, alpha) => {
        const g = ctx.createLinearGradient(-len, 0, len, 0);
        g.addColorStop(0, "rgba(110,231,183,0)");
        g.addColorStop(0.42, `rgba(167,243,208,${clamp(alpha * 0.58)})`);
        g.addColorStop(0.5, `rgba(255,255,255,${clamp(alpha)})`);
        g.addColorStop(0.58, `rgba(167,243,208,${clamp(alpha * 0.58)})`);
        g.addColorStop(1, "rgba(110,231,183,0)");
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.moveTo(-len, 0);
        ctx.quadraticCurveTo(0, -thick, len, 0);
        ctx.quadraticCurveTo(0, thick, -len, 0);
        ctx.fill();
      };
      drawSpike(radius * 1.38, Math.max(2.5, radius * 0.055), intensity * 0.92);
      ctx.rotate(Math.PI / 2);
      drawSpike(radius * 1.56, Math.max(2.5, radius * 0.055), intensity * 0.96);
      ctx.rotate(Math.PI / 4);
      drawSpike(radius * 0.54, Math.max(1.4, radius * 0.025), intensity * 0.44);
      ctx.rotate(Math.PI / 2);
      drawSpike(radius * 0.54, Math.max(1.4, radius * 0.025), intensity * 0.44);
      ctx.restore();

      if (anamorphic > 0.01) {
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        const bw = this.w * 0.98;
        const bh = Math.max(3, radius * 0.068);
        const ag = ctx.createLinearGradient(cx - bw * 0.5, cy, cx + bw * 0.5, cy);
        ag.addColorStop(0, "rgba(110,231,183,0)");
        ag.addColorStop(0.32, `rgba(153,246,228,${clamp(anamorphic * 0.36)})`);
        ag.addColorStop(0.5, `rgba(255,255,255,${clamp(anamorphic * 0.95)})`);
        ag.addColorStop(0.68, `rgba(153,246,228,${clamp(anamorphic * 0.36)})`);
        ag.addColorStop(1, "rgba(110,231,183,0)");
        ctx.fillStyle = ag;
        ctx.fillRect(cx - bw * 0.5, cy - bh * 0.5, bw, bh);
        ctx.restore();
      }
    }

    drawSacredGeometry(t, px, py, fadeOut) {
      // Act 2–3 (1.4s–5.9s): 在剑锷背后绘制微光数学几何星环与坐标刻度
      const ringAlpha = smooth(1.3, 2.3, t) * (1 - smooth(5.5, 6.4, t)) * (1 - fadeOut * 0.9);
      if (ringAlpha <= 0.01) return;

      const ctx = this.ctx;
      const [cx, cy] = this.imgToScreen(0.628, 0.452, px * 0.7, py * 0.7);
      const baseR = Math.min(this.w, this.h) * (0.20 + 0.03 * smooth(1.4, 3.8, t));

      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.translate(cx, cy);

      // 外圈旋转细环
      ctx.save();
      ctx.rotate(t * 0.22);
      ctx.strokeStyle = `rgba(110, 231, 183, ${(ringAlpha * 0.24).toFixed(3)})`;
      ctx.lineWidth = 1.1;
      ctx.setLineDash([8, 12, 2, 12]);
      ctx.beginPath();
      ctx.arc(0, 0, baseR * 1.24, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();

      // 内圈逆向多边形仪典环
      ctx.save();
      ctx.rotate(-t * 0.32);
      ctx.strokeStyle = `rgba(165, 243, 252, ${(ringAlpha * 0.20).toFixed(3)})`;
      ctx.lineWidth = 1.0;
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {
        const a = (i * Math.PI) / 3;
        const x = Math.cos(a) * baseR * 0.88;
        const y = Math.sin(a) * baseR * 0.88;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.stroke();

      // 刻度短线
      for (let i = 0; i < 12; i++) {
        const a = (i * Math.PI) / 6;
        const r1 = baseR * 0.98;
        const r2 = baseR * (i % 3 === 0 ? 1.09 : 1.04);
        ctx.beginPath();
        ctx.moveTo(Math.cos(a) * r1, Math.sin(a) * r1);
        ctx.lineTo(Math.cos(a) * r2, Math.sin(a) * r2);
        ctx.stroke();
      }
      ctx.restore();

      ctx.restore();
    }

    drawOutroDispersion(t, px, py) {
      if (t < 5.65 || t > 7.5) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";

      const sp = clamp((t - 5.65) / 1.35);
      if (sp < 1) {
        const exhale = Math.sin(sp * Math.PI) * (1 - sp * 0.4);
        const [bx, by] = this.imgToScreen(0.628, 0.452, px, py);
        const bw = this.w * (0.48 + sp * 0.72);
        const bh = Math.max(2, this.h * (0.022 * (1 - sp * 0.55)));
        const g = ctx.createLinearGradient(bx - bw * 0.5, by, bx + bw * 0.5, by);
        g.addColorStop(0, "rgba(110,231,183,0)");
        g.addColorStop(0.35, `rgba(167,243,208,${clamp(exhale * 0.20)})`);
        g.addColorStop(0.5, `rgba(255,255,255,${clamp(exhale * 0.42)})`);
        g.addColorStop(0.65, `rgba(167,243,208,${clamp(exhale * 0.20)})`);
        g.addColorStop(1, "rgba(110,231,183,0)");
        ctx.fillStyle = g;
        ctx.fillRect(bx - bw * 0.5, by - bh * 0.5, bw, bh);
      }

      for (const s of this.outroDust) {
        const dp = clamp((t - 5.65 - s.delay) / s.dur);
        if (dp <= 0 || dp >= 1) continue;
        const a = Math.sin(dp * Math.PI) * Math.pow(1 - dp, 0.6) * 0.78;
        const easeUp = 1 - Math.pow(1 - dp, 2.2);
        const sx = (s.x + s.drift * easeUp) * this.w + px * 0.35;
        const sy = (s.y0 - s.lift * easeUp) * this.h + py * 0.35;
        if (s.star) {
          const d = s.r * 3.5;
          ctx.strokeStyle = `rgba(180,255,228,${a.toFixed(3)})`;
          ctx.lineWidth = 1.0;
          ctx.beginPath();
          ctx.moveTo(sx - d, sy);
          ctx.lineTo(sx + d, sy);
          ctx.moveTo(sx, sy - d);
          ctx.lineTo(sx, sy + d);
          ctx.stroke();
        }
        ctx.fillStyle = `rgba(232,255,248,${a.toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    render(t, smx, smy, fadeOut = 0) {
      const ctx = this.ctx;
      ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      ctx.clearRect(0, 0, this.w, this.h);

      const px = -smx * 12;
      const py = -smy * 8;
      const flareKeep = 1 - fadeOut * 0.88;

      // 1. 飘浮星尘与翡翠十字星光
      const moteAlpha = smooth(0.35, 1.8, t) * (0.82 - fadeOut * 0.65);
      if (moteAlpha > 0.01) {
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (const m of this.motes) {
          const x = (((m.x + t * m.spdX) % 1) + 1) % 1 * this.w + px * 0.55;
          const y = (((m.y - t * m.spdY) % 1) + 1) % 1 * this.h + py * 0.55;
          const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * m.tw + m.phase));
          const a = moteAlpha * tw * 0.85;
          if (m.star && tw > 0.58) {
            const s = m.r * 3.6;
            ctx.strokeStyle = `rgba(${m.hue},${a.toFixed(3)})`;
            ctx.lineWidth = 1.0;
            ctx.beginPath();
            ctx.moveTo(x - s, y);
            ctx.lineTo(x + s, y);
            ctx.moveTo(x, y - s);
            ctx.lineTo(x, y + s);
            ctx.stroke();
          }
          ctx.fillStyle = `rgba(${m.hue},${a.toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(x, y, m.r, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      }

      // 2. SAO 多边形晶体碎片粒子
      const shardAlpha = smooth(1.1, 2.4, t) * (1 - fadeOut * 0.9);
      if (shardAlpha > 0.01) {
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (const s of this.shards) {
          const x = s.x * this.w + Math.sin(t * 0.8 + s.phase) * 14 + px * 0.7;
          const y = (((s.y - t * s.spdY) % 1) + 1) % 1 * this.h + py * 0.7;
          const a = shardAlpha * (0.28 + 0.28 * Math.sin(t * 1.9 + s.phase));
          ctx.save();
          ctx.translate(x, y);
          ctx.rotate(s.rot + t * s.rotSpd);
          ctx.beginPath();
          ctx.moveTo(0, -s.size);
          ctx.lineTo(s.size * s.skew, 0);
          ctx.lineTo(0, s.size * 0.85);
          ctx.lineTo(-s.size * s.skew, 0);
          ctx.closePath();
          ctx.fillStyle = s.emerald
            ? `rgba(110, 231, 183, ${(a * 0.45).toFixed(3)})`
            : `rgba(220, 252, 245, ${(a * 0.35).toFixed(3)})`;
          ctx.strokeStyle = `rgba(167, 243, 208, ${(a * 0.9).toFixed(3)})`;
          ctx.lineWidth = 1.0;
          ctx.fill();
          ctx.stroke();
          ctx.restore();
        }
        ctx.restore();
      }

      // 3. 左侧暗空区微光数学符号
      const glyphAlpha = smooth(0.6, 2.0, t) * (1 - smooth(5.5, 6.4, t)) * (1 - fadeOut * 0.95);
      if (glyphAlpha > 0.01) {
        ctx.save();
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        let curFont = "";
        for (const g of this.glyphs) {
          const x = g.x * this.w + px * 0.3;
          const y = (((g.y - t * g.spdY) % 1) + 1) % 1 * this.h + py * 0.3;
          const pulse = 0.4 + 0.6 * (0.5 + 0.5 * Math.sin(t * 1.4 + g.phase));
          const a = glyphAlpha * pulse * 0.24;
          if (curFont !== g.font) {
            curFont = g.font;
            ctx.font = curFont;
          }
          ctx.fillStyle = `rgba(167, 243, 208, ${a.toFixed(3)})`;
          ctx.fillText(g.text, x, y);
        }
        ctx.restore();
      }

      // 4. 剑锷数学几何星环
      this.drawSacredGeometry(t, px, py, fadeOut);

      // 5. Act 3 (3.20s–5.05s): 沿「闪烁之光」细剑刃身滑过的璀璨剑光
      if (t >= 3.20 && t <= 5.05) {
        const fp = clamp((t - 3.20) / 1.85);
        const fg = Math.sin(fp * Math.PI);
        const nx = 0.580 + fp * 0.215;
        const ny = 0.355 + fp * 0.525;
        const [sx, sy] = this.imgToScreen(nx, ny, px, py);
        this.drawStarFlare(sx, sy, Math.min(this.w, this.h) * 0.20, fg * 0.92, fg * 0.28, fp * 0.25);
      }

      // 6. Act 3 (4.05s–5.25s): 亚丝娜明眸高光闪耀
      if (t >= 4.05 && t <= 5.25) {
        const eg = Math.sin(clamp((t - 4.05) / 1.2) * Math.PI);
        const [ex, ey] = this.imgToScreen(0.752, 0.124, px, py);
        this.drawStarFlare(ex, ey, Math.min(this.w, this.h) * 0.16, eg * 0.78, eg * 0.18);
      }

      // 7. Act 4 (5.55s–7.20s): 细剑剑锷四角星芒大爆发 + 横向变形光束
      if (t >= 5.55 && t <= 7.20) {
        const bp = clamp((t - 5.55) / 1.65);
        const burst = smooth(0.0, 0.24, bp) * Math.pow(1 - smooth(0.22, 1.0, bp), 1.15);
        const [bx, by] = this.imgToScreen(0.628, 0.452, px, py);
        const [ex, ey] = this.imgToScreen(0.752, 0.124, px, py);
        this.drawStarFlare(bx, by, Math.min(this.w, this.h) * 0.56, burst * 1.18, burst * 0.95, bp * 0.12);
        this.drawStarFlare(ex, ey, Math.min(this.w, this.h) * 0.24, burst * 0.85, 0);
      }

      // 8. 终章上升消散星尘
      this.drawOutroDispersion(t, px, py);

      // 9. 觉醒期剑锷微呼吸星辉
      const loopIn = smooth(4.6, 5.6, t);
      if (loopIn > 0.01 && flareKeep > 0.01) {
        const pulse = 0.55 + 0.45 * Math.sin(t * 2.2);
        const [bx, by] = this.imgToScreen(0.628, 0.452, px, py);
        this.drawStarFlare(
          bx,
          by,
          Math.min(this.w, this.h) * 0.25,
          loopIn * (0.24 + 0.14 * pulse) * flareKeep,
          loopIn * 0.08 * pulse * flareKeep,
          Math.sin(t * 0.5) * 0.04
        );
      }
    }
  }

  function safeGetStorage(k) {
    try {
      return localStorage.getItem(k);
    } catch (e) {
      return null;
    }
  }

  function safeSetStorage(k, v) {
    try {
      localStorage.setItem(k, v);
    } catch (e) {}
  }

  function isBootAutoEnabled() {
    return safeGetStorage(BOOT_AUTO_KEY) !== "0";
  }

  function setBootAutoEnabled(val) {
    safeSetStorage(BOOT_AUTO_KEY, val ? "1" : "0");
    document.dispatchEvent(new CustomEvent("columnmath:boot-pref-changed", { detail: { enabled: Boolean(val) } }));
  }

  let _bootPlaying = false;

  function revealWorkbenchBackground() {
    document.documentElement.classList.remove("boot-playing");
    const wpImg = document.getElementById("wallpaperImg");
    if (wpImg && !wpImg.getAttribute("src") && wpImg.dataset && wpImg.dataset.src) {
      wpImg.src = wpImg.dataset.src;
    }
  }

  function initBootOverlay(forceReplay = false) {
    const overlay = document.getElementById("bootOverlay");
    if (!overlay) return;

    const params = new URLSearchParams(window.location.search);
    const isForcedReplay = forceReplay === true;
    const forceBoot = isForcedReplay || params.get("boot") === "1" || params.has("t");
    const noBoot = !isForcedReplay && params.get("noboot") === "1";
    const pinnedSec = params.has("t") ? parseFloat(params.get("t")) : null;

    if (noBoot || (!forceBoot && !isBootAutoEnabled())) {
      _bootPlaying = false;
      revealWorkbenchBackground();
      overlay.classList.add("is-hidden");
      overlay.setAttribute("aria-hidden", "true");
      window.ColumnMathBoot = {
        replay: () => initBootOverlay(true),
        skip: () => {},
        isPlaying: () => false,
        isAutoEnabled: isBootAutoEnabled,
        setAutoEnabled: setBootAutoEnabled
      };
      return;
    }

    const cam = document.getElementById("bootCam");
    const imgLine = document.getElementById("bootImgLine");
    const imgNeon = document.getElementById("bootImgNeon");
    const imgNight = document.getElementById("bootImgNight");
    const irisCanvas = document.getElementById("bootIris");
    const irisCtx = irisCanvas ? irisCanvas.getContext("2d") : null;
    const fxCanvas = document.getElementById("bootFx");
    const cutin = document.getElementById("bootCutin");
    const subtitle = document.getElementById("bootSubtitle");
    const tele = document.getElementById("bootTelemetry");
    const paperVeil = document.getElementById("bootPaperVeil");
    const btnSfx = document.getElementById("bootBtnSfx");
    const btnSkip = document.getElementById("bootBtnSkip");

    let fx = new BootFX(fxCanvas);
    const sfx = new BootAudio();

    let rafId = 0;
    let playSeq = 0;
    let startTime = performance.now();
    let active = true;
    _bootPlaying = true;
    let skipping = false;
    let skipStart = 0;
    let mx = 0;
    let my = 0;
    let smx = 0;
    let smy = 0;
    let lastIrisPct = -1;

    const sizeIrisCanvas = () => {
      if (!irisCanvas) return;
      const cw = Math.max(320, Math.round((window.innerWidth || 1280) * 0.5));
      const ch = Math.max(180, Math.round((window.innerHeight || 720) * 0.5));
      if (irisCanvas.width !== cw) irisCanvas.width = cw;
      if (irisCanvas.height !== ch) irisCanvas.height = ch;
    };

    const drawIris = (rPct) => {
      if (!irisCanvas || !irisCtx) return;
      if (rPct >= 132) {
        if (irisCanvas.style.display !== "none") {
          irisCtx.clearRect(0, 0, irisCanvas.width, irisCanvas.height);
          irisCanvas.style.display = "none";
        }
        return;
      }
      if (irisCanvas.style.display === "none") {
        irisCanvas.style.display = "";
      }
      if (Math.abs(rPct - lastIrisPct) < 0.15) return;
      lastIrisPct = rPct;
      const iw = irisCanvas.width;
      const ih = irisCanvas.height;
      const cx = iw * 0.75;
      const cy = ih * 0.15;
      const maxR = Math.hypot(iw * 0.75, ih * 0.85);
      const rInner = Math.max(0, (rPct - 14) / 100) * maxR;
      const rOuter = Math.max(1, (rPct / 100) * maxR);
      const grad = irisCtx.createRadialGradient(cx, cy, rInner, cx, cy, rOuter);
      grad.addColorStop(0, "rgba(4,7,14,0)");
      grad.addColorStop(1, "#04070e");
      irisCtx.clearRect(0, 0, iw, ih);
      irisCtx.fillStyle = grad;
      irisCtx.fillRect(0, 0, iw, ih);
    };

    const ensureBootImages = () => {
      [imgLine, imgNeon, imgNight].forEach((im) => {
        if (im && !im.getAttribute("src") && im.dataset && im.dataset.src) {
          im.src = im.dataset.src;
        }
      });
    };

    const predecodeBootImages = (maxWaitMs = 280) => {
      const decodes = [imgLine, imgNeon, imgNight].map((im) => {
        if (!im || typeof im.decode !== "function") return Promise.resolve();
        return im.decode().catch(() => {});
      });
      return Promise.race([
        Promise.all(decodes),
        new Promise((resolve) => setTimeout(resolve, maxWaitMs))
      ]);
    };

    const syncSfxButton = () => {
      if (btnSfx) {
        btnSfx.textContent = sfx.enabled ? "SFX ON" : "SFX OFF";
      }
    };

    const syncThemeVeil = () => {
      if (!paperVeil) return;
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      paperVeil.classList.toggle("is-dark", isDark);
    };

    const finishBoot = () => {
      if (!active) return;
      active = false;
      _bootPlaying = false;
      playSeq++;
      if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = 0;
      }
      sfx.release();
      if (fx) fx.destroy();
      if (fxCanvas && fxCanvas.width) {
        fxCanvas.width = 0;
        fxCanvas.height = 0;
      }
      if (irisCanvas && irisCanvas.width) {
        irisCanvas.width = 0;
        irisCanvas.height = 0;
      }
      revealWorkbenchBackground();
      overlay.classList.add("is-hidden");
      overlay.classList.remove("is-active", "is-dissolving");
      overlay.setAttribute("aria-hidden", "true");
      if (window.ColumnMathPortal && typeof window.ColumnMathPortal.openOnBoot === "function") {
        window.ColumnMathPortal.openOnBoot({ startAudio: true });
      }
      window.dispatchEvent(new CustomEvent("columnmath:boot-done"));
    };

    const triggerSkip = () => {
      if (!active || skipping) return;
      skipping = true;
      skipStart = performance.now();
      revealWorkbenchBackground();
      overlay.classList.add("is-dissolving");
      sfx.fadeOutAndStop();
      if (window.ColumnMathPortal && typeof window.ColumnMathPortal.openOnBoot === "function") {
        window.ColumnMathPortal.openOnBoot({ muteAudio: true });
      }
    };

    const applyFrame = (t) => {
      const outroCurve = smoother(5.90, INTRO_DURATION, t);

      const pxActive = smooth(1.8, 4.5, t);
      smx += (mx * pxActive - smx) * 0.08;
      smy += (my * pxActive - smy) * 0.08;

      const breathScale =
        1.0 +
        0.010 * Math.sin(t * 0.85) * smooth(1.2, 3.8, t) +
        0.022 * (1 - smooth(0.0, 5.4, t)) +
        0.038 * outroCurve;
      const dx = -smx * 10 + Math.sin(t * 0.65) * 2.8 * smooth(1.6, 4.0, t);
      const dy = -smy * 7 + Math.cos(t * 0.55) * 2.0 * smooth(1.6, 4.0, t);

      if (cam) {
        cam.style.transform = `translate3d(${dx.toFixed(2)}px,${dy.toFixed(2)}px,0) scale(${breathScale.toFixed(4)})`;
      }

      // 径向扩展遮罩（改由半分辨率 2D Canvas 遮罩实现，消除每帧 CSS mask-image 软光栅重绘）
      const rPct = 14 + smooth(0.0, 1.35, t) * 22 + smooth(1.35, 3.10, t) * 98;
      drawIris(rPct);

      const opLine = smooth(0.06, 0.72, t) * (1 - smooth(2.2, 3.6, t));
      if (imgLine) {
        imgLine.style.opacity = opLine.toFixed(3);
      }

      const opNeon = smooth(1.35, 2.70, t) * (1 - smooth(3.35, 4.45, t));
      if (imgNeon) {
        imgNeon.style.opacity = opNeon.toFixed(3);
      }

      const opNight = smooth(3.05, 4.05, t);
      if (imgNight) {
        imgNight.style.opacity = opNight.toFixed(3);
      }

      if (t >= 5.75) {
        revealWorkbenchBackground();
      }

      // 左侧系统遥测小字
      if (tele) {
        const teleOp = smooth(0.25, 0.95, t) * (1 - smooth(5.55, 6.20, t));
        tele.style.opacity = teleOp.toFixed(3);
        if (t < 1.6) {
          tele.textContent = "COLUMN MATH // INITIALIZING";
        } else if (t < 3.2) {
          tele.textContent = "COLUMN MATH // LOADING";
        } else {
          tele.textContent = "LAMBENT LIGHT // READY";
        }
      }

      // 左侧 HSR / SAO 风格斜切横幅铭牌
      if (cutin) {
        const cIn = smoother(3.25, 3.95, t);
        const cOut = 1 - smoother(5.55, 6.25, t);
        const cOp = cIn * cOut;
        cutin.style.opacity = cOp.toFixed(3);
        const slideX = (1 - cIn) * -28 - (1 - cOut) * 16;
        cutin.style.transform = `translate3d(${slideX.toFixed(1)}px, -50%, 0)`;
      }

      // 双语衬线座右铭字幕
      if (subtitle) {
        const sIn = smooth(3.55, 4.10, t);
        const sOut = 1 - smoother(5.55, 6.20, t);
        const sOp = sIn * sOut;
        subtitle.style.opacity = sOp.toFixed(3);
        subtitle.style.transform = `translate3d(0, ${((1 - sIn) * 8).toFixed(1)}px, 0)`;
      }

      // 终章暖白纸张渐亮，提前铺开底层 SAO 菜单后再整体淡出，杜绝露底正文闪烁（静音铺开，待完全结束后再启过场音频）
      if (t >= 6.45 && window.ColumnMathPortal && typeof window.ColumnMathPortal.openOnBoot === "function") {
        window.ColumnMathPortal.openOnBoot({ muteAudio: true });
      }
      if (paperVeil) {
        const bloomOp = smoother(5.85, 6.85, t);
        paperVeil.style.opacity = bloomOp.toFixed(3);
      }

      const overlayFade = 1 - smoother(6.55, INTRO_DURATION, t);
      overlay.style.opacity = overlayFade.toFixed(3);

      fx.render(t, smx, smy, outroCurve);
      sfx.cue(t);

      if (t >= INTRO_DURATION) {
        finishBoot();
      }
    };

    const startPlayback = () => {
      ensureBootImages();
      sizeIrisCanvas();
      lastIrisPct = -1;
      if (fx) fx.destroy();
      fx = new BootFX(fxCanvas);
      active = true;
      _bootPlaying = true;
      skipping = false;
      const mySeq = ++playSeq;
      startTime = performance.now();
      syncThemeVeil();
      syncSfxButton();
      document.documentElement.classList.add("boot-playing");
      overlay.classList.remove("is-hidden", "is-dissolving");
      overlay.classList.add("is-active");
      overlay.setAttribute("aria-hidden", "false");
      overlay.style.opacity = "1";
      if (paperVeil) paperVeil.style.opacity = "0";
      sfx.reset();

      const tick = (now) => {
        if (!active || mySeq !== playSeq) return;
        if (skipping) {
          const el = (now - skipStart) / 420;
          const p = clamp(el);
          const ease = p * p * (3 - 2 * p);
          overlay.style.opacity = (1 - ease).toFixed(3);
          if (paperVeil) paperVeil.style.opacity = Math.min(1, ease * 1.2).toFixed(3);
          if (p >= 1) {
            finishBoot();
            return;
          }
          rafId = requestAnimationFrame(tick);
          return;
        }
        const t = pinnedSec !== null && !Number.isNaN(pinnedSec) ? pinnedSec : (now - startTime) / 1000;
        applyFrame(t);
        if (active) {
          rafId = requestAnimationFrame(tick);
        }
      };

      if (rafId) cancelAnimationFrame(rafId);
      predecodeBootImages(280).then(() => {
        if (!active || mySeq !== playSeq) return;
        if (!skipping) startTime = performance.now();
        applyFrame(pinnedSec !== null && !Number.isNaN(pinnedSec) ? pinnedSec : 0);
        rafId = requestAnimationFrame(tick);
      });
    };

    // 交互绑定（仅绑定一次）
    if (!overlay.dataset.bound) {
      overlay.dataset.bound = "1";

      window.addEventListener("pointermove", (e) => {
        if (!active) return;
        mx = (e.clientX / Math.max(1, window.innerWidth) - 0.5) * 2;
        my = (e.clientY / Math.max(1, window.innerHeight) - 0.5) * 2;
      });

      window.addEventListener("keydown", (e) => {
        if (!active) return;
        if (e.key === "Escape" || e.key === " " || e.key === "Enter") {
          e.preventDefault();
          triggerSkip();
        }
      });

      overlay.addEventListener("click", (e) => {
        if (!active) return;
        if (e.target.closest("#bootControls")) return;
        if (sfx.blocked) {
          const curT = (performance.now() - startTime) / 1000;
          sfx.unlock(curT);
          return;
        }
        triggerSkip();
      });

      if (btnSfx) {
        btnSfx.addEventListener("click", (e) => {
          e.stopPropagation();
          const curT = (performance.now() - startTime) / 1000;
          sfx.toggle(curT);
          syncSfxButton();
        });
      }

      if (btnSkip) {
        btnSkip.addEventListener("click", (e) => {
          e.stopPropagation();
          triggerSkip();
        });
      }
    }

    window.ColumnMathBoot = {
      replay: startPlayback,
      skip: triggerSkip,
      isPlaying: () => _bootPlaying,
      isAutoEnabled: isBootAutoEnabled,
      setAutoEnabled: setBootAutoEnabled
    };

    startPlayback();
  }

  window.ColumnMathBoot = {
    replay: function () {
      const overlay = document.getElementById("bootOverlay");
      if (overlay) {
        overlay.classList.remove("is-hidden");
      }
      initBootOverlay(true);
    },
    skip: function () {},
    isPlaying: () => _bootPlaying,
    isAutoEnabled: isBootAutoEnabled,
    setAutoEnabled: setBootAutoEnabled
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initBootOverlay(false));
  } else {
    initBootOverlay(false);
  }
})();
