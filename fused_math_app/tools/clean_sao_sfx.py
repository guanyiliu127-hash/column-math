# -*- coding: utf-8 -*-
"""
clean_sao_sfx.py — Column math SAO 菜单音效离线降噪与母带清理工具 (仅依赖标准库 wave + numpy)

处理管线（保留 SAO 原有水晶清脆音色，根治底噪与起止咔嗒爆音）：
  1. 去直流偏置 (DC offset removal)
  2. 温和频带清理 (FFT 平滑衰减 <120Hz 低频嗡声与 >14kHz 高频嘶声)
  3. 软膝 STFT Wiener 频谱降噪（时频双向平滑，避免金属电音感）
  4. 包络噪声门限与长尾修剪（衰减至峰值 -45 dB 以下持续 40ms 后平滑裁切）
  5. 首尾半余弦淡入淡出（开头 5ms 淡入、结尾 25ms 淡出，严格归零消除咔嗒声）
  6. 峰值归一化至 -3.0 dBFS (peak ≈ 0.708)，16-bit 44100Hz PCM 输出
"""

from __future__ import annotations

import math
import os
import wave
from pathlib import Path

import numpy as np

APP_DIR = Path(__file__).resolve().parent.parent
SAO_DIR = APP_DIR / "assets" / "sao"
TARGET_FILES = ("press.wav", "fadeIn.wav", "fadeOut.wav")
TARGET_SR = 44100


def read_wav_float(path: Path) -> tuple[np.ndarray, int, int]:
    with wave.open(str(path), "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)

    if sampwidth == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sampwidth == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sampwidth} bytes in {path.name}")

    data = data.reshape(-1, n_channels)
    return data, framerate, n_channels


def write_wav_16bit(path: Path, data: np.ndarray, framerate: int) -> None:
    clipped = np.clip(data, -1.0, 1.0)
    pcm = np.round(clipped * 32767.0).astype(np.int16)
    tmp_path = path.with_suffix(".wav.tmp")
    with wave.open(str(tmp_path), "wb") as wf:
        wf.setnchannels(pcm.shape[1])
        wf.setsampwidth(2)
        wf.setframerate(framerate)
        wf.writeframes(pcm.tobytes())
    os.replace(tmp_path, path)


