# -*- coding: utf-8 -*-
r"""
enrich_math2_ssot.py — Math 2.0 / Math 3.0 知识工程融合升级脚本（零第三方依赖，幂等确定性）

执行内容：
1. [Math 3.0 符号归一] 按 spec_v3/notation_registry.json 将全库零歧义非标宏（\limsup/\liminf、
   \text{Ker/Im/Re/rank/tr/diag/span/sgn/lcm/grad/div/curl/rot}）安全归一为标准宏，并为条目挂载
   跨书记号提示 ID (`notation_ids`)。
2. [Math 2.0 原子图谱] 为全库 954 条知识节点构建严格无环有向依赖边 (`uses_ids`)、逻辑等价边 (`equiv_ids`)
   与反例精确证伪边 (`refutes: [{target_id, condition}]`)；并为全库 2,943 道题目 100% 补齐关联定理 (`related_knowledge_ids`)。
3. [Math 2.0 证法解耦] 在 100% 保留原 `secondary` 文本的前提下，将多证法/多解法条目解耦为结构化
   `proofs[]`（含证法短标签、关联定理 `uses_ids`、解题手法及可选 `proof_preamble`）。
"""

from __future__ import annotations

import collections
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
APP_DIR = TOOLS_DIR.parent
REPO_ROOT = APP_DIR.parent
KB_DIR = REPO_ROOT / "fused_knowledge_base"
REGISTRY_PATH = KB_DIR / "spec_v3" / "notation_registry.json"

# ============================================================================
# 1. 零歧义排版宏安全归一（Math 3.0 Notation Normalization）
# ============================================================================
_OP_MACRO_RE = re.compile(
    r"\\(?:text|mathrm)\{\s*(Ker|Im|Re|rank|tr|diag|span|sgn|lcm|grad|div|curl|rot)(\s*)\}"
)
_LIMSUP_RE = re.compile(r"\\limsup\b")
_LIMINF_RE = re.compile(r"\\liminf\b")


def normalize_latex_macros(text: str) -> tuple[str, int]:
    if not text:
        return text, 0
    changes = 0

    new_t, n1 = _LIMSUP_RE.subn(r"\\varlimsup", text)
    changes += n1
    new_t, n2 = _LIMINF_RE.subn(r"\\varliminf", new_t)
    changes += n2

    out_parts: list[str] = []
    last_idx = 0
    for m in _OP_MACRO_RE.finditer(new_t):
        out_parts.append(new_t[last_idx : m.start()])
        op_name = m.group(1)
        had_inner_space = bool(m.group(2))
        nxt_ch = new_t[m.end() : m.end() + 1]
        # 若原大括号内带尾空格（如 \text{grad }f）或紧接字母数字且无空白，补一个空格防止粘连
        need_space = (had_inner_space and nxt_ch and not nxt_ch.isspace()) or (
            nxt_ch and (nxt_ch.isalnum() or nxt_ch == "\\") and not nxt_ch.startswith("\\,")
        )
        if nxt_ch in ("(", "[", "{", "_", "^", ",", ".", ";", ":", "$", " ", "\n", "\r", "\t"):
            need_space = False
        if nxt_ch == "\\" and new_t[m.end() : m.end() + 2] in ("\\,", "\\;", "\\ ", "\\!", "\\left", "\\right"):
            need_space = False
        out_parts.append(f"\\operatorname{{{op_name}}}" + (" " if need_space else ""))
        last_idx = m.end()
        changes += 1
    out_parts.append(new_t[last_idx:])
    return "".join(out_parts), changes


# ============================================================================
# 2. 核心主线定理严格无环因果骨架（118 MA-CORE + 37 AA-CORE）与等价簇
# ============================================================================
EQUIV_GROUPS: list[list[str]] = [
    # 数分：实数完备性基本等价定理群
    [
        "MA-CORE-A1.1-01",
        "MA-CORE-1.2-02",
        "MA-CORE-2.3-01",
        "MA-CORE-7.1-01",
        "MA-CORE-7.1-03",
        "MA-CORE-7.1-02",
        "MA-CORE-2.3-03",
        "MA-CORE-2.3-04",
    ],
    # 数分：函数极限 ε-δ 与 Heine 归结原则、Cauchy 准则
    ["MA-CORE-3.1-01", "MA-CORE-3.3-01", "MA-CORE-3.3-03"],
    # 数分：一元可导与可微等价
    ["MA-CORE-5.1-01", "MA-CORE-5.5-01"],
    # 数分：Green 公式与平面路径无关四等价条件
    ["MA-CORE-21.2-01", "MA-CORE-21.2-02"],
    # 高代：三秩相等与相抵标准形/满秩分解
    ["AA-CORE-3.2-01", "AA-CORE-4.4-01"],
    # 高代：可逆矩阵、Cramer 非奇异与齐次方程唯一零解
    ["AA-CORE-4.3-01", "AA-CORE-2.3-01", "AA-CORE-3.3-01"],
    # 高代：不变因子、初等因子 Jordan 标准形与循环子空间分解
    ["AA-CORE-7.4-02", "AA-CORE-8.1-01", "AA-CORE-8.2-01", "AA-CORE-A.1-01"],
    # 高代：正规变换谱定理与等价刻画
    ["AA-CORE-9.4-01", "AA-FUSION-9.4-01"],
]

