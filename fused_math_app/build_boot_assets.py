# -*- coding: utf-8 -*-
"""
build_boot_assets.py — 从 wallpaper_234.jpg 生成 Column math 开机动画专用三层视觉资产：
  1. assets/boot/boot_line.webp   — 纯黑底冰青翡翠荧光线稿层
  2. assets/boot/boot_neon.webp   — 纯黑底电光霓虹轮廓充能层
  3. assets/boot/boot_night.webp  — 深空星穹夜间觉醒彩绘层（无白边抠图融合）
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

APP_DIR = Path(__file__).resolve().parent
SRC_IMG = APP_DIR / "assets" / "wallpaper_234.jpg"
OUT_DIR = APP_DIR / "assets" / "boot"
TARGET_W, TARGET_H = 1920, 1200


def gaussian_blur_np(arr: np.ndarray, radius: float) -> np.ndarray:
    """使用 PIL GaussianBlur 对 float32 [0..1] 单通道或多通道数组做高质量高斯模糊。"""
    if radius <= 0.1:
        return arr
    if arr.ndim == 2:
        u8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
        im = Image.fromarray(u8, mode="L").filter(ImageFilter.GaussianBlur(radius=radius))
        return np.asarray(im, dtype=np.float32) / 255.0
    u8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    im = Image.fromarray(u8, mode="RGB").filter(ImageFilter.GaussianBlur(radius=radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def scharr_mag(ch: np.ndarray) -> np.ndarray:
    """向量化 3x3 Scharr 边缘梯度幅值。"""
    p = np.pad(ch, 1, mode="edge")
    gx = (
        3.0 * (p[:-2, 2:] - p[:-2, :-2])
        + 10.0 * (p[1:-1, 2:] - p[1:-1, :-2])
        + 3.0 * (p[2:, 2:] - p[2:, :-2])
    ) / 32.0
    gy = (
        3.0 * (p[2:, :-2] - p[:-2, :-2])
        + 10.0 * (p[2:, 1:-1] - p[:-2, 1:-1])
        + 3.0 * (p[2:, 2:] - p[:-2, 2:])
    ) / 32.0
    return np.hypot(gx, gy)


def build_exterior_white_mask(rgb: np.ndarray) -> np.ndarray:
    """
    从四边纯白边界做 BFS 连通域泛洪，精准抠出外部纯白底，
    同时完全保护人物内部的白色骑士服、裙摆与高光皮肤。
    返回 subject_alpha ∈ [0, 1]（1 = 主体与翡翠粒子，0 = 纯白背景）。
    """
    h, w, _ = rgb.shape
    cmin = rgb.min(axis=-1)
    cmax = rgb.max(axis=-1)
    sat = cmax - cmin

    # 外部纯白或极浅近白背景判定（仅外部连通域泛洪，绝不误伤白色骑士服与高光）
    is_white_bg = (cmin >= 0.935) & (sat <= 0.055)

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    # 从四条外边框播种
    for x in range(w):
        if is_white_bg[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_white_bg[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_white_bg[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_white_bg[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    # 精确补充发丝、臂弯、裙摆与腿间被闭合线条隔开的纯白镂空背景种子点
    interior_gap_seeds = [
        (0.700, 0.310),
        (0.656, 0.386),
        (0.680, 0.477),
        (0.650, 0.626),
        (0.832, 0.519),
        (0.853, 0.559),
        (0.910, 0.561),
        (0.904, 0.658),
        (0.781, 0.922),
        (0.972, 0.481),
        (0.987, 0.709),
    ]
    for nx_s, ny_s in interior_gap_seeds:
        sx, sy = int(nx_s * w), int(ny_s * h)
        if 0 <= sx < w and 0 <= sy < h and is_white_bg[sy, sx] and not visited[sy, sx]:
            visited[sy, sx] = True
            q.append((sy, sx))

    while q:
        y, x = q.popleft()
        if y > 0 and is_white_bg[y - 1, x] and not visited[y - 1, x]:
            visited[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and is_white_bg[y + 1, x] and not visited[y + 1, x]:
            visited[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and is_white_bg[y, x - 1] and not visited[y, x - 1]:
            visited[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and is_white_bg[y, x + 1] and not visited[y, x + 1]:
            visited[y, x + 1] = True
            q.append((y, x + 1))

    bg_hard = visited

    # 清除右下角原始小字版权水印区（仅作用于暗色开机舞台层，原壁纸不动）
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / w, yy / h
    wm_zone = (nx > 0.55) & (nx < 0.695) & (ny > 0.942)
    bg_hard = bg_hard | wm_zone

    subj_hard = (~bg_hard).astype(np.float32)

    # 在白底接壤过渡带做柔和抗锯齿融合
    soft_alpha = gaussian_blur_np(subj_hard, 1.4)
    fg_core = np.clip((subj_hard - 0.5) * 2.0, 0.0, 1.0)
    alpha = np.maximum(fg_core * 0.98, soft_alpha)
    # 彻底压零纯白左半区
    alpha[nx < 0.545] = 0.0
    return np.clip(alpha, 0.0, 1.0)


def build_night_backdrop(w: int, h: int) -> np.ndarray:
    """生成带有微弱几何极光与星点的深空午夜背景。"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / w, yy / h

    # 极深蓝黑渐变 + 右侧轻微翡翠极光氛围光晕（衬托亚丝娜与绿色 SAO 碎片）
    d_aura = np.hypot((nx - 0.75) * 1.15, (ny - 0.40) * 1.05)
    aura = np.exp(-(d_aura ** 2) / 0.24)

    d_blade = np.hypot((nx - 0.65) * 1.3, (ny - 0.58) * 1.1)
    blade_aura = np.exp(-(d_blade ** 2) / 0.14)

    bg_r = 0.018 + 0.024 * aura + 0.010 * blade_aura
    bg_g = 0.026 + 0.072 * aura + 0.036 * blade_aura
    bg_b = 0.048 + 0.078 * aura + 0.044 * blade_aura
    bg = np.stack([bg_r, bg_g, bg_b], axis=-1)

    # 确定性随机微星点
    rng = np.random.default_rng(20261130)
    stars = np.zeros((h, w), dtype=np.float32)
    num_stars = 220
    sx = rng.integers(0, w, size=num_stars)
    sy = rng.integers(0, h, size=num_stars)
    sb = rng.uniform(0.25, 0.95, size=num_stars)
    for x0, y0, b0 in zip(sx, sy, sb):
        stars[y0, x0] = b0
    stars_glow = gaussian_blur_np(stars, 1.4)
    star_rgb = np.stack([stars * 0.85 + stars_glow * 0.5, stars * 0.98 + stars_glow * 0.8, stars * 1.0 + stars_glow * 0.9], axis=-1)
    return np.clip(bg + star_rgb * 0.65, 0.0, 1.0)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    im = Image.open(SRC_IMG).convert("RGB").resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, dtype=np.float32) / 255.0

    alpha = build_exterior_white_mask(rgb)
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # 去白边色彩反演：对于过渡带像素，减去白底散射
    edge_band = (alpha > 0.03) & (alpha < 0.97)
    fg_dehalo = rgb.copy()
    a_safe = np.maximum(alpha[..., None], 0.18)
    unmix = np.clip((rgb - (1.0 - alpha[..., None])) / a_safe, 0.0, 1.0)
    fg_dehalo[edge_band] = unmix[edge_band]

    # 1) 提取高锐度线稿 + 山谷暗线
    grad = np.maximum(scharr_mag(lum), 0.72 * scharr_mag(rgb[..., 1]))
    valley = np.clip(gaussian_blur_np(lum, 1.8) - lum, 0.0, 1.0)
    lines = np.clip(grad * 3.1 + valley * 5.2, 0.0, 1.0) * alpha
    lines = np.clip((lines - 0.11) / 0.76, 0.0, 1.0) ** 0.82

    line_glow = gaussian_blur_np(lines, 2.6)
    line_halo = gaussian_blur_np(lines, 8.0)

    # 荧光线稿层（黑底 + 冰白芯线 + 翡翠青光晕）
    core_col = np.array([0.94, 1.00, 0.98], dtype=np.float32)
    mint_col = np.array([0.36, 0.96, 0.78], dtype=np.float32)
    line_rgb = (
        core_col * (lines[..., None] * 1.15)
        + mint_col * (line_glow[..., None] * 0.75 + line_halo[..., None] * 0.35)
    )
    line_u8 = np.clip(line_rgb * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(line_u8, mode="RGB").save(OUT_DIR / "boot_line.webp", "WEBP", quality=92, method=6)

    # 2) 电光霓虹充能层（黑底 + 幽深蓝翠暗调主体 + 强电光霓虹描边，还原 02_neon 质感）
    rim_blur = gaussian_blur_np(lines, 7.0)
    emerald_boost = np.clip((rgb[..., 1] - rgb[..., 0]) * 2.0, 0.0, 1.0)
    crimson_boost = np.clip((rgb[..., 0] - rgb[..., 2]) * 1.6, 0.0, 1.0)

    # 将白衣高光压暗为幽深暗青紫调，让亮线和边缘辉光如霓虹般浮现
    dark_tone = np.power(np.clip(fg_dehalo, 0.0, 1.0), 1.75) * 0.42
    neon_r = np.clip(dark_tone[..., 0] * 0.85 + rim_blur * 0.36 + lines * 0.72 + crimson_boost * 0.48, 0.0, 1.0)
    neon_g = np.clip(dark_tone[..., 1] * 1.05 + rim_blur * 0.92 + lines * 0.94 + emerald_boost * 0.58, 0.0, 1.0)
    neon_b = np.clip(dark_tone[..., 2] * 1.28 + rim_blur * 0.84 + lines * 0.88 + emerald_boost * 0.28, 0.0, 1.0)
    neon_rgb = np.stack([neon_r, neon_g, neon_b], axis=-1) * alpha[..., None]
    neon_u8 = np.clip(neon_rgb * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(neon_u8, mode="RGB").save(OUT_DIR / "boot_neon.webp", "WEBP", quality=92, method=6)

    # 3) 深空星穹夜间觉醒彩绘层（全彩去白底亚丝娜 + 翡翠边光 + 深空底）
    night_bg = build_night_backdrop(TARGET_W, TARGET_H)
    # 在边缘叠加一层极细的翡翠月光边光，使主体自然融入夜间星穹
    outer_rim = np.clip(gaussian_blur_np(alpha, 5.0) - alpha, 0.0, 1.0)
    rim_rgb = np.stack([outer_rim * 0.32, outer_rim * 0.92, outer_rim * 0.74], axis=-1) * 0.65

    # 对夜间场景的主体略降极白反光并提升对比，防止在黑底上过曝
    fg_night = np.clip(fg_dehalo * 0.95, 0.0, 1.0)
    night_comp = fg_night * alpha[..., None] + night_bg * (1.0 - alpha[..., None]) + rim_rgb
    night_u8 = np.clip(night_comp * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(night_u8, mode="RGB").save(OUT_DIR / "boot_night.webp", "WEBP", quality=93, method=6)

    print("Generated boot layers in:", OUT_DIR)


if __name__ == "__main__":
    main()