def resample_linear(data: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or data.shape[0] == 0:
        return data
    n_src = data.shape[0]
    n_dst = max(1, int(round(n_src * dst_sr / src_sr)))
    t_src = np.linspace(0.0, 1.0, n_src, endpoint=False)
    t_dst = np.linspace(0.0, 1.0, n_dst, endpoint=False)
    out = np.empty((n_dst, data.shape[1]), dtype=np.float64)
    for ch in range(data.shape[1]):
        out[:, ch] = np.interp(t_dst, t_src, data[:, ch])
    return out


def compute_metrics(data: np.ndarray, sr: int) -> dict[str, float]:
    n = data.shape[0]
    duration = n / float(sr) if sr > 0 else 0.0
    abs_d = np.abs(data)
    peak = float(np.max(abs_d)) if n > 0 else 0.0
    clip = int(np.sum(abs_d >= 0.9999))
    rms = float(np.sqrt(np.mean(data * data))) if n > 0 else 0.0
    tail_len = max(1, min(n, int(sr * 0.05)))
    tail = data[-tail_len:]
    tail_rms = float(np.sqrt(np.mean(tail * tail))) if tail.size > 0 else 0.0
    start = float(np.max(np.abs(data[0]))) if n > 0 else 0.0
    end = float(np.max(np.abs(data[-1]))) if n > 0 else 0.0
    return {
        "duration": duration,
        "peak": peak,
        "clip": clip,
        "rms": rms,
        "tail_rms": tail_rms,
        "start": start,
        "end": end,
    }


def fft_band_clean(channel: np.ndarray, sr: int, hp_hz: float = 120.0, lp_hz: float = 14000.0) -> np.ndarray:
    n = channel.shape[0]
    if n < 16:
        return channel
    spec = np.fft.rfft(channel)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    mask = np.ones_like(freqs, dtype=np.float64)

    # Smooth cosine high-pass roll-off below hp_hz (transition 40Hz..120Hz)
    hp_lo = hp_hz * 0.35
    mask[freqs <= hp_lo] = 0.0
    hp_band = (freqs > hp_lo) & (freqs < hp_hz)
    mask[hp_band] = 0.5 * (1.0 - np.cos(math.pi * (freqs[hp_band] - hp_lo) / (hp_hz - hp_lo)))

    # Smooth cosine low-pass roll-off above lp_hz (transition 14kHz..18kHz)
    lp_hi = min(sr * 0.49, lp_hz + 4000.0)
    if lp_hi > lp_hz:
        lp_band = (freqs > lp_hz) & (freqs < lp_hi)
        mask[lp_band] *= 0.5 * (1.0 + np.cos(math.pi * (freqs[lp_band] - lp_hz) / (lp_hi - lp_hz)))
        mask[freqs >= lp_hi] = 0.0

    return np.fft.irfft(spec * mask, n=n)


def stft_wiener_denoise(
    channel: np.ndarray,
    n_fft: int = 1024,
    hop: int = 256,
    floor: float = 0.04,
    over_sub: float = 1.6,
) -> np.ndarray:
    n = channel.shape[0]
    if n < n_fft:
        return channel

    pad_len = n_fft
    padded = np.pad(channel, (pad_len, pad_len), mode="reflect")
    win = np.hanning(n_fft)
    n_frames = 1 + (padded.shape[0] - n_fft) // hop
    if n_frames <= 2:
        return channel

    # Frame matrix: (n_frames, n_fft)
    indices = np.arange(n_fft)[None, :] + (np.arange(n_frames) * hop)[:, None]
    frames = padded[indices] * win[None, :]
    stft = np.fft.rfft(frames, axis=1)
    psd = (np.abs(stft) ** 2)

    # Estimate broadband noise PSD from the quietest 25% of frames
    frame_energy = np.mean(psd, axis=1)
    k_quiet = max(2, int(round(n_frames * 0.25)))
    quiet_idx = np.argsort(frame_energy)[:k_quiet]
    noise_psd = np.median(psd[quiet_idx], axis=0, keepdims=True)

    # Soft-knee Wiener gain
    eps = 1e-12
    gain = np.maximum(floor, (psd - over_sub * noise_psd) / (psd + eps))

    # Gentle 3-frame temporal smoothing + 3-bin frequency smoothing
    if n_frames >= 3:
        g_pad_t = np.pad(gain, ((1, 1), (0, 0)), mode="edge")
        gain = 0.25 * g_pad_t[:-2] + 0.5 * g_pad_t[1:-1] + 0.25 * g_pad_t[2:]
    g_pad_f = np.pad(gain, ((0, 0), (1, 1)), mode="edge")
    gain = 0.2 * g_pad_f[:, :-2] + 0.6 * g_pad_f[:, 1:-1] + 0.2 * g_pad_f[:, 2:]
    gain = np.clip(gain, floor, 1.0)

    cleaned_frames = np.fft.irfft(stft * gain, n=n_fft, axis=1) * win[None, :]

    out = np.zeros(padded.shape[0], dtype=np.float64)
    win_norm = np.zeros(padded.shape[0], dtype=np.float64)
    win_sq = win * win
    for i in range(n_frames):
        s = i * hop
        out[s : s + n_fft] += cleaned_frames[i]
        win_norm[s : s + n_fft] += win_sq

    valid = win_norm > 1e-8
    out[valid] /= win_norm[valid]
    return out[pad_len : pad_len + n]


def trim_quiet_tail(data: np.ndarray, sr: int, threshold_db: float = -45.0, hold_ms: float = 40.0) -> np.ndarray:
    n = data.shape[0]
    if n < int(sr * 0.08):
        return data

    mono_sq = np.mean(data * data, axis=1)
    win_len = max(1, int(round(sr * 0.010)))  # 10ms RMS window
    kernel = np.ones(win_len, dtype=np.float64) / win_len
    env = np.sqrt(np.maximum(0.0, np.convolve(mono_sq, kernel, mode="same")))

    env_peak = float(np.max(env))
    if env_peak <= 1e-9:
        return data

    peak_idx = int(np.argmax(env))
    thresh = env_peak * (10.0 ** (threshold_db / 20.0))
    hold_samples = max(1, int(round(sr * hold_ms / 1000.0)))

    # Find first run after peak_idx where env < thresh continuously for hold_samples
    below = env[peak_idx:] < thresh
    run = 0
    cut_idx = n
    for offset, is_low in enumerate(below):
        if is_low:
            run += 1
            if run >= hold_samples:
                # Keep the hold tail + 10ms buffer for smooth fade-out
                cut_idx = min(n, peak_idx + offset + int(sr * 0.010))
                break
        else:
            run = 0

    # Ensure minimum sensible length (>= 60ms)
    cut_idx = max(min(n, int(sr * 0.060)), cut_idx)
    return data[:cut_idx]


def apply_soft_noise_gate(data: np.ndarray, sr: int, gate_db: float = -34.0, ratio: float = 4.0) -> np.ndarray:
    """Gentle downward expander below gate_db relative to peak envelope to suppress residual hiss."""
    n = data.shape[0]
    if n < 32:
        return data
    mono_sq = np.mean(data * data, axis=1)
    win_len = max(1, int(round(sr * 0.012)))
    kernel = np.ones(win_len, dtype=np.float64) / win_len
    env = np.sqrt(np.maximum(0.0, np.convolve(mono_sq, kernel, mode="same")))
    env_peak = float(np.max(env))
    if env_peak <= 1e-9:
        return data
    thresh = env_peak * (10.0 ** (gate_db / 20.0))
    gain = np.ones(n, dtype=np.float64)
    below = env < thresh
    if np.any(below):
        rel = np.maximum(env[below] / (thresh + 1e-12), 1e-4)
        gain[below] = np.power(rel, ratio - 1.0)
    # Smooth gain curve (10ms) to avoid pumping
    sm_len = max(1, int(round(sr * 0.010)))
    sm_kernel = np.ones(sm_len, dtype=np.float64) / sm_len
    gain = np.convolve(gain, sm_kernel, mode="same")
    return data * gain[:, None]


def apply_cosine_fades(
    data: np.ndarray,
    sr: int,
    fade_in_ms: float = 5.0,
    fade_out_ms: float = 25.0,
    tail_pad_ms: float = 35.0,
) -> np.ndarray:
    out = data.copy()
    n = out.shape[0]
    if n < 4:
        return out

    fi = min(n // 4, max(2, int(round(sr * fade_in_ms / 1000.0))))
    fo = min(n // 2, max(2, int(round(sr * fade_out_ms / 1000.0))))

    t_in = np.linspace(0.0, math.pi, fi, endpoint=True)
    ramp_in = 0.5 * (1.0 - np.cos(t_in))
    out[:fi] *= ramp_in[:, None]

    # Squared half-cosine fade-out for silky decay into digital silence
    t_out = np.linspace(0.0, math.pi, fo, endpoint=True)
    ramp_out = (0.5 * (1.0 + np.cos(t_out))) ** 2.0
    out[-fo:] *= ramp_out[:, None]

    if tail_pad_ms > 0:
        pad_n = int(round(sr * tail_pad_ms / 1000.0))
        if pad_n > 0:
            out = np.vstack([out, np.zeros((pad_n, out.shape[1]), dtype=np.float64)])
    return out


def clean_audio(data: np.ndarray, sr: int) -> tuple[np.ndarray, int]:
    if sr != TARGET_SR:
        data = resample_linear(data, sr, TARGET_SR)
        sr = TARGET_SR

    # 1. DC offset removal
    x = data - np.mean(data, axis=0, keepdims=True)

    # 2. Gentle FFT band cleaning + 3. Soft-knee STFT Wiener denoise per channel
    for ch in range(x.shape[1]):
        c = fft_band_clean(x[:, ch], sr, hp_hz=120.0, lp_hz=14000.0)
        c = stft_wiener_denoise(c, n_fft=1024, hop=256, floor=0.04, over_sub=1.8)
        x[:, ch] = c

    # Re-remove tiny residual DC
    x -= np.mean(x, axis=0, keepdims=True)

    # 4. Soft downward expander + quiet tail trimming (-45 dB for 40ms)
    x = apply_soft_noise_gate(x, sr, gate_db=-32.0, ratio=4.0)
    x = trim_quiet_tail(x, sr, threshold_db=-45.0, hold_ms=40.0)

    # 5. Half-cosine fade-in (5ms) & smooth fade-out (45ms + 45ms clean digital tail)
    x = apply_cosine_fades(x, sr, fade_in_ms=5.0, fade_out_ms=45.0, tail_pad_ms=45.0)

    # 6. Normalize peak to -3.0 dBFS (~0.7079)
    peak = float(np.max(np.abs(x))) if x.size > 0 else 0.0
    target_peak = 10.0 ** (-3.0 / 20.0)
    if peak > 1e-9:
        x = x * (target_peak / peak)

    # Re-enforce exact zero at boundary samples after scaling
    x[0, :] = 0.0
    x[-1, :] = 0.0
    return x, sr


def main() -> int:
    print(f"{'File':<12} {'Stage':<7} {'Dur(s)':>7} {'Peak':>8} {'Clip':>5} {'RMS':>8} {'TailRMS':>9} {'Start':>8} {'End':>8}")
    print("-" * 82)
    all_ok = True

    for fname in TARGET_FILES:
        path = SAO_DIR / fname
        if not path.is_file():
            print(f"[SKIP] Missing {path}")
            all_ok = False
            continue

        raw_data, sr, _ = read_wav_float(path)
        before = compute_metrics(raw_data, sr)
        cleaned, out_sr = clean_audio(raw_data, sr)
        write_wav_16bit(path, cleaned, out_sr)

        # Re-read quantized 16-bit PCM to measure exact final file metrics
        final_data, final_sr, _ = read_wav_float(path)
        after = compute_metrics(final_data, final_sr)

        for stage, m in (("before", before), ("after", after)):
            print(
                f"{fname:<12} {stage:<7} {m['duration']:>7.3f} {m['peak']:>8.4f} {m['clip']:>5d} "
                f"{m['rms']:>8.4f} {m['tail_rms']:>9.5f} {m['start']:>8.5f} {m['end']:>8.5f}"
            )

        ok = (
            after["clip"] == 0
            and after["start"] <= 0.0005
            and after["end"] <= 0.0005
            and after["tail_rms"] <= 0.001
        )
        if not ok:
            print(f"[WARN] {fname} did not meet all acceptance thresholds!")
            all_ok = False

    print("-" * 82)
    print("RESULT:", "ALL_PASS" if all_ok else "NEEDS_TUNING")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