CORE_USES_BACKBONE: dict[str, list[str]] = {
    # --- 数学分析 (华东师大第5版主线因果链) ---
    "MA-CORE-1.1-02": ["MA-CORE-1.1-01"],
    "MA-CORE-1.2-01": ["MA-CORE-1.1-01"],
    "MA-CORE-1.2-02": ["MA-CORE-1.2-01", "MA-CORE-1.1-02"],
    "MA-CORE-1.3-02": ["MA-CORE-1.3-01", "MA-CORE-1.1-02"],
    "MA-CORE-1.4-01": ["MA-CORE-1.3-01"],
    "MA-CORE-2.1-01": ["MA-CORE-1.1-02"],
    "MA-CORE-2.1-02": ["MA-CORE-2.1-01"],
    "MA-CORE-2.2-01": ["MA-CORE-2.1-01"],
    "MA-CORE-2.2-02": ["MA-CORE-2.1-01", "MA-CORE-2.2-01"],
    "MA-CORE-2.3-01": ["MA-CORE-1.2-02", "MA-CORE-2.1-01"],
    "MA-CORE-2.3-02": ["MA-CORE-2.3-01", "MA-CORE-2.2-01"],
    "MA-CORE-2.3-03": ["MA-CORE-2.3-01", "MA-CORE-2.2-02"],
    "MA-CORE-2.3-04": ["MA-CORE-2.3-03", "MA-CORE-2.2-01"],
    "MA-CORE-3.1-01": ["MA-CORE-1.3-01", "MA-CORE-2.1-01"],
    "MA-CORE-3.1-02": ["MA-CORE-3.1-01"],
    "MA-CORE-3.2-01": ["MA-CORE-3.1-01", "MA-CORE-2.2-01"],
    "MA-CORE-3.3-01": ["MA-CORE-3.1-01", "MA-CORE-2.1-01"],
    "MA-CORE-3.3-02": ["MA-CORE-1.2-02", "MA-CORE-3.1-02"],
    "MA-CORE-3.3-03": ["MA-CORE-3.3-01", "MA-CORE-2.3-04"],
    "MA-CORE-3.4-01": ["MA-CORE-3.2-01"],
    "MA-CORE-3.4-02": ["MA-CORE-2.3-02", "MA-CORE-3.2-01"],
    "MA-CORE-3.5-01": ["MA-CORE-3.1-01", "MA-CORE-3.2-01"],
    "MA-CORE-3.5-02": ["MA-CORE-3.1-01"],
    "MA-CORE-4.1-01": ["MA-CORE-3.1-01", "MA-CORE-3.1-02"],
    "MA-CORE-4.1-02": ["MA-CORE-4.1-01", "MA-CORE-3.3-02"],
    "MA-CORE-4.2-01": ["MA-CORE-4.1-01", "MA-CORE-3.2-01"],
    "MA-CORE-4.2-02": ["MA-CORE-4.1-01", "MA-CORE-2.3-03", "MA-CORE-1.2-02"],
    "MA-CORE-4.2-03": ["MA-CORE-4.1-01", "MA-CORE-1.4-01"],
    "MA-CORE-4.2-04": ["MA-CORE-4.1-01", "MA-CORE-1.2-02"],
    "MA-CORE-4.2-05": ["MA-CORE-4.1-01", "MA-CORE-2.3-03"],
    "MA-CORE-4.3-01": ["MA-CORE-4.2-01", "MA-CORE-4.2-03"],
    "MA-CORE-5.1-01": ["MA-CORE-3.1-01", "MA-CORE-4.1-01"],
    "MA-CORE-5.1-02": ["MA-CORE-5.1-01", "MA-CORE-3.2-01"],
    "MA-CORE-5.2-01": ["MA-CORE-5.1-01", "MA-CORE-4.2-01", "MA-CORE-4.2-03"],
    "MA-CORE-5.3-01": ["MA-CORE-5.2-01"],
    "MA-CORE-5.4-01": ["MA-CORE-5.2-01"],
    "MA-CORE-5.5-01": ["MA-CORE-5.1-01", "MA-CORE-3.5-01"],
    "MA-CORE-6.1-01": ["MA-CORE-5.1-02", "MA-CORE-4.2-02"],
    "MA-CORE-6.1-02": ["MA-CORE-6.1-01", "MA-CORE-5.2-01"],
    "MA-CORE-6.2-01": ["MA-CORE-6.1-01", "MA-CORE-5.2-01"],
    "MA-CORE-6.2-02": ["MA-CORE-6.2-01", "MA-CORE-3.3-03"],
    "MA-CORE-6.3-01": ["MA-CORE-6.2-02", "MA-CORE-5.4-01", "MA-CORE-3.5-01"],
    "MA-CORE-6.3-02": ["MA-CORE-6.2-01", "MA-CORE-5.4-01"],
    "MA-CORE-6.4-01": ["MA-CORE-5.1-02", "MA-CORE-6.1-02", "MA-CORE-6.3-01"],
    "MA-CORE-6.5-01": ["MA-CORE-6.1-02", "MA-CORE-6.3-02"],
    "MA-CORE-6.5-02": ["MA-CORE-6.5-01"],
    "MA-CORE-6.6-01": ["MA-CORE-6.4-01", "MA-CORE-6.5-01", "MA-CORE-3.5-02"],
    "MA-CORE-7.1-01": ["MA-CORE-2.3-01", "MA-CORE-1.1-02"],
    "MA-CORE-7.1-03": ["MA-CORE-7.1-01"],
    "MA-CORE-7.1-02": ["MA-CORE-7.1-03", "MA-CORE-7.1-01"],
    "MA-CORE-7.1-04": ["MA-CORE-1.2-02", "MA-CORE-7.1-01", "MA-CORE-7.1-03", "MA-CORE-7.1-02", "MA-CORE-2.3-04"],
    "MA-CORE-7.2-01": ["MA-CORE-7.1-02", "MA-CORE-1.2-02", "MA-CORE-2.3-03"],
    "MA-CORE-8.1-01": ["MA-CORE-5.1-01", "MA-CORE-6.1-02"],
    "MA-CORE-8.2-01": ["MA-CORE-8.1-01", "MA-CORE-5.2-01"],
    "MA-CORE-8.3-01": ["MA-CORE-8.2-01"],
    "MA-CORE-8.3-02": ["MA-CORE-8.2-01", "MA-CORE-8.3-01"],
    "MA-CORE-9.1-01": ["MA-CORE-1.4-01", "MA-CORE-3.1-01"],
    "MA-CORE-9.3-01": ["MA-CORE-9.1-01"],
    "MA-CORE-9.3-02": ["MA-CORE-9.1-01", "MA-CORE-1.2-02", "MA-CORE-9.3-01"],
    "MA-CORE-9.3-03": ["MA-CORE-9.3-02", "MA-CORE-4.2-05", "MA-CORE-4.1-02"],
    "MA-CORE-9.4-01": ["MA-CORE-9.3-03", "MA-CORE-4.2-04"],
    "MA-CORE-9.4-02": ["MA-CORE-9.4-01", "MA-CORE-9.3-03"],
    "MA-CORE-9.5-01": ["MA-CORE-9.3-03", "MA-CORE-9.4-01", "MA-CORE-5.1-01"],
    "MA-CORE-9.2-01": ["MA-CORE-9.1-01", "MA-CORE-6.1-02", "MA-CORE-9.5-01"],
    "MA-CORE-9.5-02": ["MA-CORE-9.2-01", "MA-CORE-9.5-01", "MA-CORE-6.3-02"],
    "MA-CORE-10.1-01": ["MA-CORE-9.1-01", "MA-CORE-9.2-01"],
    "MA-CORE-10.2-01": ["MA-CORE-9.3-03", "MA-CORE-6.1-02", "MA-CORE-9.2-01"],
    "MA-CORE-10.3-01": ["MA-CORE-9.1-01", "MA-CORE-6.3-02"],
    "MA-CORE-11.1-01": ["MA-CORE-9.1-01", "MA-CORE-3.1-01"],
    "MA-CORE-11.2-01": ["MA-CORE-11.1-01", "MA-CORE-3.3-03", "MA-CORE-3.3-02"],
    "MA-CORE-11.2-02": ["MA-CORE-11.2-01", "MA-CORE-9.5-02", "MA-CORE-9.4-02"],
    "MA-CORE-11.3-01": ["MA-CORE-11.1-01", "MA-CORE-11.2-01", "MA-CORE-11.2-02"],
    "MA-CORE-12.1-01": ["MA-CORE-2.1-01", "MA-CORE-2.3-04"],
    "MA-CORE-12.2-01": ["MA-CORE-12.1-01", "MA-CORE-2.3-01", "MA-CORE-7.2-01", "MA-CORE-11.2-01"],
    "MA-CORE-12.3-01": ["MA-CORE-12.1-01", "MA-CORE-2.3-01"],
    "MA-CORE-12.3-02": ["MA-CORE-12.1-01", "MA-CORE-12.3-01"],
    "MA-CORE-13.1-01": ["MA-CORE-2.3-04", "MA-CORE-12.1-01", "MA-CORE-12.2-01"],
    "MA-CORE-13.1-02": ["MA-CORE-13.1-01", "MA-CORE-7.1-03", "MA-CORE-12.3-02"],
    "MA-CORE-13.2-01": ["MA-CORE-13.1-01", "MA-CORE-4.1-01", "MA-CORE-9.2-01", "MA-CORE-6.1-02"],
    "MA-CORE-14.1-01": ["MA-CORE-12.2-01", "MA-CORE-7.2-01", "MA-CORE-13.1-02"],
    "MA-CORE-14.1-02": ["MA-CORE-14.1-01", "MA-CORE-13.2-01"],
    "MA-CORE-14.2-01": ["MA-CORE-14.1-02", "MA-CORE-6.3-02"],
    "MA-CORE-14.2-02": ["MA-CORE-14.2-01"],
    "MA-CORE-15.1-01": ["MA-CORE-9.3-03", "MA-CORE-13.1-01"],
    "MA-CORE-15.2-01": ["MA-CORE-15.1-01", "MA-CORE-9.3-03", "MA-CORE-12.2-01"],
    "MA-CORE-16.1-01": ["MA-CORE-7.1-01", "MA-CORE-7.1-02", "MA-CORE-7.1-03"],
    "MA-CORE-16.2-01": ["MA-CORE-16.1-01", "MA-CORE-3.1-01"],
    "MA-CORE-16.3-01": ["MA-CORE-16.1-01", "MA-CORE-16.2-01", "MA-CORE-4.2-02", "MA-CORE-4.2-05"],
    "MA-CORE-17.1-01": ["MA-CORE-16.2-01", "MA-CORE-5.1-01", "MA-CORE-6.1-02"],
    "MA-CORE-17.2-01": ["MA-CORE-17.1-01", "MA-CORE-5.2-01"],
    "MA-CORE-17.3-01": ["MA-CORE-17.1-01", "MA-CORE-17.2-01"],
    "MA-CORE-17.4-01": ["MA-CORE-17.1-01", "MA-CORE-6.1-02"],
    "MA-CORE-17.4-02": ["MA-CORE-17.2-01", "MA-CORE-17.4-01", "MA-CORE-6.3-02", "MA-CORE-6.4-01"],
    "MA-CORE-18.1-01": ["MA-CORE-16.3-01", "MA-CORE-17.1-01", "MA-CORE-17.2-01", "MA-CORE-4.2-04"],
    "MA-CORE-18.2-01": ["MA-CORE-18.1-01", "MA-CORE-17.1-01"],
    "MA-CORE-18.3-01": ["MA-CORE-18.1-01", "MA-CORE-17.4-02"],
    "MA-CORE-19.1-01": ["MA-CORE-16.3-01", "MA-CORE-9.3-03", "MA-CORE-9.5-01"],
    "MA-CORE-19.2-01": ["MA-CORE-11.2-01", "MA-CORE-11.2-02", "MA-CORE-13.1-01", "MA-CORE-13.1-02"],
    "MA-CORE-19.2-02": ["MA-CORE-19.1-01", "MA-CORE-19.2-01", "MA-CORE-13.2-01"],
    "MA-CORE-19.3-01": ["MA-CORE-19.2-01", "MA-CORE-19.2-02", "MA-CORE-11.3-01"],
    "MA-CORE-20.1-01": ["MA-CORE-10.2-01", "MA-CORE-9.1-01"],
    "MA-CORE-20.2-01": ["MA-CORE-20.1-01", "MA-CORE-9.2-01"],
    "MA-CORE-21.1-01": ["MA-CORE-9.3-02", "MA-CORE-16.3-01"],
    "MA-CORE-21.2-01": ["MA-CORE-21.1-01", "MA-CORE-20.2-01", "MA-CORE-9.2-01"],
    "MA-CORE-21.2-02": ["MA-CORE-21.2-01", "MA-CORE-17.4-01"],
    "MA-CORE-21.3-01": ["MA-CORE-21.1-01", "MA-CORE-18.1-01", "MA-CORE-21.2-01"],
    "MA-CORE-21.4-01": ["MA-CORE-21.1-01", "MA-CORE-21.3-01", "MA-CORE-19.3-01"],
    "MA-CORE-22.1-01": ["MA-CORE-21.1-01", "MA-CORE-18.2-01"],
    "MA-CORE-22.2-01": ["MA-CORE-22.1-01", "MA-CORE-21.1-01"],
    "MA-CORE-22.3-01": ["MA-CORE-22.2-01", "MA-CORE-21.4-01", "MA-CORE-9.2-01"],
    "MA-CORE-22.3-02": ["MA-CORE-22.2-01", "MA-CORE-20.2-01", "MA-CORE-21.2-01"],
    "MA-CORE-22.3-03": ["MA-CORE-21.2-01", "MA-CORE-22.3-01", "MA-CORE-22.3-02"],
    "MA-CORE-23.1-01": ["MA-CORE-16.1-01", "MA-CORE-16.3-01"],
    "MA-CORE-23.2-01": ["MA-CORE-23.1-01", "MA-CORE-17.1-01", "MA-CORE-17.2-01"],
    "MA-CORE-23.3-01": ["MA-CORE-23.2-01", "MA-CORE-16.1-01", "MA-CORE-18.1-01"],
    "MA-CORE-A1.1-01": ["MA-CORE-1.1-01"],
    # --- 高等代数 (王萼芳第5版主线因果链) ---
    "AA-CORE-1.2-01": ["AA-CORE-1.1-01"],
    "AA-CORE-1.3-01": ["AA-CORE-1.2-01"],
    "AA-CORE-1.4-01": ["AA-CORE-1.1-01", "AA-CORE-1.3-01"],
    "AA-CORE-1.5-01": ["AA-CORE-1.2-01", "AA-CORE-1.3-01"],
    "AA-CORE-1.6-01": ["AA-CORE-1.1-01", "AA-CORE-1.4-01"],
    "AA-CORE-2.2-01": ["AA-CORE-2.1-01"],
    "AA-CORE-2.3-01": ["AA-CORE-2.1-01", "AA-CORE-2.2-01"],
    "AA-CORE-3.2-01": ["AA-CORE-3.1-01", "AA-CORE-2.2-01"],
    "AA-CORE-3.3-01": ["AA-CORE-3.1-01", "AA-CORE-3.2-01", "AA-CORE-2.3-01"],
    "AA-CORE-4.1-01": ["AA-CORE-3.1-01"],
    "AA-CORE-4.2-01": ["AA-CORE-3.2-01", "AA-CORE-3.3-01", "AA-CORE-4.1-01"],
    "AA-CORE-4.3-01": ["AA-CORE-2.3-01", "AA-CORE-3.2-01", "AA-CORE-4.1-01"],
    "AA-CORE-4.4-01": ["AA-CORE-3.2-01", "AA-CORE-4.2-01", "AA-CORE-4.3-01"],
    "AA-CORE-5.1-01": ["AA-CORE-4.1-01", "AA-CORE-4.3-01"],
    "AA-CORE-5.2-01": ["AA-CORE-5.1-01", "AA-CORE-3.1-01"],
    "AA-CORE-5.3-01": ["AA-CORE-5.1-01", "AA-CORE-5.2-01", "AA-CORE-2.3-01"],
    "AA-CORE-6.1-01": ["AA-CORE-3.1-01", "AA-CORE-4.3-01"],
    "AA-CORE-6.2-01": ["AA-CORE-6.1-01", "AA-CORE-3.1-01"],
    "AA-CORE-6.3-01": ["AA-CORE-6.1-01", "AA-CORE-6.2-01"],
    "AA-CORE-7.1-01": ["AA-CORE-6.1-01", "AA-CORE-4.1-01", "AA-CORE-4.3-01"],
    "AA-CORE-7.2-01": ["AA-CORE-7.1-01", "AA-CORE-2.1-01", "AA-CORE-1.4-01", "AA-CORE-6.3-01"],
    "AA-CORE-7.3-01": ["AA-CORE-7.1-01", "AA-CORE-6.2-01", "AA-CORE-4.2-01"],
    "AA-CORE-7.3-02": ["AA-CORE-7.3-01", "AA-CORE-3.3-01", "AA-CORE-6.1-01"],
    "AA-CORE-7.4-01": ["AA-CORE-7.1-01", "AA-CORE-6.3-01", "AA-CORE-7.2-01"],
    "AA-CORE-7.4-02": ["AA-CORE-7.4-01", "AA-CORE-1.2-01", "AA-CORE-1.3-01", "AA-CORE-7.2-01"],
    "AA-CORE-8.1-01": ["AA-CORE-1.2-01", "AA-CORE-2.3-01", "AA-CORE-4.4-01", "AA-CORE-7.1-01"],
    "AA-CORE-8.2-01": ["AA-CORE-8.1-01", "AA-CORE-1.3-01", "AA-CORE-7.4-02"],
    "AA-CORE-A.1-01": ["AA-CORE-7.4-01", "AA-CORE-7.4-02", "AA-CORE-8.2-01"],
    "AA-CORE-9.1-01": ["AA-CORE-6.1-01", "AA-CORE-5.3-01"],
    "AA-CORE-9.2-01": ["AA-CORE-9.1-01", "AA-CORE-7.1-01", "AA-CORE-6.3-01"],
    "AA-CORE-9.3-01": ["AA-CORE-9.2-01", "AA-CORE-7.2-01", "AA-CORE-5.1-01"],
    "AA-CORE-9.4-01": ["AA-CORE-9.1-01", "AA-CORE-9.3-01", "AA-CORE-7.4-01"],
    "AA-CORE-10.1-01": ["AA-CORE-6.1-01", "AA-CORE-7.1-01", "AA-CORE-3.3-01"],
    "AA-CORE-10.2-01": ["AA-CORE-10.1-01", "AA-CORE-5.1-01", "AA-CORE-4.1-01"],
}

