# -*- coding: utf-8 -*-
"""
build_boot_audio.py — 合成 Column math 开机动画专属《刀剑神域》亚丝娜（CV：户松遥）音轨：
  - 0.05s: 虚空线描低音铺底 + 晶体泛音
  - 1.65s: 亚丝娜「準備はいい？」（霓虹充能阶段）
  - 3.45s: 细剑剑锋流光掠过 + 亚丝娜「あなたなら大丈夫！」（闪光觉醒阶段）
  - 5.60s: 四角星芒爆发和弦渐隐收尾至 7.40s
"""
from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

APP_DIR = Path(__file__).resolve().parent
OUT_MP3 = APP_DIR / "assets" / "boot" / "asuna_boot.mp3"
DEFAULT_CLIPS_DIR = Path(
    os.environ.get("COLUMN_MATH_CLIPS_DIR") or (APP_DIR / "assets" / "boot" / "_voice_clips")
)

SR = 44100
TOTAL_SEC = 7.40


def load_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() == SR
        raw = wf.readframes(wf.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    # 柔和头尾包络防咔嗒声
    fade = min(int(0.025 * SR), len(x) // 4)
    if fade > 0:
        x[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        x[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return x


def add_tone(buf: np.ndarray, t0: float, dur: float, freq: float, gain: float, pan: float = 0.0, overtone: float = 0.25) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(len(buf) - i0, int(dur * SR))
    if n <= 0:
        return
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(1.0, t / min(0.18, dur * 0.28)) * np.exp(-t / max(0.25, dur * 0.42))
    # 末段平滑归零
    tail = min(int(0.15 * SR), n // 3)
    if tail > 0:
        env[-tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)
    sig = (np.sin(2.0 * np.pi * freq * t) + overtone * np.sin(2.0 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.2)) * env * gain
    l_g = np.sqrt(0.5 * (1.0 - pan))
    r_g = np.sqrt(0.5 * (1.0 + pan))
    buf[i0 : i0 + n, 0] += sig * l_g
    buf[i0 : i0 + n, 1] += sig * r_g


def add_shimmer_whoosh(buf: np.ndarray, t0: float, dur: float, gain: float) -> None:
    i0 = max(0, int(t0 * SR))
    n = min(len(buf) - i0, int(dur * SR))
    if n <= 0:
        return
    rng = np.random.default_rng(20261130)
    noise = rng.normal(0.0, 1.0, n).astype(np.float32)
    # 简易高通 + 扫频泛音晶体质感
    hp = np.diff(noise, prepend=0.0)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.sin(np.pi * t / dur) ** 1.6
    # 叠加细剑滑音正弦
    glide = np.sin(2.0 * np.pi * np.cumsum(780.0 + 1850.0 * (t / dur)) / SR) * 0.35
    sig = (hp * 0.22 + glide) * env * gain
    buf[i0 : i0 + n, 0] += sig * 0.92
    buf[i0 : i0 + n, 1] += sig * 1.0


def apply_stereo_reverb(mono: np.ndarray) -> np.ndarray:
    """为干声人声叠加细腻空间混响，使人声融入星穹开屏舞台。"""
    n = len(mono) + int(0.9 * SR)
    out = np.zeros((n, 2), dtype=np.float32)
    out[: len(mono), 0] = mono
    out[: len(mono), 1] = mono
    taps = [
        (0.031, 0.16, 0.08),
        (0.053, 0.09, 0.14),
        (0.089, 0.10, 0.06),
        (0.142, 0.05, 0.08),
        (0.215, 0.04, 0.03),
    ]
    for d_sec, g_l, g_r in taps:
        d = int(d_sec * SR)
        out[d : d + len(mono), 0] += mono * g_l
        out[d : d + len(mono), 1] += mono * g_r
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="合成开机动画配音音轨（仓库已内置成品 assets/boot/asuna_boot.mp3）")
    parser.add_argument("--clips-dir", type=Path, default=DEFAULT_CLIPS_DIR, help="干声 WAV 片段所在目录")
    args = parser.parse_args()
    clips_dir = args.clips_dir
    if not clips_dir.is_dir():
        raise FileNotFoundError(
            f"未找到干声片段目录：{clips_dir}\n"
            "请通过 --clips-dir 或环境变量 COLUMN_MATH_CLIPS_DIR 指定包含人声 WAV 片段的目录（仓库已直接内置成品 assets/boot/asuna_boot.mp3）。"
        )

    n_total = int(TOTAL_SEC * SR)
    score = np.zeros((n_total, 2), dtype=np.float32)
    voice_stereo = np.zeros((n_total, 2), dtype=np.float32)

    # 1) 轻柔背景晶体音景（烘托气氛但不抢人声）
    add_tone(score, 0.05, 2.8, 146.83, 0.13, pan=-0.12, overtone=0.15)  # D3
    add_tone(score, 0.12, 2.6, 220.00, 0.08, pan=0.14, overtone=0.12)   # A3
    add_tone(score, 0.28, 2.2, 329.63, 0.05, pan=-0.05, overtone=0.10)  # E4

    # 霓虹充能泛音琶音
    add_tone(score, 1.35, 1.1, 587.33, 0.06, pan=-0.22, overtone=0.20)  # D5
    add_tone(score, 1.50, 1.2, 739.99, 0.06, pan=0.22, overtone=0.20)   # F#5

    # 细剑剑锋流光
    add_shimmer_whoosh(score, 3.15, 1.15, 0.14)
    add_tone(score, 3.22, 1.6, 880.00, 0.06, pan=0.18, overtone=0.15)   # A5

    # 星芒爆发终章和弦（D major 9）
    add_shimmer_whoosh(score, 5.55, 1.05, 0.17)
    add_tone(score, 5.58, 1.8, 293.66, 0.12, pan=-0.10, overtone=0.15)  # D4
    add_tone(score, 5.62, 1.75, 440.00, 0.09, pan=0.12, overtone=0.15)  # A4
    add_tone(score, 5.66, 1.7, 659.25, 0.07, pan=-0.18, overtone=0.12)  # E5
    add_tone(score, 5.70, 1.6, 1174.66, 0.04, pan=0.20, overtone=0.05)  # D6

    # 2) 亚丝娜干声人声（标准化响度 + 柔和空间混响）
    v1 = load_wav_mono(clips_dir / "encourage_07_76.84_77.82.wav")  # 準備はいい？
    v2 = load_wav_mono(clips_dir / "encourage_10_80.37_81.55.wav")  # あなたなら大丈夫！

    for v, t_start in [(v1, 1.68), (v2, 3.55)]:
        pk = max(float(np.abs(v).max()), 1e-6)
        v_norm = (v / pk) * 0.72
        v_rev = apply_stereo_reverb(v_norm)
        i0 = int(t_start * SR)
        m = min(len(v_rev), n_total - i0)
        if m > 0:
            voice_stereo[i0 : i0 + m] += v_rev[:m]

    # 3) 侧链避让：人声出现时背景音垫自动退避
    voice_env = np.maximum(np.abs(voice_stereo[:, 0]), np.abs(voice_stereo[:, 1]))
    win = int(0.12 * SR)
    smooth_env = np.convolve(voice_env, np.ones(win, dtype=np.float32) / win, mode="same")
    duck = np.clip(1.0 - smooth_env * 2.4, 0.32, 1.0)[:, None]

    mix = score * duck + voice_stereo

    # 总体首尾淡入淡出
    fade_in = int(0.03 * SR)
    fade_out = int(0.45 * SR)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]

    # 软限幅防削波
    pk_mix = float(np.abs(mix).max())
    if pk_mix > 0.92:
        mix = mix * (0.92 / pk_mix)

    OUT_MP3.parent.mkdir(parents=True, exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_wav = Path(tmpdir) / "asuna_boot_mix.wav"
        pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())

        subprocess.run(
            [ff, "-y", "-i", str(tmp_wav), "-c:a", "libmp3lame", "-b:a", "128k", "-ar", str(SR), str(OUT_MP3)],
            check=True,
        )
    print("Built:", OUT_MP3, OUT_MP3.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