# ============================================================================
# 3. 全库反例精确证伪映射（Math 2.0 Counterexample -> Refuted Theorem + Condition）
# ============================================================================
REFUTES_MAP: dict[str, list[dict[str, str]]] = {
    "MA-CORE-1.3-02": [
        {
            "target_id": "MA-CORE-4.1-01",
            "condition": "有理点稠密振荡使 Dirichlet 函数处处不连续；Riemann 函数在全部无理点连续、可数有理点均为可去间断点",
        },
        {
            "target_id": "MA-CORE-9.3-03",
            "condition": "Dirichlet 函数有界但间断点集非零测（全区间）故 Riemann 不可积；Riemann 函数虽有稠密间断点仍可积",
        },
        {
            "target_id": "MA-CORE-13.2-01",
            "condition": "缺少一致收敛条件时，连续函数列的累次逐点极限可退化为处处不连续且不可积的 Dirichlet 函数",
        },
    ],
    "MA-FUSION-3.2-01": [
        {
            "target_id": "MA-CORE-4.2-01",
            "condition": "缺少外层函数在 u₀ 处连续、或去心邻域内 g(x) ≠ u₀ 的前提时，复合函数极限换元公式失效",
        }
    ],
    "XIE-4.2.1-3": [
        {
            "target_id": "MA-CORE-3.2-01",
            "condition": "函数极限四则运算要求各分项极限分别有限存在（和积收敛不推分项收敛）；无穷大量迫敛比较须保同号",
        }
    ],
    "MA-FUSION-5.1-01": [
        {
            "target_id": "MA-CORE-5.1-01",
            "condition": "对称差商极限存在（如 |x| 在 0 点）不能推出导数存在，双动点差商必须跨驻点或含一固定端",
        },
        {
            "target_id": "MA-CORE-5.1-02",
            "condition": "单点可导仅保证该点处连续，不能推出函数在该点的任何空心邻域内连续（如 x²D(x) 仅在 0 点可导）",
        },
    ],
    "XIE-7.1.1-2": [
        {
            "target_id": "MA-CORE-6.1-02",
            "condition": "单点导数 f'(x₀) > 0（缺少导函数在 x₀ 连续或邻域保号）不能推出函数在 x₀ 的任何邻域内单调递增",
        }
    ],
    "MA-FUSION-6.2-01": [
        {
            "target_id": "MA-CORE-6.2-02",
            "condition": "L'Hôpital 法则仅为充分非必要条件：当导数比 lim f'/g' 振荡不存在时，原极限 lim f/g 仍可能存在",
        }
    ],
    "MA-FUSION-6.4-01": [
        {
            "target_id": "MA-CORE-6.1-02",
            "condition": "f'(0) = 1 > 0 但导数在邻域无穷次变号（如 x + 2x²sin(1/x)）时，任何邻域内均不单调",
        },
        {
            "target_id": "MA-CORE-6.4-01",
            "condition": "严格极小值点在导数振荡变号（如 x²(2+sin(1/x))）时，未必存在左减右增的单调开邻域",
        },
    ],
    "MA-FUSION-8.1-01": [
        {
            "target_id": "MA-CORE-9.2-01",
            "condition": "Riemann 可积与存在原函数互不蕴涵：含跳跃间断点的 sgn(x) 可积但无原函数；x²sin(1/x²) 导数有原函数但无界不可积",
        },
        {
            "target_id": "MA-CORE-8.1-01",
            "condition": "含第一类（跳跃）间断点的函数违背 Darboux 导数介值性，故在包含该点的区间上必无原函数",
        },
    ],
    "MA-FUSION-9.1-01": [
        {
            "target_id": "MA-CORE-9.1-01",
            "condition": "仅特殊等分分割与有理介点下的 Riemann 和收敛（如 Dirichlet 函数取右端点），不能推出 Riemann 可积",
        }
    ],
    "XIE-10.3.4-5": [
        {
            "target_id": "MA-CORE-9.2-01",
            "condition": "导函数 F' 虽处处存在但无界或非 Riemann 可积时，经典 Newton-Leibniz 公式右侧积分不存在",
        },
        {
            "target_id": "MA-CORE-9.5-01",
            "condition": "被积函数仅可积但有跳跃间断点时，变上限积分虽连续但在间断点不可导，非严格原函数",
        },
    ],
    "MA-K-0189": [
        {
            "target_id": "MA-CORE-12.2-01",
            "condition": "级数比较判别法不可丢掉正项（保号）前提：变号级数满足 a_n ≤ c_n ≤ b_n 且两端条件收敛时，∑c_n 仍可发散",
        }
    ],
    "MA-P-0662": [
        {
            "target_id": "MA-CORE-13.1-01",
            "condition": "两个一致收敛函数列缺少在全区间上一致有界条件时，其乘积函数列 {f_n g_n} 未必一致收敛",
        }
    ],
    "MA-P-0673": [
        {
            "target_id": "MA-CORE-13.2-01",
            "condition": "可导函数列 {f_n} 一致收敛不能反推导函数列 {f_n'} 收敛；逐项求导定理必须要求导函数列自身一致收敛",
        }
    ],
    "XIE-14.4.1-2": [
        {
            "target_id": "MA-CORE-14.2-01",
            "condition": "函数属于 C^∞（缺少余项 R_n(x) → 0 条件）不能推出其 Taylor 级数收敛于自身（Cauchy 反例 e^{-1/x²} 在 0 点展开恒为 0）",
        }
    ],
    "MA-K-0288": [
        {
            "target_id": "MA-CORE-16.1-01",
            "condition": "点集连通是比道路连通更弱的性质：拓扑学家正弦曲线连通但非道路连通",
        }
    ],
    "XIE-18.1.1-2": [
        {
            "target_id": "MA-CORE-16.2-01",
            "condition": "缺少二重极限存在或单变元一致收敛前提时，两个累次极限存在且相等不能推出重极限存在",
        }
    ],
    "MA-K-0302": [
        {
            "target_id": "MA-CORE-16.3-01",
            "condition": "多元函数对每个单变元分别连续（沿平行坐标轴直线连续）不能推出多元整体连续（反例 xy/(x²+y²)）",
        }
    ],
    "XIE-19.1-2": [
        {
            "target_id": "MA-CORE-17.1-01",
            "condition": "一阶偏导数处处存在但缺少偏导数连续条件时，多元函数未必可微，甚至未必连续",
        }
    ],
    "XIE-19.4.1-2": [
        {
            "target_id": "MA-CORE-23.2-01",
            "condition": "余维数 m ≥ 2 的向量值映射不成立等式型微分中值定理（各分量中值点不同），仅成立范数型拟微分中值不等式",
        }
    ],
    "MA-K-0312": [
        {
            "target_id": "MA-CORE-17.1-01",
            "condition": "任意方向导数存在仍弱于多元连续与可微（沿抛物线逼近可破坏全极限与线性逼近）",
        }
    ],
    "MA-FUSION-17.3-01": [
        {
            "target_id": "MA-CORE-17.3-01",
            "condition": "即使沿一切方向的方向导数存在且满足关于方向向量的线性公式，缺少全微分条件仍不能保证函数连续或可微",
        }
    ],
    "XIE-19.1.3-21.3": [
        {
            "target_id": "MA-CORE-17.4-01",
            "condition": "二阶混合偏导数 f_xy 与 f_yx 在点处均存在但均不连续时，不可直接交换求导次序（Peano 反例在原点 -1 ≠ 1）",
        },
        {
            "target_id": "MA-CORE-17.4-02",
            "condition": "非紧开域上的多元可微函数即使有唯一驻点且为严格局部极值点，也未必取得全局最值",
        },
    ],
    "XIE-20.4": [
        {
            "target_id": "MA-CORE-18.1-01",
            "condition": "Jacobi 行列式处处非零仅保证局部微分同胚（局部逆映射），缺少真映射/一致下界条件时不能推出全局单射",
        }
    ],
    # 高代典型辨析与反例锚点
    "AA-CORE-4.1-01": [
        {
            "target_id": "AA-CORE-4.3-01",
            "condition": "矩阵环存在非零零因子：奇异矩阵满足 AB = O 不能推出 A = O 或 B = O，消去律仅对可逆矩阵成立",
        }
    ],
    "AA-FUSION-5.1-01": [
        {
            "target_id": "AA-CORE-7.1-01",
            "condition": "矩阵合同（P^T A P = B）与相似（P^{-1} A P = B）互不蕴涵，仅当过渡阵 P 为正交矩阵时二者合一",
        }
    ],
}

# ============================================================================
# 4. 命名定理/核心概念语义锚点（用于高精度推导补充知识边与 100% 题目挂接定理）
# ============================================================================
CONCEPT_ANCHORS: dict[str, list[tuple[re.Pattern[str], str, float]]] = {
    "math_analysis": [
        (re.compile(r"确界原理|上确界|下确界|\\sup\b|\\inf\b"), "MA-CORE-1.2-02", 3.2),
        (re.compile(r"阿基米德|Archimede|有理数稠密"), "MA-CORE-1.1-02", 2.8),
        (re.compile(r"Dedekind|戴德金分割"), "MA-CORE-A1.1-01", 3.6),
        (re.compile(r"Dirichlet\s*函数|Riemann\s*函数|黎曼函数|狄利克雷函数"), "MA-CORE-1.3-02", 3.4),
        (re.compile(r"单调有界"), "MA-CORE-2.3-01", 3.4),
        (re.compile(r"迫敛|夹逼"), "MA-CORE-2.2-01", 2.9),
        (re.compile(r"保号性"), "MA-CORE-2.2-01", 2.5),
        (re.compile(r"致密性|Bolzano-Weierstrass|收敛子列"), "MA-CORE-2.3-03", 3.5),
        (re.compile(r"Stolz|施托尔茨"), "MA-K-0027", 3.8),
        (re.compile(r"Euler\s*常数|欧拉常数"), "MA-CORE-2.3-02", 3.2),
        (re.compile(r"归结原则|海涅定理|Heine\s*定理|Heine\s*归结"), "MA-CORE-3.3-01", 3.6),
        (re.compile(r"等价无穷小|高阶无穷小|同阶无穷小"), "MA-CORE-3.5-01", 3.0),
        (re.compile(r"渐近线"), "MA-CORE-3.5-02", 3.2),
        (re.compile(r"重要极限|\\frac\{\\sin x\}\{x\}"), "MA-CORE-3.4-01", 2.8),
        (re.compile(r"间断点|第一类间断|第二类间断|跳跃间断|可去间断"), "MA-CORE-4.1-01", 3.0),
        (re.compile(r"最大最小值定理|最值定理|有界性定理"), "MA-CORE-4.2-02", 3.3),
        (re.compile(r"介值定理|零点定理|根的存在|Bolzano"), "MA-CORE-4.2-04", 3.4),
        (re.compile(r"一致连续|Cantor\s*定理"), "MA-CORE-4.2-05", 3.5),
        (re.compile(r"Fermat|费马引理"), "MA-CORE-5.1-02", 3.6),
        (re.compile(r"Leibniz\s*公式|莱布尼茨高阶|高阶导数"), "MA-CORE-5.4-01", 3.3),
        (re.compile(r"Rolle|罗尔"), "MA-CORE-6.1-01", 3.6),
        (re.compile(r"Lagrange\s*中值|拉格朗日中值"), "MA-CORE-6.1-02", 3.6),
        (re.compile(r"Darboux\s*导数|导函数介值|达布定理"), "XIE-7.1.1-2", 3.5),
        (re.compile(r"Cauchy\s*中值|柯西中值"), "MA-CORE-6.2-01", 3.6),
        (re.compile(r"洛必达|L'Hôpital|L'Hospital"), "MA-CORE-6.2-02", 3.5),
        (re.compile(r"Peano\s*余项|皮亚诺余项|Maclaurin|麦克劳林"), "MA-CORE-6.3-01", 3.3),
        (re.compile(r"Taylor\s*公式|泰勒公式|Lagrange\s*余项|拉格朗日余项"), "MA-CORE-6.3-02", 3.4),
        (re.compile(r"凸函数|凹凸性|琴生|Jensen"), "MA-CORE-6.5-01", 3.4),
        (re.compile(r"Jensen\s*不等式|琴生不等式"), "MA-CORE-6.5-02", 3.6),
        (re.compile(r"区间套"), "MA-CORE-7.1-01", 3.6),
        (re.compile(r"聚点定理|极限点"), "MA-CORE-7.1-02", 3.5),
        (re.compile(r"有限覆盖|Heine-Borel|开覆盖"), "MA-CORE-7.1-03", 3.6),
        (re.compile(r"上极限|下极限|\\varlimsup|\\varliminf"), "MA-CORE-7.2-01", 3.4),
        (re.compile(r"分部积分"), "MA-CORE-8.2-01", 2.7),
        (re.compile(r"有理函数积分|部分分式"), "MA-CORE-8.3-01", 3.3),
        (re.compile(r"黎曼和|Riemann\s*和|积分和"), "MA-CORE-9.1-01", 3.2),
        (re.compile(r"Darboux\s*和|上下和|振幅.*可积|Riemann\s*可积"), "MA-CORE-9.3-02", 3.5),
        (re.compile(r"Newton-Leibniz|牛顿-莱布尼茨|微积分基本定理"), "MA-CORE-9.2-01", 3.4),
        (re.compile(r"变上限积分|变限积分"), "MA-CORE-9.5-01", 3.4),
        (re.compile(r"第一积分中值|积分第一中值|积分中值定理"), "MA-CORE-9.4-01", 3.5),
        (re.compile(r"第二积分中值|积分第二中值|Bonnet"), "MA-CORE-9.4-02", 3.7),
        (re.compile(r"Wallis|沃利斯|点火公式"), "MA-K-0121", 3.6),
        (re.compile(r"弧长|曲率|旋转体|旋转面"), "MA-CORE-10.2-01", 3.3),
        (re.compile(r"反常积分|广义积分|无穷积分"), "MA-CORE-11.2-01", 3.1),
        (re.compile(r"瑕积分|奇点"), "MA-CORE-11.3-01", 3.3),
        (re.compile(r"比式判别|d'Alembert|根式判别|积分判别法|Raabe|拉阿伯"), "MA-CORE-12.2-01", 3.5),
        (re.compile(r"交错级数|Leibniz\s*判别|绝对收敛|条件收敛|重排"), "MA-CORE-12.3-01", 3.4),
        (re.compile(r"优级数|Weierstrass\s*M|M\s*判别法"), "MA-CORE-13.1-01", 3.6),
        (re.compile(r"Dini\s*定理|迪尼定理"), "MA-CORE-13.1-02", 3.7),
        (re.compile(r"逐项积分|逐项求导|逐项微分|极限换序"), "MA-CORE-13.2-01", 3.5),
        (re.compile(r"收敛半径|Cauchy-Hadamard|Abel\s*第二定理|阿贝尔定理"), "MA-CORE-14.1-01", 3.6),
        (re.compile(r"幂级数.*和函数|幂级数展开"), "MA-CORE-14.1-02", 3.3),
        (re.compile(r"Fourier|傅里叶|Dirichlet\s*核|收敛定理"), "MA-CORE-15.1-01", 3.5),
        (re.compile(r"Parseval|帕塞瓦尔|Bessel\s*不等式|Riemann-Lebesgue"), "MA-CORE-15.2-01", 3.7),
        (re.compile(r"开集|闭集|紧集|道路连通|连通集"), "MA-CORE-16.1-01", 3.3),
        (re.compile(r"重极限|累次极限"), "MA-CORE-16.2-01", 3.6),
        (re.compile(r"全微分|偏导数连续"), "MA-CORE-17.1-01", 3.4),
        (re.compile(r"链式法则|复合求导|齐次函数|Euler\s*齐次"), "MA-CORE-17.2-01", 3.3),
        (re.compile(r"方向导数|梯度|\\operatorname\{grad\}"), "MA-CORE-17.3-01", 3.6),
        (re.compile(r"混合偏导|Schwarz"), "MA-CORE-17.4-01", 3.6),
        (re.compile(r"Hessian|黑塞|海森|多元极值|二元极值"), "MA-CORE-17.4-02", 3.5),
        (re.compile(r"隐函数|反函数定理|逆映射|Jacobi|雅可比"), "MA-CORE-18.1-01", 3.6),
        (re.compile(r"切平面|法线|法平面"), "MA-CORE-18.2-01", 3.5),
        (re.compile(r"Lagrange\s*乘数|拉格朗日乘数|条件极值"), "MA-CORE-18.3-01", 3.7),
        (re.compile(r"含参.*正常积分|积分号下求导"), "MA-CORE-19.1-01", 3.4),
        (re.compile(r"含参.*一致收敛"), "MA-CORE-19.2-01", 3.5),
        (re.compile(r"积分换序|累次积分交换"), "MA-CORE-19.2-02", 3.5),
        (re.compile(r"\\Gamma|Gamma\s*函数|Beta\s*函数|Euler\s*积分|欧拉积分|余元公式"), "MA-CORE-19.3-01", 3.7),
        (re.compile(r"第一型曲线积分|对弧长的曲线积分"), "MA-CORE-20.1-01", 3.6),
        (re.compile(r"第二型曲线积分|对坐标的曲线积分"), "MA-CORE-20.2-01", 3.6),
        (re.compile(r"二重积分|Fubini|累次积分"), "MA-CORE-21.1-01", 3.2),
        (re.compile(r"Green\s*公式|格林公式"), "MA-CORE-21.2-01", 3.8),
        (re.compile(r"路径无关|全微分求积|保守场"), "MA-CORE-21.2-02", 3.7),
        (re.compile(r"极坐标变换|二重积分换元"), "MA-CORE-21.3-01", 3.4),
        (re.compile(r"三重积分|柱面坐标|球面坐标|球坐标"), "MA-CORE-21.4-01", 3.5),
        (re.compile(r"第一型曲面积分|对面积的曲面积分"), "MA-CORE-22.1-01", 3.6),
        (re.compile(r"第二型曲面积分|对坐标的曲面积分"), "MA-CORE-22.2-01", 3.6),
        (re.compile(r"Gauss\s*公式|高斯公式|散度定理|\\operatorname\{div\}"), "MA-CORE-22.3-01", 3.8),
        (re.compile(r"Stokes\s*公式|斯托克斯|旋度|\\operatorname\{rot\}|\\operatorname\{curl\}"), "MA-CORE-22.3-02", 3.8),
        (re.compile(r"外微分"), "MA-CORE-22.3-03", 3.7),
        (re.compile(r"算子范数|线性映射连续"), "MA-CORE-23.1-01", 3.6),
        (re.compile(r"Fréchet|拟微分"), "MA-CORE-23.2-01", 3.7),
        (re.compile(r"压缩映射|Banach\s*不动点|常秩定理"), "MA-CORE-23.3-01", 3.7),
    ],
    "advanced_algebra": [
        (re.compile(r"带余除法|整除"), "AA-CORE-1.1-01", 3.2),
        (re.compile(r"最大公因式|辗转相除|Bézout|贝祖|互素"), "AA-CORE-1.2-01", 3.6),
        (re.compile(r"不可约|唯一因式分解|重因式|重根"), "AA-CORE-1.3-01", 3.5),
        (re.compile(r"余数定理|代数基本定理|Lagrange\s*插值|韦达|Vieta"), "AA-CORE-1.4-01", 3.4),
        (re.compile(r"Eisenstein|艾森斯坦|本原多项式|Gauss\s*引理|有理根"), "AA-CORE-1.5-01", 3.7),
        (re.compile(r"对称多项式|初等对称"), "AA-CORE-1.6-01", 3.7),
        (re.compile(r"逆序数|排列奇偶|行列式性质"), "AA-CORE-2.1-01", 3.2),
        (re.compile(r"Vandermonde|范德蒙|代数余子式|按行展开|按列展开"), "AA-CORE-2.2-01", 3.6),
        (re.compile(r"Cramer|克拉默|克莱姆|Laplace\s*展开|拉普拉斯"), "AA-CORE-2.3-01", 3.6),
        (re.compile(r"Cauchy-Binet|Binet-Cauchy|柯西-比内"), "AA-FUSION-2.3-01", 3.8),
        (re.compile(r"线性相关|线性无关|极大线性无关|替换定理"), "AA-CORE-3.1-01", 3.4),
        (re.compile(r"行秩|列秩|三秩相等"), "AA-CORE-3.2-01", 3.4),
        (re.compile(r"基础解系|解空间|齐次线性方程组|非齐次线性方程组"), "AA-CORE-3.3-01", 3.5),
        (re.compile(r"矩阵的迹|\\operatorname\{tr\}"), "AA-CORE-4.1-01", 3.1),
        (re.compile(r"Sylvester\s*不等式|Frobenius\s*不等式|秩不等式|r\(AB\)"), "AA-CORE-4.2-01", 3.6),
        (re.compile(r"伴随矩阵|A\^\*|可逆矩阵|逆矩阵|Sherman-Morrison"), "AA-CORE-4.3-01", 3.5),
        (re.compile(r"初等矩阵|初等变换|满秩分解|等价标准形|相抵"), "AA-CORE-4.4-01", 3.5),
        (re.compile(r"配方法|合同变换|化二次型为标准形"), "AA-CORE-5.1-01", 3.5),
        (re.compile(r"惯性定理|正惯性指数|负惯性指数|符号差|规范形"), "AA-CORE-5.2-01", 3.7),
        (re.compile(r"正定|半正定|顺序主子式"), "AA-CORE-5.3-01", 3.7),
        (re.compile(r"过渡矩阵|坐标变换|维数与基|基扩充"), "AA-CORE-6.1-01", 3.4),
        (re.compile(r"维数公式|Grassmann|生成子空间"), "AA-CORE-6.2-01", 3.6),
        (re.compile(r"直和|\\oplus|\\dot\{\+\}|补子空间|线性空间同构"), "AA-CORE-6.3-01", 3.5),
        (re.compile(r"不同基下的矩阵|矩阵相似"), "AA-CORE-7.1-01", 3.3),
        (re.compile(r"特征值|特征向量|特征多项式|可对角化|相似对角化"), "AA-CORE-7.2-01", 3.5),
        (re.compile(r"核与值域|\\operatorname\{Ker\}|\\operatorname\{Im\}|秩-零度"), "AA-CORE-7.3-02", 3.6),
        (re.compile(r"不变子空间"), "AA-CORE-7.4-01", 3.6),
        (re.compile(r"Cayley-Hamilton|Hamilton-Cayley|哈密顿-凯莱|最小多项式|零化多项式"), "AA-CORE-7.4-02", 3.8),
        (re.compile(r"同时对角化|同时上三角化|幂等矩阵"), "AA-FUSION-7.2-01", 3.6),
        (re.compile(r"Fitting|核链"), "AA-FUSION-7.3-01", 3.7),
        (re.compile(r"λ-矩阵|\\lambda-矩阵|Smith\s*标准形|行列式因子|不变因子"), "AA-CORE-8.1-01", 3.8),
        (re.compile(r"初等因子|Jordan\s*标准形|若尔当|约当|Frobenius\s*有理标准形"), "AA-CORE-8.2-01", 3.8),
        (re.compile(r"循环子空间"), "AA-CORE-A.1-01", 3.8),
        (re.compile(r"Cauchy-Schwarz|柯西-施瓦茨|度量矩阵|Gram|Schmidt|施密特正交化"), "AA-CORE-9.1-01", 3.7),
        (re.compile(r"正交变换|正交矩阵|正交补"), "AA-CORE-9.2-01", 3.6),
        (re.compile(r"Householder|镜面反射|反对称矩阵"), "AA-FUSION-9.2-01", 3.7),
        (re.compile(r"实对称矩阵|正交相似|正交对角化|最小二乘|正交投影"), "AA-CORE-9.3-01", 3.7),
        (re.compile(r"Rayleigh|瑞利商|Courant-Fischer"), "AA-FUSION-9.3-01", 3.8),
        (re.compile(r"QR\s*分解|奇异值|SVD|极分解"), "AA-FUSION-9.1-01", 3.7),
        (re.compile(r"酉空间|酉矩阵|Hermite|厄米|正规变换|正规矩阵"), "AA-CORE-9.4-01", 3.8),
        (re.compile(r"对偶空间|对偶基|零化子"), "AA-CORE-10.1-01", 3.8),
        (re.compile(r"双线性函数|辛空间"), "AA-CORE-10.2-01", 3.8),
    ],
}

_TOKEN_RE = re.compile(r"\\[A-Za-z]+|[A-Za-z]{3,}|[\u4e00-\u9fff]{2,4}")
_STOP_WORDS = {
    "证明", "解答", "定理", "定义", "命题", "推论", "引理", "例题", "习题", "成立",
    "满足", "存在", "任意", "不妨", "显然", "容易", "可知", "可得", "从而", "于是",
    "因此", "所以", "同理", "注意", "如下", "其中", "如果", "那么", "当且仅当",
    "frac", "left", "right", "quad", "cdot", "cdots", "dots", "ldots", "text",
    "mathrm", "operatorname", "begin", "end", "aligned", "cases", "matrix", "pmatrix",
}


def _tokenize_math(text: str) -> list[str]:
    if not text:
        return []
    raw_toks = _TOKEN_RE.findall(text)
    out: list[str] = []
    for tok in raw_toks:
        t = tok.lstrip("\\").lower() if tok.startswith("\\") else tok.lower()
        if len(t) < 2 or t in _STOP_WORDS:
            continue
        if re.fullmatch(r"[\u4e00-\u9fff]{4}", t):
            out.append(t[:2])
            out.append(t[2:])
        out.append(t)
    return out


def compute_strict_topo_ranks(knowledge_entries: list[dict[str, Any]]) -> dict[str, int]:
    """根据教材原始顺序 + CORE_USES_BACKBONE 显式偏序，用 Kahn 拓扑排序生成严格无环全序 rank。"""
    id_set = {e["id"] for e in knowledge_entries}
    base_idx = {e["id"]: idx for idx, e in enumerate(knowledge_entries)}
    type_prio = {"定义": 0, "引理": 1, "定理": 2, "命题": 3, "推论": 4, "反例": 5}

    adj: dict[str, set[str]] = {eid: set() for eid in id_set}
    indeg: dict[str, int] = {eid: 0 for eid in id_set}

    for target, prereqs in CORE_USES_BACKBONE.items():
        if target not in id_set:
            continue
        for u in prereqs:
            if u in id_set and u != target and target not in adj[u]:
                adj[u].add(target)
                indeg[target] += 1

    # 按原书章节顺序优先弹出入度为 0 的节点
    ready = sorted(
        [eid for eid, d in indeg.items() if d == 0],
        key=lambda x: (
            0 if "-CORE-" in x else 1,
            base_idx[x],
            type_prio.get(next(e["type"] for e in knowledge_entries if e["id"] == x), 3),
        ),
    )
    order: list[str] = []
    entry_by_id = {e["id"]: e for e in knowledge_entries}

    while ready:
        cur = ready.pop(0)
        order.append(cur)
        for nxt in sorted(adj[cur], key=lambda x: base_idx[x]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
                ready.sort(
                    key=lambda x: (
                        entry_by_id[x].get("chapterNumber", 99) if entry_by_id[x].get("chapterNumber", 0) > 0 else 0,
                        base_idx[x],
                        type_prio.get(entry_by_id[x].get("type", ""), 3),
                    )
                )

    if len(order) != len(id_set):
        cyclic = [eid for eid, d in indeg.items() if d > 0]
        raise RuntimeError(f"Cycle detected in CORE_USES_BACKBONE: {cyclic}")

    return {eid: rank for rank, eid in enumerate(order)}


def build_subject_atomic_graph(subject: str, entries: list[dict[str, Any]]) -> dict[str, int]:
    k_entries = [e for e in entries if e.get("category") == "knowledge"]
    p_entries = [e for e in entries if e.get("category") == "problem"]
    k_by_id = {e["id"]: e for e in k_entries}
    p_by_id = {e["id"]: e for e in p_entries}
    topo_rank = compute_strict_topo_ranks(k_entries)

    # 1. 构建 IDF 词权重与知识节点词频向量
    df: collections.Counter[str] = collections.Counter()
    k_tf: dict[str, collections.Counter[str]] = {}
    for ke in k_entries:
        toks = _tokenize_math(f"{ke.get('title', '')} {ke.get('primary', '')} {ke.get('secondary', '')}")
        c = collections.Counter(toks)
        k_tf[ke["id"]] = c
        for t in c:
            df[t] += 1
    n_docs = max(1, len(k_entries))
    idf = {t: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5)) for t, freq in df.items()}

    # 按小节索引 CORE 与全部知识条目
    sec_core_map: dict[str, list[str]] = collections.defaultdict(list)
    sec_all_k_map: dict[str, list[str]] = collections.defaultdict(list)
    kp_k_map: dict[str, list[str]] = collections.defaultdict(list)
    for ke in k_entries:
        sid = str(ke.get("sectionId") or "")
        if sid:
            sec_all_k_map[sid].append(ke["id"])
            if ke["id"].startswith(("MA-CORE-", "AA-CORE-")):
                sec_core_map[sid].append(ke["id"])
        pkp = str(ke.get("primary_kp") or "")
        if pkp:
            kp_k_map[pkp].append(ke["id"])

    # 2. 对称等价边 equiv_ids
    equiv_map: dict[str, list[str]] = collections.defaultdict(list)
    for grp in EQUIV_GROUPS:
        valid_grp = [gid for gid in grp if gid in k_by_id]
        if len(valid_grp) >= 2:
            for a in valid_grp:
                for b in valid_grp:
                    if a != b and b not in equiv_map[a]:
                        equiv_map[a].append(b)

    # 3. 反例证伪边 refutes
    refutes_count = 0
    for ke in k_entries:
        kid = ke["id"]
        if kid in REFUTES_MAP:
            clean_refs = [
                {"target_id": r["target_id"], "condition": r["condition"]}
                for r in REFUTES_MAP[kid]
                if r["target_id"] in k_by_id and r["target_id"] != kid
            ]
            if clean_refs:
                ke["refutes"] = clean_refs
                refutes_count += len(clean_refs)
            else:
                ke.pop("refutes", None)
        else:
            ke.pop("refutes", None)

        if equiv_map.get(kid):
            ke["equiv_ids"] = equiv_map[kid]
        else:
            ke.pop("equiv_ids", None)

    # 4. 954 条知识节点的严格无环依赖边 uses_ids
    anchors = CONCEPT_ANCHORS.get(subject, [])
    uses_edge_total = 0

    for ke in k_entries:
        kid = ke["id"]
        my_rank = topo_rank[kid]

        if kid in CORE_USES_BACKBONE:
            prereqs = [u for u in CORE_USES_BACKBONE[kid] if u in k_by_id and topo_rank[u] < my_rank]
            if prereqs:
                ke["uses_ids"] = prereqs
                uses_edge_total += len(prereqs)
            else:
                ke.pop("uses_ids", None)
            continue

        # 对主线公理根定义（如 MA-CORE-1.1-01, MA-CORE-1.3-01, AA-CORE-1.1-01, AA-CORE-2.1-01, AA-CORE-3.1-01）保持根状态
        if kid in {"MA-CORE-1.1-01", "MA-CORE-1.3-01", "AA-CORE-1.1-01", "AA-CORE-2.1-01", "AA-CORE-3.1-01"}:
            ke.pop("uses_ids", None)
            continue

        # 非 CORE 知识条目（谢惠民/程艺/王高代拓展命题、融合深化、李扬核心结论、反例）
        cand_scores: dict[str, float] = collections.defaultdict(float)

        # (a) 若是反例，其证伪目标定理若拓扑序在前，优先建立上下文前置依赖
        for r in ke.get("refutes") or []:
            tid = r["target_id"]
            if tid in k_by_id and topo_rank[tid] < my_rank:
                cand_scores[tid] += 6.0

        # (b) 同小节内的主线 CORE 定义/定理是直接理论基石
        sid = str(ke.get("sectionId") or "")
        for cid in sec_core_map.get(sid, []):
            if cid != kid and topo_rank[cid] < my_rank:
                cand_scores[cid] += 4.2

        # (c) 同考点 primary_kp 下拓扑在前的知识节点
        pkp = str(ke.get("primary_kp") or "")
        if pkp:
            for cid in kp_k_map.get(pkp, []):
                if cid != kid and topo_rank[cid] < my_rank:
                    cand_scores[cid] += 3.0

        # (d) 文本显式引用的命名定理/核心概念锚点
        full_text = f"{ke.get('title', '')}\n{ke.get('primary', '')}\n{ke.get('secondary', '')}"
        sec_text = str(ke.get("secondary") or "")
        for pat, target_kid, weight in anchors:
            if target_kid in k_by_id and target_kid != kid and topo_rank[target_kid] < my_rank:
                if pat.search(sec_text):
                    cand_scores[target_kid] += weight * 1.25
                elif pat.search(full_text):
                    cand_scores[target_kid] += weight * 0.9

        # (e) 同章及前序核心定理的 IDF 加权词项重合度
        my_tf = k_tf[kid]
        my_ch = int(ke.get("chapterNumber") or 0)
        for cand_id, cand_ke in k_by_id.items():
            if cand_id == kid or topo_rank[cand_id] >= my_rank:
                continue
            cand_ch = int(cand_ke.get("chapterNumber") or 0)
            is_core = cand_id.startswith(("MA-CORE-", "AA-CORE-"))
            same_sec = sid and cand_ke.get("sectionId") == sid
            if not (is_core or same_sec or cand_ch == my_ch):
                continue
            overlap = 0.0
            cand_tf = k_tf[cand_id]
            for tok in my_tf:
                if tok in cand_tf:
                    overlap += idf.get(tok, 1.0)
            if overlap > 2.5:
                bonus = 1.35 if same_sec else (1.15 if cand_ch == my_ch else 0.75)
                if is_core:
                    bonus *= 1.2
                cand_scores[cand_id] += min(4.5, overlap * 0.22 * bonus)

        # 若仍为空（如第 1 章第 1 节排在 CORE 前的补充结论），回退绑定最近的前置节点
        if not cand_scores and my_rank > 0:
            prev_ids = [cid for cid, rk in topo_rank.items() if rk < my_rank]
            if prev_ids:
                nearest = max(prev_ids, key=lambda cid: topo_rank[cid])
                cand_scores[nearest] = 1.0

        ranked = sorted(cand_scores.items(), key=lambda kv: (-kv[1], -topo_rank[kv[0]]))
        chosen = [cid for cid, sc in ranked[:3] if sc >= 1.8] or ([ranked[0][0]] if ranked else [])
        if chosen:
            ke["uses_ids"] = chosen
            uses_edge_total += len(chosen)
        else:
            ke.pop("uses_ids", None)

    # 严格校验 uses_ids 构成的图 100% 为 DAG（零有向环）
    _assert_dag(k_entries)

    # 5. 全库 2,943 道题目 100% 补齐 related_knowledge_ids
    newly_linked_probs = 0
    for pe in p_entries:
        existing = [
            kid
            for kid in (pe.get("related_knowledge_ids") or [])
            if isinstance(kid, str) and kid in k_by_id
        ]
        # 去重保序
        dedup_existing: list[str] = []
        for kid in existing:
            if kid not in dedup_existing:
                dedup_existing.append(kid)

        if dedup_existing:
            pe["related_knowledge_ids"] = dedup_existing
            continue

        # 优先继承母题 duplicate_of / canonical_id 的定理关联，并结合自身解答锚点
        cand_scores: dict[str, float] = collections.defaultdict(float)
        for parent_field in ("duplicate_of", "canonical_id"):
            parent_id = str(pe.get(parent_field) or "").strip()
            if parent_id and parent_id in p_by_id:
                for pkid in p_by_id[parent_id].get("related_knowledge_ids") or []:
                    if pkid in k_by_id:
                        cand_scores[pkid] += 5.0

        sid = str(pe.get("sectionId") or "")
        for cid in sec_core_map.get(sid, []):
            cand_scores[cid] += 3.6
        for cid in sec_all_k_map.get(sid, []):
            if not cid.startswith(("MA-CORE-", "AA-CORE-")):
                cand_scores[cid] += 1.6

        pkp = str(pe.get("primary_kp") or "")
        if pkp:
            for cid in kp_k_map.get(pkp, []):
                cand_scores[cid] += 3.8

        sol_text = f"{pe.get('hint', '')}\n{pe.get('secondary', '')}"
        stem_text = f"{pe.get('title', '')}\n{pe.get('primary', '')}"
        for pat, target_kid, weight in anchors:
            if target_kid in k_by_id:
                if pat.search(sol_text):
                    cand_scores[target_kid] += weight * 1.4
                elif pat.search(stem_text):
                    cand_scores[target_kid] += weight * 1.0

        prob_toks = set(_tokenize_math(f"{stem_text} {sol_text}"))
        my_ch = int(pe.get("chapterNumber") or 0)
        for cid, cke in k_by_id.items():
            c_ch = int(cke.get("chapterNumber") or 0)
            is_core = cid.startswith(("MA-CORE-", "AA-CORE-"))
            if not (is_core or c_ch == my_ch or (sid and cke.get("sectionId") == sid)):
                continue
            overlap = sum(idf.get(t, 1.0) for t in prob_toks if t in k_tf[cid])
            if overlap > 2.2:
                mult = 1.35 if (sid and cke.get("sectionId") == sid) else (1.1 if c_ch == my_ch else 0.75)
                cand_scores[cid] += min(4.2, overlap * 0.2 * mult)

        if not cand_scores:
            # 兜底同章主线定理
            ch_cores = [cid for cid, cke in k_by_id.items() if cke.get("chapterNumber") == my_ch and "-CORE-" in cid]
            if ch_cores:
                cand_scores[ch_cores[0]] = 2.0
            elif k_entries:
                cand_scores[k_entries[0]["id"]] = 1.0

        ranked_k = sorted(cand_scores.items(), key=lambda kv: -kv[1])
        top_k = [cid for cid, sc in ranked_k[:3] if sc >= 2.4] or [ranked_k[0][0]]
        pe["related_knowledge_ids"] = top_k
        newly_linked_probs += 1

    return {
        "knowledge_nodes": len(k_entries),
        "uses_edges": uses_edge_total,
        "equiv_nodes": sum(1 for e in k_entries if e.get("equiv_ids")),
        "refutes_edges": refutes_count,
        "newly_linked_problems": newly_linked_probs,
        "total_linked_problems": sum(1 for p in p_entries if p.get("related_knowledge_ids")),
    }


def _assert_dag(k_entries: list[dict[str, Any]]) -> None:
    adj = {e["id"]: list(e.get("uses_ids") or []) for e in k_entries}
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def dfs(u: str, stack: list[str]) -> None:
        state[u] = 1
        for v in adj.get(u, []):
            if v not in adj:
                raise AssertionError(f"Dangling uses_ids target {v} from {u}")
            st = state.get(v, 0)
            if st == 1:
                raise AssertionError(f"Directed cycle in uses_ids: {' -> '.join(stack + [u, v])}")
            if st == 0:
                dfs(v, stack + [u])
        state[u] = 2

    for nid in adj:
        if state.get(nid, 0) == 0:
            dfs(nid, [])


# ============================================================================
# 5. 多证法 / 多解法结构化解耦（Math 2.0 Statement vs Proofs[] Decoupling）
# ============================================================================
_ALT_BOOK_SPLIT_RE = re.compile(
    r"(?:\n+[ \t]*---[ \t]*\n+|\n{2,})(?=\*\*【另解\s*·\s*([^】]+)】\*\*)"
)
_METHOD_MARKER_RE = re.compile(
    r"(?:^|\n|(?<=[：:。；.*]))[ \t]*(?:-\s*)?(?:\*\*)?(证法[一二三四1234]|解法[一二三四1234]|方法[一二三四1234]|法[一二三123])"
    r"(?:[ \t]*[（(]([^）)\n]{1,26})[）)])?[ \t]*[.:：．。]?(?:[ \t]*\*\*)?[ \t]*[.:：．。]?[ \t]*"
)

_TECHNIQUE_HINTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"Lagrange\s*乘数|拉格朗日函数|拉格朗日乘数"), "Lagrange 乘数法"),
    (re.compile(r"平均值不等式|均值不等式|算术-几何"), "均值不等式"),
    (re.compile(r"Cauchy-Schwarz|柯西不等式|柯西-施瓦茨"), "Cauchy 不等式"),
    (re.compile(r"Hölder|赫尔德"), "Hölder 不等式"),
    (re.compile(r"二项式定理"), "二项式展开放缩"),
    (re.compile(r"Taylor|泰勒|Maclaurin|麦克劳林"), "Taylor 展开法"),
    (re.compile(r"Lagrange\s*中值|拉格朗日中值"), "Lagrange 中值法"),
    (re.compile(r"Rolle|罗尔"), "Rolle 定理构造"),
    (re.compile(r"反证法|矛盾"), "反证法"),
    (re.compile(r"数学归纳|归纳法"), "数学归纳法"),
    (re.compile(r"确界"), "确界原理"),
    (re.compile(r"区间套|二分法"), "闭区间套二分法"),
    (re.compile(r"有限覆盖|开覆盖"), "有限覆盖定理"),
    (re.compile(r"Stolz|平均值定理\s*\(柯西"), "Stolz / 平均值定理"),
    (re.compile(r"欧拉代换|Euler\s*代换"), "Euler 根式代换"),
    (re.compile(r"令\s*x\s*=\s*\\(?:sec|tan|sin|cos)"), "三角换元法"),
    (re.compile(r"正交矩阵|正交相似|正交对角化"), "正交对角化"),
    (re.compile(r"半正定|主子式"), "半正定判别法"),
    (re.compile(r"分块矩阵|打洞"), "分块矩阵法"),
    (re.compile(r"解空间|维数公式|基础解系"), "解空间与维数法"),
    (re.compile(r"相似对角化|特征值"), "谱与相似变换法"),
    (re.compile(r"递推"), "递推归纳法"),
    (re.compile(r"参数化|半球面|显式"), "参数化投影法"),
    (re.compile(r"Gauss|高斯公式|对称性"), "对称性与场论公式"),
]


def _has_balanced_math(s: str) -> bool:
    # 剔除转义 \$ 后检查独立 $$ 与行内 $ 是否配平
    cleaned = s.replace(r"\$", "")
    dd_count = cleaned.count("$$")
    if dd_count % 2 != 0:
        return False
    rem = cleaned.replace("$$", "")
    return rem.count("$") % 2 == 0


def _infer_short_technique(body: str) -> str:
    head = body[:260]
    for pat, label in _TECHNIQUE_HINTS:
        if pat.search(head):
            return label
    return ""


def _short_alt_book_label(raw_tag: str) -> str:
    # 例如 "谢惠民 · 上册（谢 2.6.3 练习题 · 题 5）" -> "另解 · 谢惠民"
    if "谢惠民" in raw_tag:
        return "另解 · 谢惠民讲义"
    if "程艺" in raw_tag:
        return "另解 · 程艺讲义"
    if "王高代" in raw_tag or "王萼芳" in raw_tag:
        return "另解 · 王高代原书"
    if "华东师大" in raw_tag or "华师大" in raw_tag:
        return "另解 · 华师大原书"
    return "另解 · 跨书对照"


def _match_proof_uses(subject: str, text: str, valid_k_ids: set[str], fallback_ids: list[str]) -> list[str]:
    hits: list[tuple[float, str]] = []
    for pat, kid, w in CONCEPT_ANCHORS.get(subject, []):
        if kid in valid_k_ids and pat.search(text):
            hits.append((w, kid))
    hits.sort(key=lambda x: -x[0])
    out: list[str] = []
    for _, kid in hits:
        if kid not in out:
            out.append(kid)
        if len(out) >= 3:
            break
    if not out:
        out = [kid for kid in fallback_ids[:2] if kid in valid_k_ids]
    return out


def extract_structured_proofs(
    entry: dict[str, Any],
    valid_k_ids: set[str],
) -> tuple[str | None, list[dict[str, Any]] | None]:
    sec = str(entry.get("secondary") or "").strip()
    if not sec:
        return None, None

    subject = entry["subject"]
    fallback_k = list(entry.get("uses_ids") or entry.get("related_knowledge_ids") or [])

    # Step A: 先按跨书 `--- \n **【另解 · ...】**` 切分大块
    top_blocks = _ALT_BOOK_SPLIT_RE.split(sec)
    # re.split 带 1 个捕获组时返回: [main_block, tag1, block1, tag2, block2, ...]
    main_text = top_blocks[0].strip()
    alt_pairs: list[tuple[str, str]] = []
    if len(top_blocks) > 1:
        for idx in range(1, len(top_blocks), 2):
            tag = top_blocks[idx].strip()
            blk = top_blocks[idx + 1].strip() if idx + 1 < len(top_blocks) else ""
            # 去掉块首重复的 **【另解 · ...】** 标题行，保持胶囊正文干净，但保留出处小字行
            blk_clean = re.sub(r"^\*\*【另解\s*·\s*[^】]+】\*\*\s*", "", blk).strip()
            if blk_clean:
                alt_pairs.append((tag, blk_clean))

    # Step B: 检查 main_text 内部是否含 方法一 / 方法二 / 证法一 / 证法二
    matches = list(_METHOD_MARKER_RE.finditer(main_text))
    # 校验确实从“一/1”开始且至少有 2 个顺序方法标记
    has_numbered_methods = False
    if len(matches) >= 2:
        first_kind = matches[0].group(1)
        second_kind = matches[1].group(1)
        if ("一" in first_kind or "1" in first_kind) and ("二" in second_kind or "2" in second_kind):
            has_numbered_methods = True

    preamble: str | None = None
    proof_items: list[dict[str, Any]] = []

    if has_numbered_methods:
        raw_pre = main_text[: matches[0].start()].strip()
        # 若前置仅是 "**解答.**" 或 "**证明.**"，不单独算公共导语；若有实质公共推导，保留为 preamble
        stripped_pre = re.sub(r"^\*\*(?:解答|证明|解|证)[.．:：]?\*\*\s*", "", raw_pre).strip()
        if len(stripped_pre) >= 8 and _has_balanced_math(stripped_pre):
            preamble = raw_pre

        for i, m in enumerate(matches):
            seg_start = m.end()
            seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(main_text)
            body = main_text[seg_start:seg_end].strip()
            base_lbl = m.group(1).replace("法", "证法") if entry["category"] == "knowledge" and m.group(1).startswith("法") else m.group(1)
            if base_lbl.startswith("法"):
                base_lbl = "解法" + base_lbl[1:]
            explicit_tech = (m.group(2) or "").strip()
            tech = explicit_tech or _infer_short_technique(body)
            full_label = f"{base_lbl} · {tech}" if tech else base_lbl
            proof_items.append(
                {
                    "id": f"p{len(proof_items) + 1}",
                    "label": full_label,
                    "content": body,
                    "uses_ids": _match_proof_uses(subject, f"{full_label}\n{body}", valid_k_ids, fallback_k),
                }
            )
    elif alt_pairs:
        # 主解作为第一胶囊
        src_lbl = str(entry.get("sourceLabel") or "主线").split("·")[0].strip()
        tech = _infer_short_technique(main_text)
        base_prefix = "证法一" if entry["category"] == "knowledge" else "主解"
        p1_label = f"{base_prefix} · {tech}" if tech else f"{base_prefix}（{src_lbl}）"
        proof_items.append(
            {
                "id": "p1",
                "label": p1_label,
                "content": main_text,
                "uses_ids": _match_proof_uses(subject, main_text, valid_k_ids, fallback_k),
            }
        )

    # 追加跨书另解胶囊
    for tag, blk_clean in alt_pairs:
        alt_lbl = _short_alt_book_label(tag)
        tech = _infer_short_technique(blk_clean)
        if tech and tech not in alt_lbl:
            alt_lbl = f"{alt_lbl}（{tech}）"
        content_with_cite = f"*对照出处：{tag}*\n\n{blk_clean}"
        proof_items.append(
            {
                "id": f"p{len(proof_items) + 1}",
                "label": alt_lbl,
                "content": content_with_cite,
                "uses_ids": _match_proof_uses(subject, blk_clean, valid_k_ids, fallback_k),
            }
        )

    if len(proof_items) < 2:
        return None, None

    # 安全闸门：任何子证法若过短或公式未配平，放弃自动切分，回退原单一 secondary
    for p in proof_items:
        if len(p["content"].strip()) < 16 or not _has_balanced_math(p["content"]):
            return None, None

    # 去重相同胶囊名
    seen_labels: dict[str, int] = {}
    for p in proof_items:
        lbl = p["label"]
        if lbl in seen_labels:
            seen_labels[lbl] += 1
            p["label"] = f"{lbl} ({seen_labels[lbl]})"
        else:
            seen_labels[lbl] = 1

    return preamble, proof_items


# ============================================================================
# 6. 主流程：原子更新双科 SSOT JSON 与 schema.json
# ============================================================================
def enrich_all() -> None:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    compiled_forbidden = [
        (m["id"], re.compile(m["forbidden_regex"])) for m in registry.get("enforced_macros", [])
    ]
    compiled_conventions = [
        (c["id"], c["subject"], re.compile(c["detect_regex"]))
        for c in registry.get("conventions", [])
    ]

    for sub_dir, json_name in (
        ("math_analysis", "fused_math_analysis.json"),
        ("advanced_algebra", "fused_advanced_algebra.json"),
    ):
        json_path = KB_DIR / sub_dir / json_name
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        subject = raw["subject"]

        macro_fixes = 0
        all_entries: list[dict[str, Any]] = []
        for ch in raw.get("chapters", []):
            if ch.get("summary"):
                ch["summary"], n = normalize_latex_macros(ch["summary"])
                macro_fixes += n
            for sec in ch.get("sections", []):
                for e in sec.get("entries", []):
                    for fld in ("title", "primary", "secondary", "hint"):
                        if e.get(fld):
                            e[fld], n = normalize_latex_macros(e[fld])
                            macro_fixes += n
                    all_entries.append(e)

        # 校验零残留违禁宏
        for e in all_entries:
            blob = "\n".join(str(e.get(f) or "") for f in ("title", "primary", "secondary", "hint"))
            for mid, f_re in compiled_forbidden:
                m = f_re.search(blob)
                if m:
                    raise AssertionError(f"Forbidden macro [{mid}] {m.group(0)!r} remained in {e['id']}")

        # 构建原子知识图谱与 100% 题目挂接
        graph_stats = build_subject_atomic_graph(subject, all_entries)
        valid_k_ids = {e["id"] for e in all_entries if e.get("category") == "knowledge"}

        # 多证法结构化拆分 + 跨书符号约定标注
        multi_proof_cnt = 0
        notation_tagged_cnt = 0
        for e in all_entries:
            preamble, proofs = extract_structured_proofs(e, valid_k_ids)
            if proofs:
                e["proofs"] = proofs
                if preamble:
                    e["proof_preamble"] = preamble
                else:
                    e.pop("proof_preamble", None)
                multi_proof_cnt += 1
            else:
                e.pop("proofs", None)
                e.pop("proof_preamble", None)

            # 检测跨书符号提示 ID（上限 3 个）
            text_blob = f"{e.get('primary', '')}\n{e.get('secondary', '')}"
            matched_convs = [
                cid
                for cid, c_subj, c_re in compiled_conventions
                if c_subj == subject and c_re.search(text_blob)
            ][:3]
            if matched_convs:
                e["notation_ids"] = matched_convs
                notation_tagged_cnt += 1
            else:
                e.pop("notation_ids", None)

        tmp_path = json_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_path, json_path)

        print(
            f"[{subject}] macro_fixes={macro_fixes} | "
            f"knowledge={graph_stats['knowledge_nodes']} (uses_edges={graph_stats['uses_edges']}, "
            f"equiv_nodes={graph_stats['equiv_nodes']}, refutes_edges={graph_stats['refutes_edges']}) | "
            f"problems_linked={graph_stats['total_linked_problems']} (+{graph_stats['newly_linked_problems']} new) | "
            f"multi_proofs={multi_proof_cnt} | notation_tagged={notation_tagged_cnt}"
        )


if __name__ == "__main__":
    enrich_all()
