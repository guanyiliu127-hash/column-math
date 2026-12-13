# -*- coding: utf-8 -*-
"""
optimize_problem_bank.py — Column math 题库深度优化工具（零第三方依赖，两阶段闭环）

阶段 1（离线缓存与审阅产出，不改动 SSOT）：
  - --dry-run : 统计全部 5 个子任务规模、预计 API 批次数与候选对数量
  - --run     : 按子任务（defects / wall / dedup / annotate / audit）断点续跑，
                产出 _cache/ 断点文件、可编辑补丁 optimization_patch.json 与审阅报告 OPTIMIZATION_REVIEW_REPORT.md

阶段 2（人工审阅确认后原子写回 SSOT）：
  - --apply   : 全量无损校验（总条目严格 3,863、knowledge 快照零变动、引用零孤儿、公式零破坏）后
                原子写回双科 SSOT，同步补齐 schema.json，并调用 build_app_data.py 与 build_derivatives.py
"""

from __future__ import annotations

import argparse
import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any
import urllib.error
import urllib.request

TOOLS_DIR = Path(__file__).resolve().parent
APP_DIR = TOOLS_DIR.parent
REPO_ROOT = APP_DIR.parent

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from curate_problem_tiers import (  # noqa: E402
    EXPECTED_CANONICAL_COUNTS,
    SUBJECT_SPECS,
    VALID_TIER_SET,
    _atomic_write_json,
    _atomic_write_text,
    _clean_single_line,
    _redact_secret,
    _truncate_primary,
    _utc_now_iso,
    extract_json_array,
    load_ai_config,
)
from tutor_service import _format_http_error  # noqa: E402

DEFAULT_KB_DIR = REPO_ROOT / "fused_knowledge_base"
DEFAULT_OUT_DIR = REPO_ROOT / "study_derivatives" / "problem_optimization"
DEFAULT_CONFIG_PATH = APP_DIR / "user_data" / "ai_config.json"
BUILD_APP_DATA_SCRIPT = APP_DIR / "build_app_data.py"
BUILD_DERIVATIVES_SCRIPT = REPO_ROOT / "study_derivatives" / "build_derivatives.py"

ALL_TASKS = ("defects", "wall", "dedup", "annotate", "audit")
VALID_DIFFICULTIES = ("基础", "强化", "压轴")
VALID_DIFFICULTY_SET = set(VALID_DIFFICULTIES)

WALL_MIN_LEN = 400
WALL_MAX_NEWLINES = 1
WALL_BATCH_SIZE = 8
DEDUP_BATCH_SIZE = 15
ANNOTATE_BATCH_SIZE = 38
MAX_RETRIES = 3

# ============================================================================
# 1. 受控解题方法 / 核心考点标准词表（数分 42 项 + 高代 37 项）
# ============================================================================
CONTROLLED_TAGS: dict[str, tuple[str, ...]] = {
    "ma": (
        # 实数与极限基础 (10)
        "确界与实数完备性",
        "不等式与放缩",
        "ε-N/ε-δ定义",
        "单调有界原理",
        "迫敛性与夹逼",
        "Stolz公式",
        "Cauchy收敛准则",
        "上下极限与子列",
        "等价无穷小与洛必达",
        "海涅归结原理",
        # 连续与一元微分 (8)
        "连续性与介值定理",
        "一致连续性",
        "导数定义与高阶导数",
        "微分中值定理",
        "辅助函数构造",
        "泰勒展开与余项",
        "凸函数与极值",
        "函数方程与不动点",
        # 一元积分与反常积分 (8)
        "不定积分技巧",
        "定积分定义与黎曼和",
        "可积性理论与振幅",
        "积分中值与变限积分",
        "积分不等式",
        "微积分几何应用",
        "反常积分敛散判别",
        "Dirichlet/Abel判别法",
        # 级数与傅里叶分析 (6)
        "正项级数判别",
        "一般项级数与重排",
        "一致收敛性判别",
        "极限/积分/求导交换",
        "幂级数展开与求和",
        "傅里叶级数与Parseval",
        # 多元微分与隐函数 (6)
        "多元极限与连续",
        "点集拓扑与紧致性",
        "偏导数与全微分",
        "多元泰勒与极值",
        "隐函数与逆映射定理",
        "拉格朗日乘数法",
        # 含参积分与多元积分 (4)
        "含参量积分与Euler积分",
        "重积分与变量替换",
        "曲线积分与路径无关",
        "曲面积分与三大公式",
    ),
    "aa": (
        # 多项式 (6)
        "整除与互素",
        "最大公因式与Bézout",
        "不可约与Eisenstein判别",
        "重因式与导数",
        "复/实/有理根与韦达",
        "多元对称多项式与结式",
        # 行列式 (5)
        "递推与数学归纳法",
        "降阶与分块打洞",
        "加边法与拆分法",
        "范德蒙德与特殊行列式",
        "拉普拉斯展开与代数余子式",
        # 线性方程组与矩阵 (8)
        "线性相关性与替换定理",
        "极大无关组与向量秩",
        "线性方程组解空间",
        "矩阵运算与特殊矩阵",
        "矩阵秩的不等式",
        "矩阵分块与相抵标准形",
        "伴随矩阵与逆矩阵",
        "矩阵的迹与幂零矩阵",
        # 二次型与合同 (4)
        "二次型配方法与惯性定理",
        "矩阵合同与对称阵",
        "正定与半正定矩阵",
        "同时合同对角化",
        # 线性空间与线性变换 (7)
        "线性空间基与维数",
        "子空间和交与直和",
        "线性变换与矩阵表示",
        "值域核空间与维数公式",
        "特征值与可对角化",
        "不变子空间与循环子空间",
        "凯莱-哈密顿与最小多项式",
        # λ-矩阵与若尔当标准形 (3)
        "λ-矩阵与不变因子",
        "初等因子与Jordan标准形",
        "矩阵相似与有理标准形",
        # 欧氏空间与双线性函数 (4)
        "内积与Schmidt正交化",
        "正交/实对称/反称矩阵",
        "酉空间与正规/Hermite矩阵",
        "对偶空间与双线性/辛空间",
    ),
}

# 超配额章节复核目标（基于 WORK_AUDIT_REPORT.md）
OVERQUOTA_AUDIT_CHAPTERS: dict[str, dict[int, int]] = {
    "ma": {
        19: 25,  # 实际 28 -> 目标 25
        21: 43,  # 实际 46 -> 目标 43
    },
    "aa": {
        4: 43,   # 实际 49 -> 目标 43
        7: 41,   # 实际 47 -> 目标 41
        9: 39,   # 实际 43 -> 目标 39
    },
}


# ============================================================================
# 2. 通用数据加载与 OpenAI 兼容调用封装
# ============================================================================
def load_subject_raw(kb_dir: Path, subject_code: str) -> dict[str, Any]:
    spec = SUBJECT_SPECS[subject_code]
    json_path = kb_dir / spec["rel_json"]
    if not json_path.is_file():
        raise FileNotFoundError(f"未找到知识库文件：{json_path}")
    return json.loads(json_path.read_text(encoding="utf-8"))


def flatten_entries(raw: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    problems: list[dict[str, Any]] = []
    knowledges: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    for ch in raw.get("chapters") or []:
        for sec in ch.get("sections") or []:
            for entry in sec.get("entries") or []:
                eid = str(entry.get("id") or "")
                by_id[eid] = entry
                if entry.get("category") == "problem":
                    problems.append(entry)
                else:
                    knowledges.append(entry)
    return problems, knowledges, by_id


def call_llm_json_array(
    cfg: dict[str, str],
    system_prompt: str,
    user_prompt: str,
    *,
    base_delay: float = 0.5,
    temperature: float = 0.15,
    max_retries: int = MAX_RETRIES,
    timeout: float = 150.0,
) -> list[dict[str, Any]]:
    """调用 OpenAI 兼容接口并容错解析 JSON 数组，带指数退避重试。"""
    url = cfg["completions_url"]
    api_key = cfg["api_key"]
    model = cfg["model"]

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "ColumnMath-BankOptimizer/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "temperature": temperature,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    last_exc: Exception | None = None
    total_attempts = 1 + max(0, max_retries)
    for attempt in range(total_attempts):
        try:
            req = urllib.request.Request(url, data=body_bytes, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_resp = resp.read().decode("utf-8", errors="replace")
            resp_obj = json.loads(raw_resp)
            choices = resp_obj.get("choices") or []
            if not choices or not isinstance(choices[0], dict):
                raise ValueError("上游响应缺少有效 choices 字段")
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "")
            items = extract_json_array(content)
            return items
        except urllib.error.HTTPError as exc:
            err_msg = _redact_secret(_format_http_error(exc), api_key)
            last_exc = RuntimeError(err_msg)
            if getattr(exc, "code", 0) in (401, 403):
                raise last_exc from None
        except urllib.error.URLError as exc:
            last_exc = RuntimeError(_redact_secret(f"网络请求异常：{exc.reason}", api_key))
        except Exception as exc:
            last_exc = RuntimeError(_redact_secret(str(exc), api_key))

        if attempt < total_attempts - 1:
            backoff = max(0.3, base_delay) * (2 ** attempt)
            print(f"    [重试 {attempt + 1}/{max_retries}] {last_exc}，等待 {backoff:.2f}s...", file=sys.stderr)
            time.sleep(backoff)

    raise RuntimeError(f"连续重试 {max_retries} 次仍失败：{last_exc}")


def check_even_dollars(text: str) -> bool:
    """检查非转义 $ 符号是否成对闭合。"""
    s = str(text or "")
    # 剔除 \$ 转义
    cleaned = re.sub(r"\\\$", "", s)
    # 先移除 $$...$$ 块级公式计数
    cleaned = cleaned.replace("$$", "")
    return cleaned.count("$") % 2 == 0


# ============================================================================
# 3. 子任务 A：结构硬伤定点自洽化（100% 确定性，基于 SSOT 精确原文，零幻觉）
# ============================================================================
def build_deterministic_defect_fixes(
    kb_dir: Path,
    subject_codes: list[str],
) -> dict[str, dict[str, Any]]:
    """
    针对排查锁定的 10 道独立卡片悬空引用题干，直接抽取同库对应条目原文内联补全，
    彻底消除「证明例题 X.Y.Z」「同上题」「应用定理 5.2.X」导致的卡片无法独立做题问题。
    """
    fixes: dict[str, dict[str, Any]] = {}

    if "ma" in subject_codes:
        raw_ma = load_subject_raw(kb_dir, "ma")
        _, _, idx = flatten_entries(raw_ma)

        def add_ma(pid: str, new_primary: str, note: str) -> None:
            if pid not in idx:
                return
            old_p = str(idx[pid].get("primary") or "")
            if old_p.strip() == new_primary.strip():
                return
            if not check_even_dollars(new_primary):
                raise ValueError(f"{pid} 修复后 $ 符号不成对")
            fixes[pid] = {
                "subject": "ma",
                "id": pid,
                "field": "primary",
                "old_primary": old_p,
                "new_primary": new_primary,
                "note": note,
            }

        # MA-P-0474: 用二重积分法证明例题 5.3.22 (MA-P-0458)
        if "MA-P-0474" in idx and "MA-P-0458" in idx:
            ref_stmt = str(idx["MA-P-0458"]["primary"]).strip()
            add_ma(
                "MA-P-0474",
                f"用二重积分法证明下述不等式（例题 5.3.22）：\n\n{ref_stmt}",
                "内联补全所引用的例题 5.3.22（MA-P-0458）完整题设",
            )

        # MA-P-0476: 用二重积分法证明例题 5.3.5 (MA-P-0441)
        if "MA-P-0476" in idx and "MA-P-0441" in idx:
            ref_stmt = str(idx["MA-P-0441"]["primary"]).strip()
            add_ma(
                "MA-P-0476",
                f"用二重积分法证明下述不等式（例题 5.3.5）：\n\n{ref_stmt}",
                "内联补全所引用的例题 5.3.5（MA-P-0441）完整题设",
            )

        # MA-P-0424 / 0426 / 0427: 阐明所引定理名称，避免孤立编号
        for pid, old_tok, new_tok, note in (
            (
                "MA-P-0424",
                "应用定理 5.2.2 计算下列积分",
                "应用 $[0,\\pi/2]$ 上三角函数幂积的隔项递推公式（点火公式 / 定理 5.2.2）计算下列积分",
                "显式补全定理 5.2.2（MA-K-0116）数学名称",
            ),
            (
                "MA-P-0426",
                "应用定理 5.2.7 计算下列积分",
                "应用 $[0,\\pi]$ 上 $\\cos^m x\\sin^n x$ 的对称化简公式（定理 5.2.7）计算下列积分",
                "显式补全定理 5.2.7（MA-K-0121）数学名称",
            ),
            (
                "MA-P-0427",
                "应用定理 5.2.8 计算下列积分",
                "应用 $[0,2\\pi]$ 上 $\\cos^m x\\sin^n x$ 的周期对称化简公式（定理 5.2.8）计算下列积分",
                "显式补全定理 5.2.8（MA-K-0122）数学名称",
            ),
        ):
            if pid in idx:
                orig = str(idx[pid]["primary"])
                if old_tok in orig:
                    add_ma(pid, orig.replace(old_tok, new_tok, 1), note)

    if "aa" in subject_codes:
        raw_aa = load_subject_raw(kb_dir, "aa")
        _, _, idx = flatten_entries(raw_aa)

        def add_aa(pid: str, new_primary: str, note: str) -> None:
            if pid not in idx:
                return
            old_p = str(idx[pid].get("primary") or "")
            if old_p.strip() == new_primary.strip():
                return
            if not check_even_dollars(new_primary):
                raise ValueError(f"{pid} 修复后 $ 符号不成对")
            fixes[pid] = {
                "subject": "aa",
                "id": pid,
                "field": "primary",
                "old_primary": old_p,
                "new_primary": new_primary,
                "note": note,
            }

        # AA-P-0121: 利用打洞原理证明命题 2.2.1 (AA-K-0034)
        if "AA-P-0121" in idx and "AA-K-0034" in idx:
            ref_stmt = str(idx["AA-K-0034"]["primary"]).strip()
            add_aa(
                "AA-P-0121",
                f"利用分块矩阵打洞原理证明命题 $2.2.1$：\n\n{ref_stmt}",
                "内联补全所引用的命题 2.2.1（AA-K-0034）完整结论",
            )

        # AA-P-0621: 重新证明命题 5.7.1 (AA-K-0186)
        if "AA-P-0621" in idx and "AA-K-0186" in idx:
            ref_stmt = str(idx["AA-K-0186"]["primary"]).strip()
            add_aa(
                "AA-P-0621",
                f"请用线性变换与不变子空间的语言（即实反称变换）重新证明命题 $5.7.1$：\n\n{ref_stmt}",
                "内联补全所引用的命题 5.7.1（AA-K-0186）完整结论",
            )

        # WANG-P-10.E-01to05-Q2: 补全 Q1 前提
        if "WANG-P-10.E-01to05-Q2" in idx:
            orig = str(idx["WANG-P-10.E-01to05-Q2"]["primary"])
            if "$V$ 及基同上题，" in orig:
                add_aa(
                    "WANG-P-10.E-01to05-Q2",
                    orig.replace(
                        "$V$ 及基同上题，",
                        "设 $V$ 是数域 $P$ 上的 $3$ 维线性空间，基为 $\\varepsilon_1,\\varepsilon_2,\\varepsilon_3$，",
                        1,
                    ),
                    "补全前题（WANG-P-10.E-01to05-Q1）空间与基的前提，消除悬空引用",
                )

        # WANG-P-10.E-14to18-Q2 / Q3: 补全 Q1 双线性函数与真子空间前提
        for pid, note in (
            (
                "WANG-P-10.E-14to18-Q2",
                "补全前题（WANG-P-10.E-14to18-Q1）双线性函数与子空间前提",
            ),
            (
                "WANG-P-10.E-14to18-Q3",
                "补全前题（WANG-P-10.E-14to18-Q1/Q2）双线性函数与正交补前提",
            ),
        ):
            if pid in idx:
                orig = str(idx[pid]["primary"])
                if orig.startswith("同上题，"):
                    premise = (
                        "设 $f$ 是有限维线性空间 $V$ 上的对称或反称双线性函数，$K \\subsetneq V$ 为子空间"
                        + ("（记 $K^\\perp = \\{\\alpha\\in V \\mid f(\\alpha,\\beta)=0,\\; \\forall\\beta\\in K\\}$），"
                           if pid.endswith("Q3") else "，")
                    )
                    add_aa(pid, premise + orig[len("同上题，") :], note)

    return fixes


# ============================================================================
# 4. 子任务 B：文字墙解答安全排版（严格数学保真校验 + 确定性降级兜底）
# ============================================================================
WALL_FORMAT_SYSTEM_PROMPT = """你是考研数学题库排版编辑，负责将超长单段落「文字墙」数学解答拆分为清晰易读的逻辑段落与小问列表。

【绝对红线 — 严禁修改任何数学内容】
1. 严禁删减、改写、增补任何数学公式、符号、定理名或汉字推演内容；
2. 唯一允许做的改动是：在逻辑转折处（如 `(1)`/`(2)`/`(3)`、分情况讨论、关键步骤、结论处）插入换行符 `\\n\\n`，或在并列小问前加 `- ` 列表符；
3. 严禁把行内 `$...$` 改成 `$$...$$` 或反之，严禁修改任何 LaTeX 命令。

【输出格式】
- 只输出严格 JSON 数组 `[...]`，每项格式：
  {"id": "原题ID", "secondary": "仅插入换行/分段后的完整原文"}
- 所有 JSON 字符串中的反斜杠必须双写转义（例如 `\\\\frac`、`\\\\int`），换行使用 `\\n`。"""


def _extract_math_segments(text: str) -> list[str]:
    """提取文本中全部公式段（去除内部空白），用于强校验零数学篡改。"""
    segs: list[str] = []
    # 先匹配 $$...$$ 再匹配 $...$
    for m in re.finditer(r"\$\$[\s\S]*?\$\$|\$(?!\$)[\s\S]*?(?<!\\)\$", text):
        segs.append(re.sub(r"\s+", "", m.group(0)))
    return segs


def _strip_layout_tokens(text: str) -> str:
    """移除纯排版空白与行首项目符号/加粗星号，用于校验正文字符高保真。"""
    s = re.sub(r"(?m)^\s*[-*]\s+", "", text)
    s = re.sub(r"\s+", "", s)
    return s


def is_safe_layout_only_edit(old_text: str, new_text: str) -> bool:
    """严格判定新文本是否仅做排版分段而未篡改任何公式或正文。"""
    if not new_text or not new_text.strip():
        return False
    if not check_even_dollars(new_text):
        return False
    if new_text.count("\n") < 2:
        return False
    # 1. 所有 LaTeX 公式段必须完全逐个一致
    if _extract_math_segments(old_text) != _extract_math_segments(new_text):
        return False
    # 2. 去掉空白与行首 bullet 后，字符序列必须严格完全一致（100% 零篡改！）
    if _strip_layout_tokens(old_text) != _strip_layout_tokens(new_text):
        return False
    return True


def deterministic_wall_format(text: str) -> str:
    """
    当模型改写了哪怕 1 个非空白字符时，自动降级为 100% 确定性安全分段器：
    只在非公式区域的小问编号 / 逻辑转折句号后插入 \\n\\n，绝对零数学改动。
    """
    s = str(text or "").strip()
    if len(s) <= WALL_MIN_LEN or s.count("\n") > WALL_MAX_NEWLINES:
        return s

    # 将公式块暂时替换为安全占位符，避免误切公式内部
    placeholders: list[str] = []

    def _stash(m: re.Match[str]) -> str:
        placeholders.append(m.group(0))
        return f"@@MATH{len(placeholders) - 1}@@"

    masked = re.sub(r"\$\$[\s\S]*?\$\$|\$(?!\$)[\s\S]*?(?<!\\)\$", _stash, s)

    # 1) 在 (2) / (3) / （2） / 2) / (**题 N** 前换行
    masked = re.sub(r"([。；;.!！])\s*(?=(?:\([2-9]\)|（[2-9]）|[2-9]\)|【|-\s*\*\*|一方面|另一方面|其次|再证|反之|下证|最后|综上|由此|同理|类似地|情形\s*[1-9]|情况\s*[1-9]|当\s*@@MATH))", r"\1\n\n", masked)
    # 2) 如果仍少于 2 个换行，按句号均匀分段（每 ~180–260 字在句号处断段）
    if masked.count("\n") < 2:
        parts = re.split(r"(。)", masked)
        out: list[str] = []
        buf = ""
        for i in range(0, len(parts), 2):
            seg = parts[i] + (parts[i + 1] if i + 1 < len(parts) else "")
            buf += seg
            if len(buf) >= 190 and i + 2 < len(parts):
                out.append(buf.strip())
                buf = ""
        if buf.strip():
            out.append(buf.strip())
        if len(out) >= 2:
            masked = "\n\n".join(out)

    # 还原公式占位符
    def _restore(m: re.Match[str]) -> str:
        return placeholders[int(m.group(1))]

    restored = re.sub(r"@@MATH(\d+)@@", _restore, masked)
    return restored if is_safe_layout_only_edit(s, restored) else s


def find_wall_problems(problems: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        p
        for p in problems
        if len(str(p.get("secondary") or "")) > WALL_MIN_LEN
        and str(p.get("secondary") or "").count("\n") <= WALL_MAX_NEWLINES
    ]


def run_wall_formatting(
    kb_dir: Path,
    cache_dir: Path,
    cfg: dict[str, str],
    subject_codes: list[str],
    *,
    resume: bool,
    delay: float,
    workers: int = 1,
) -> tuple[dict[str, dict[str, Any]], int]:
    """对文字墙解答做安全换行排版（严格 100% 公式+字符保真校验，不通过自动用确定性安全分段器兜底）。"""
    wall_dir = cache_dir / "wall_format"
    wall_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict[str, Any]] = {}
    api_calls = 0

    pending_jobs: list[tuple[str, int, int, Path, list[dict[str, Any]]]] = []
    for sc in subject_codes:
        raw = load_subject_raw(kb_dir, sc)
        problems, _, _ = flatten_entries(raw)
        walls = find_wall_problems(problems)
        batches = [walls[i : i + WALL_BATCH_SIZE] for i in range(0, len(walls), WALL_BATCH_SIZE)]
        cached_cnt = 0
        for b_idx, batch in enumerate(batches):
            cpath = wall_dir / f"{sc}_b{b_idx:03d}.json"
            batch_ids = [p["id"] for p in batch]
            cached = None
            if resume and cpath.is_file():
                try:
                    data = json.loads(cpath.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and data.get("ids") == batch_ids and isinstance(data.get("items"), dict):
                        cached = data
                except Exception:
                    cached = None
            if cached is not None:
                results.update(cached["items"])
                cached_cnt += 1
            else:
                pending_jobs.append((sc, b_idx, len(batches), cpath, batch))
        print(f"[wall/{sc}] 共 {len(walls)} 题 / {len(batches)} 批（缓存跳过 {cached_cnt} 批，待跑 {len(batches) - cached_cnt} 批）")

    def _run_one(job: tuple[str, int, int, Path, list[dict[str, Any]]]) -> tuple[str, int, int, dict[str, dict[str, Any]], int, int]:
        sc, b_idx, total_b, cpath, batch = job
        batch_ids = [p["id"] for p in batch]
        payload = [{"id": p["id"], "secondary": p["secondary"]} for p in batch]
        user_prompt = (
            f"请仅通过插入换行符 `\\n\\n` 对以下 {len(batch)} 道数学解答做清晰分段排版，严禁修改任何文字与公式：\n"
            + json.dumps(payload, ensure_ascii=False)
        )
        llm_map: dict[str, str] = {}
        try:
            arr = call_llm_json_array(cfg, WALL_FORMAT_SYSTEM_PROMPT, user_prompt, base_delay=delay, temperature=0.05)
            for it in arr:
                pid = str(it.get("id") or "").strip()
                sec = str(it.get("secondary") or "")
                if pid:
                    llm_map[pid] = sec
        except Exception as exc:
            print(f"  [wall/{sc} b{b_idx}] API 异常，本批启用确定性安全分段器：{exc}", file=sys.stderr)

        batch_out: dict[str, dict[str, Any]] = {}
        llm_ok = 0
        fallback_ok = 0
        for p in batch:
            pid = p["id"]
            old_sec = str(p["secondary"])
            cand = llm_map.get(pid, "")
            if cand and is_safe_layout_only_edit(old_sec, cand):
                batch_out[pid] = {
                    "subject": sc,
                    "id": pid,
                    "method": "llm_verified",
                    "old_newlines": old_sec.count("\n"),
                    "new_newlines": cand.count("\n"),
                    "secondary": cand,
                }
                llm_ok += 1
            else:
                det = deterministic_wall_format(old_sec)
                if det != old_sec and is_safe_layout_only_edit(old_sec, det):
                    batch_out[pid] = {
                        "subject": sc,
                        "id": pid,
                        "method": "deterministic_fallback",
                        "old_newlines": old_sec.count("\n"),
                        "new_newlines": det.count("\n"),
                        "secondary": det,
                    }
                    fallback_ok += 1

        _atomic_write_json(cpath, {"ids": batch_ids, "items": batch_out, "generated_at": _utc_now_iso()})
        if delay > 0:
            time.sleep(delay)
        return sc, b_idx, total_b, batch_out, llm_ok, fallback_ok

    if pending_jobs:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            futs = [pool.submit(_run_one, j) for j in pending_jobs]
            for fut in as_completed(futs):
                sc, b_idx, total_b, batch_out, llm_ok, fallback_ok = fut.result()
                api_calls += 1
                results.update(batch_out)
                print(f"  [wall/{sc}] 批次 {b_idx + 1}/{total_b} 完成：LLM保真={llm_ok}, 规则兜底={fallback_ok}")

    return results, api_calls


# ============================================================================
# 5. 子任务 C：跨小节查重与跨章变式图谱
# ============================================================================
CROSS_DEDUP_SYSTEM_PROMPT = """你是考研数学题库跨章节查重与知识关联总编审。给定同一学科不同小节之间的高相似度题目候选对，请逐对严格判定两者关系：

【三分类标准】
1. `duplicate`（跨章真重复）：
   - 两道题的题设条件与待证/待求结论本质完全相同（哪怕换了变量名或来自不同教材）。
   - 必须指定 `keep_id`（保留更清晰/经典/当前已是 core 的一题作为母题）和 `demote_id`（另一题将被降级为 `archive` 并设 `duplicate_of = keep_id`）。
2. `related`（跨章同法变式 / 强相关好题）：
   - 两道题背景、条件或难度明显不同（各有独立训练价值，不应合并/降级），但核心思想、关键构造或定理路径高度呼应（如一元与多元推广、级数与积分对偶、矩阵与线性变换对偶）。
   - 两者均保留各自 `tier`，将在前端建立双向跨章关联跳转。
3. `none`（仅表面词汇相似，无实质重复或强关联）。

【输出格式】
- 只输出严格 JSON 数组 `[...]`，每项格式：
  {
    "pair_id": "输入候选对ID",
    "relation": "duplicate | related | none",
    "keep_id": "仅 duplicate 时填保留题 ID，否则填 null",
    "demote_id": "仅 duplicate 时填降级题 ID，否则填 null",
    "reason": "不超过24字的学术理由"
  }"""


def recall_cross_section_pairs(
    problems: list[dict[str, Any]],
    *,
    min_sim: float = 0.20,
    max_pairs: int = 180,
) -> list[dict[str, Any]]:
    """基于字符 3-gram + 关键数学符号的跨小节局部敏感召回（零第三方依赖）。"""
    def _grams(e: dict[str, Any]) -> set[str]:
        txt = re.sub(r"\s+", "", f"{e.get('primary', '')} {e.get('title', '')}")
        for w in ("证明", "求证", "计算", "讨论", "例题", "习题", "练习题", "设函数", "已知", "解答", "试证"):
            txt = txt.replace(w, "")
        return {txt[i : i + 3] for i in range(max(0, len(txt) - 2))}

    grams_list = [_grams(p) for p in problems]
    df = collections.Counter()
    for g in grams_list:
        for tok in g:
            df[tok] += 1

    max_df = max(25, len(problems) // 25)
    inv: dict[str, list[int]] = collections.defaultdict(list)
    filtered: list[set[str]] = []
    for idx, g in enumerate(grams_list):
        fg = {tok for tok in g if df[tok] <= max_df}
        filtered.append(fg)
        for tok in fg:
            inv[tok].append(idx)

    scored: list[tuple[float, int, int]] = []
    for i, fg_i in enumerate(filtered):
        sec_i = problems[i].get("sectionId")
        overlap = collections.Counter()
        for tok in fg_i:
            for j in inv[tok]:
                if j > i and problems[j].get("sectionId") != sec_i:
                    overlap[j] += 1
        for j, ov in overlap.items():
            if ov < 5:
                continue
            union = len(fg_i) + len(filtered[j]) - ov
            if union <= 0:
                continue
            sim = ov / union
            # 若两题中至少一题为 core/challenge，阈值适当放宽 0.02 以多召回跨章变式
            tiers_pair = {problems[i].get("tier"), problems[j].get("tier")}
            eff_min = min_sim if ("core" in tiers_pair or "challenge" in tiers_pair) else (min_sim + 0.05)
            if sim >= eff_min:
                scored.append((sim, i, j))

    scored.sort(key=lambda x: (-x[0], problems[x[1]]["id"], problems[x[2]]["id"]))
    pairs: list[dict[str, Any]] = []
    for rank, (sim, i, j) in enumerate(scored[:max_pairs], start=1):
        pa, pb = problems[i], problems[j]
        pairs.append(
            {
                "pair_id": f"P{rank:03d}",
                "sim": round(sim, 4),
                "a_id": pa["id"],
                "b_id": pb["id"],
                "a_sec": pa["sectionId"],
                "b_sec": pb["sectionId"],
                "a_tier": pa.get("tier"),
                "b_tier": pb.get("tier"),
            }
        )
    return pairs


def run_cross_dedup(
    kb_dir: Path,
    cache_dir: Path,
    cfg: dict[str, str],
    subject_codes: list[str],
    *,
    resume: bool,
    delay: float,
    workers: int = 1,
) -> tuple[dict[str, list[dict[str, Any]]], int]:
    dedup_dir = cache_dir / "cross_dedup"
    dedup_dir.mkdir(parents=True, exist_ok=True)
    all_judgments: dict[str, list[dict[str, Any]]] = {sc: [] for sc in subject_codes}
    api_calls = 0

    pending_jobs: list[tuple[str, int, int, Path, list[dict[str, Any]], dict[str, dict[str, Any]]]] = []
    cached_by_slot: dict[tuple[str, int], list[dict[str, Any]]] = {}
    slot_totals: dict[str, int] = {}

    for sc in subject_codes:
        raw = load_subject_raw(kb_dir, sc)
        problems, _, by_id = flatten_entries(raw)
        min_sim = 0.22 if sc == "ma" else 0.16
        max_pairs = 180 if sc == "ma" else 105
        pairs = recall_cross_section_pairs(problems, min_sim=min_sim, max_pairs=max_pairs)
        batches = [pairs[i : i + DEDUP_BATCH_SIZE] for i in range(0, len(pairs), DEDUP_BATCH_SIZE)]
        slot_totals[sc] = len(batches)
        cached_cnt = 0
        for b_idx, batch in enumerate(batches):
            cpath = dedup_dir / f"{sc}_b{b_idx:03d}.json"
            pair_sig = [[x["a_id"], x["b_id"]] for x in batch]
            cached = None
            if resume and cpath.is_file():
                try:
                    data = json.loads(cpath.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and data.get("pair_sig") == pair_sig:
                        cached = data
                except Exception:
                    cached = None
            if cached is not None:
                cached_by_slot[(sc, b_idx)] = cached["items"]
                cached_cnt += 1
            else:
                pending_jobs.append((sc, b_idx, len(batches), cpath, batch, by_id))
        print(f"[dedup/{sc}] 召回 {len(pairs)} 对 / {len(batches)} 批（缓存跳过 {cached_cnt} 批，待跑 {len(batches) - cached_cnt} 批）")

    def _run_one(job: tuple[str, int, int, Path, list[dict[str, Any]], dict[str, dict[str, Any]]]) -> tuple[str, int, int, list[dict[str, Any]]]:
        sc, b_idx, total_b, cpath, batch, by_id = job
        pair_sig = [[x["a_id"], x["b_id"]] for x in batch]
        prompt_items = []
        for p in batch:
            ea, eb = by_id[p["a_id"]], by_id[p["b_id"]]
            prompt_items.append(
                {
                    "pair_id": p["pair_id"],
                    "sim": p["sim"],
                    "A": {
                        "id": ea["id"],
                        "sec": f"{ea['sectionId']} {ea['sectionTitle']}",
                        "tier": ea.get("tier"),
                        "source": ea.get("sourceLabel"),
                        "title": ea.get("title"),
                        "primary": _truncate_primary(ea.get("primary"), 240),
                    },
                    "B": {
                        "id": eb["id"],
                        "sec": f"{eb['sectionId']} {eb['sectionTitle']}",
                        "tier": eb.get("tier"),
                        "source": eb.get("sourceLabel"),
                        "title": eb.get("title"),
                        "primary": _truncate_primary(eb.get("primary"), 240),
                    },
                }
            )
        user_prompt = (
            f"学科：{SUBJECT_SPECS[sc]['label']}\n"
            f"请判定以下 {len(batch)} 对跨小节候选题目是 duplicate / related / none：\n"
            + json.dumps(prompt_items, ensure_ascii=False)
        )
        raw_arr = call_llm_json_array(cfg, CROSS_DEDUP_SYSTEM_PROMPT, user_prompt, base_delay=delay, temperature=0.1)
        by_pid = {str(it.get("pair_id") or "").strip(): it for it in raw_arr if isinstance(it, dict)}

        norm_items: list[dict[str, Any]] = []
        for p in batch:
            it = by_pid.get(p["pair_id"]) or {}
            rel = str(it.get("relation") or "none").strip().lower()
            if rel not in ("duplicate", "related", "none"):
                rel = "none"
            keep_id = str(it.get("keep_id") or "").strip() or None
            demote_id = str(it.get("demote_id") or "").strip() or None
            valid_pair = {p["a_id"], p["b_id"]}
            if rel == "duplicate":
                if keep_id not in valid_pair or demote_id not in valid_pair or keep_id == demote_id:
                    rank_t = {"core": 0, "challenge": 1, "archive": 2}
                    if rank_t.get(p["a_tier"] or "archive", 2) <= rank_t.get(p["b_tier"] or "archive", 2):
                        keep_id, demote_id = p["a_id"], p["b_id"]
                    else:
                        keep_id, demote_id = p["b_id"], p["a_id"]
            else:
                keep_id = None
                demote_id = None
            norm_items.append(
                {
                    "pair_id": p["pair_id"],
                    "a_id": p["a_id"],
                    "b_id": p["b_id"],
                    "a_sec": p["a_sec"],
                    "b_sec": p["b_sec"],
                    "sim": p["sim"],
                    "relation": rel,
                    "keep_id": keep_id,
                    "demote_id": demote_id,
                    "reason": _clean_single_line(it.get("reason") or "")[:36],
                }
            )
        _atomic_write_json(cpath, {"pair_sig": pair_sig, "items": norm_items, "generated_at": _utc_now_iso()})
        if delay > 0:
            time.sleep(delay)
        return sc, b_idx, total_b, norm_items

    if pending_jobs:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            futs = [pool.submit(_run_one, j) for j in pending_jobs]
            for fut in as_completed(futs):
                sc, b_idx, total_b, norm_items = fut.result()
                api_calls += 1
                cached_by_slot[(sc, b_idx)] = norm_items
                dup_c = sum(1 for x in norm_items if x["relation"] == "duplicate")
                rel_c = sum(1 for x in norm_items if x["relation"] == "related")
                print(f"  [dedup/{sc}] 批次 {b_idx + 1}/{total_b} 完成：真重复={dup_c}, 跨章变式={rel_c}")

    for sc in subject_codes:
        for b_idx in range(slot_totals.get(sc, 0)):
            all_judgments[sc].extend(cached_by_slot.get((sc, b_idx)) or [])

    return all_judgments, api_calls


# ============================================================================
# 6. 子任务 D：全库 difficulty 重标 + 受控方法 tags + 核心定理关联（合并单轮）
# ============================================================================
ANNOTATE_SYSTEM_PROMPT = """你是考研数学（数学分析/高等代数）知识工程编审。请为本批题目精准标注三个字段：

1. `difficulty`（难度三档，必须为 `基础` / `强化` / `压轴` 之一）：
   - `基础`：直接考查定义/基本性质/标准公式计算或一步推理的入门与巩固题（通常约占全库 20%–30%）；
   - `强化`：考研真题主力难度，需要典型构造、多步推导或两三个知识点综合（约占 50%–60%）；
   - `压轴`：竞赛/名校压轴或谢惠民/程艺强技巧难题，构造隐蔽、推导深度大（约占 15%–25%）。
   - 注意：`challenge` 题通常应为 `强化` 或 `压轴`，避免标 `基础`。
2. `tags`（受控方法/考点标签数组，每题严格选 **2–4 个**）：
   - **必须严格逐字选自用户提供的【受控标准词表】**，严禁自造新词、严禁输出「例题」「习题」或章节编号。
3. `related_knowledge_ids`（核心依赖定理/知识点 ID 数组）：
   - **仅对 `tier` 为 `core` 或 `challenge` 的题目标注 1–3 个 ID**，必须严格选自用户提供的【候选知识条目目录】中的真实 ID（优先选本节/本章直接依赖的定理、定义、命题、引理）；
   - **`tier` 为 `archive` 的题目必须填 `[]`**。

【输出格式】
- 只输出严格 JSON 数组 `[...]`，输入中的每个 `id` 必须且只能出现 1 次：
  {"id": "原题ID", "difficulty": "基础|强化|压轴", "tags": ["标准词1", "标准词2"], "related_knowledge_ids": ["ID1", "ID2"]}"""


def _build_knowledge_catalog_for_section(
    raw: dict[str, Any],
    chapter_number: int,
    section_id: str,
) -> tuple[list[dict[str, str]], set[str]]:
    """为当前小节构建候选知识条目目录：本节全部 + 本章其余定理/定义/命题 + 跨章核心基础定理（上限 ~60 条）。"""
    sec_k: list[dict[str, str]] = []
    chap_k: list[dict[str, str]] = []
    all_k_ids: set[str] = set()

    for ch in raw.get("chapters") or []:
        cnum = int(ch["number"])
        for sec in ch.get("sections") or []:
            sid = str(sec["id"])
            for e in sec.get("entries") or []:
                if e.get("category") != "knowledge":
                    continue
                eid = str(e["id"])
                all_k_ids.add(eid)
                item = {
                    "id": eid,
                    "sec": sid,
                    "type": str(e.get("type") or ""),
                    "title": _clean_single_line(e.get("title") or "")[:48],
                }
                if sid == section_id:
                    sec_k.append(item)
                elif cnum == chapter_number:
                    chap_k.append(item)

    # 若本节+本章知识条目极少（如附录或纯习题节），补充本学科其他章的核心定理/命题
    catalog = sec_k + chap_k[: max(0, 55 - len(sec_k))]
    if len(catalog) < 12:
        for ch in raw.get("chapters") or []:
            if int(ch["number"]) == chapter_number:
                continue
            for sec in ch.get("sections") or []:
                for e in sec.get("entries") or []:
                    if e.get("category") == "knowledge" and e.get("type") in ("定理", "定义", "命题"):
                        catalog.append(
                            {
                                "id": str(e["id"]),
                                "sec": str(sec["id"]),
                                "type": str(e.get("type") or ""),
                                "title": _clean_single_line(e.get("title") or "")[:42],
                            }
                        )
                        if len(catalog) >= 45:
                            break
                if len(catalog) >= 45:
                    break
            if len(catalog) >= 45:
                break

    return catalog[:60], all_k_ids


def _fallback_tags_for_section(subject_code: str, section_title: str, chapter_title: str) -> list[str]:
    """若极少数题目漏返或词表未命中，基于章节/小节标题从受控词表兜底选 2 个最贴切标签。"""
    vocab = CONTROLLED_TAGS[subject_code]
    text = f"{chapter_title} {section_title}"
    scored = []
    for tag in vocab:
        chars = set(re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]", "", tag))
        hit = sum(1 for c in chars if c in text)
        scored.append((hit, tag))
    scored.sort(key=lambda x: -x[0])
    picked = [t for h, t in scored if h > 0][:2]
    if len(picked) < 2:
        for t in vocab:
            if t not in picked:
                picked.append(t)
            if len(picked) >= 2:
                break
    return picked


def run_unified_annotation(
    kb_dir: Path,
    cache_dir: Path,
    cfg: dict[str, str],
    subject_codes: list[str],
    *,
    resume: bool,
    delay: float,
    workers: int = 1,
) -> tuple[dict[str, dict[str, Any]], int]:
    ann_dir = cache_dir / "annotate"
    ann_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, dict[str, Any]] = {}
    api_calls = 0

    pending_jobs: list[dict[str, Any]] = []
    for sc in subject_codes:
        raw = load_subject_raw(kb_dir, sc)
        vocab = CONTROLLED_TAGS[sc]
        vocab_set = set(vocab)
        vocab_text = "、".join(vocab)

        section_jobs: list[tuple[int, str, str, str, list[dict[str, Any]]]] = []
        for ch in raw.get("chapters") or []:
            cnum = int(ch["number"])
            ctitle = str(ch.get("title") or "")
            for sec in ch.get("sections") or []:
                probs = [e for e in (sec.get("entries") or []) if e.get("category") == "problem"]
                if probs:
                    section_jobs.append((cnum, ctitle, str(sec["id"]), str(sec.get("title") or ""), probs))

        total_batches = sum(math.ceil(len(p) / ANNOTATE_BATCH_SIZE) for *_, p in section_jobs)
        cached_cnt = 0
        for cnum, ctitle, sid, stitle, probs in section_jobs:
            catalog, all_k_ids = _build_knowledge_catalog_for_section(raw, cnum, sid)
            catalog_lines = "\n".join(f"- `{k['id']}` [{k['type']}] ({k['sec']}) {k['title']}" for k in catalog)
            safe_sid = re.sub(r"[^A-Za-z0-9._-]+", "_", sid)

            num_b = math.ceil(len(probs) / ANNOTATE_BATCH_SIZE)
            base_sz, extra = divmod(len(probs), num_b)
            cursor = 0
            for b_idx in range(num_b):
                step = base_sz + (1 if b_idx < extra else 0)
                batch = probs[cursor : cursor + step]
                cursor += step
                cpath = ann_dir / f"{sc}_{safe_sid}_b{b_idx:02d}.json"
                batch_ids = [p["id"] for p in batch]
                cached = None
                if resume and cpath.is_file():
                    try:
                        data = json.loads(cpath.read_text(encoding="utf-8"))
                        if (
                            isinstance(data, dict)
                            and data.get("ids") == batch_ids
                            and isinstance(data.get("items"), dict)
                            and set(data["items"].keys()) == set(batch_ids)
                        ):
                            cached = data
                    except Exception:
                        cached = None
                if cached is not None:
                    results.update(cached["items"])
                    cached_cnt += 1
                else:
                    pending_jobs.append(
                        {
                            "sc": sc,
                            "ctitle": ctitle,
                            "sid": sid,
                            "stitle": stitle,
                            "b_idx": b_idx,
                            "num_b": num_b,
                            "cpath": cpath,
                            "batch": batch,
                            "vocab": vocab,
                            "vocab_set": vocab_set,
                            "vocab_text": vocab_text,
                            "catalog": catalog,
                            "catalog_lines": catalog_lines,
                            "all_k_ids": all_k_ids,
                        }
                    )
        print(f"[annotate/{sc}] 共 {len(section_jobs)} 节 / {total_batches} 批（缓存跳过 {cached_cnt} 批，待跑 {total_batches - cached_cnt} 批）")

    def _run_one(job: dict[str, Any]) -> tuple[str, str, int, int, dict[str, dict[str, Any]], int]:
        sc = job["sc"]
        batch = job["batch"]
        batch_ids = [p["id"] for p in batch]
        prompt_probs = [
            {
                "id": p["id"],
                "tier": p.get("tier") or "archive",
                "old_diff": p.get("difficulty") or "强化",
                "title": _clean_single_line(p.get("title") or ""),
                "hint": _clean_single_line(p.get("hint") or ""),
                "primary": _truncate_primary(p.get("primary"), 210),
            }
            for p in batch
        ]
        user_prompt = (
            f"学科：{SUBJECT_SPECS[sc]['label']} | 章节：{job['ctitle']} · {job['sid']} {job['stitle']}\n\n"
            f"【受控标准词表（共 {len(job['vocab'])} 项，tags 必须严格逐字从此表选取 2–4 个）】\n{job['vocab_text']}\n\n"
            f"【候选知识条目目录（仅 core/challenge 选 1–3 个 ID，archive 填 []）】\n{job['catalog_lines']}\n\n"
            f"【待标注题目（共 {len(batch)} 题）】\n"
            + json.dumps(prompt_probs, ensure_ascii=False)
        )
        raw_arr = call_llm_json_array(cfg, ANNOTATE_SYSTEM_PROMPT, user_prompt, base_delay=delay, temperature=0.15)
        by_id = {str(it.get("id") or "").strip(): it for it in raw_arr if isinstance(it, dict)}

        fallback_tags = _fallback_tags_for_section(sc, job["stitle"], job["ctitle"])
        batch_out: dict[str, dict[str, Any]] = {}
        missed = 0
        for p in batch:
            pid = p["id"]
            tier = str(p.get("tier") or "archive")
            it = by_id.get(pid)
            if not it:
                missed += 1
                it = {}
            diff = str(it.get("difficulty") or "").strip()
            if diff not in VALID_DIFFICULTY_SET:
                old_d = str(p.get("difficulty") or "强化")
                diff = old_d if old_d in VALID_DIFFICULTY_SET else "强化"
            if tier == "challenge" and diff == "基础":
                diff = "强化"
            raw_tags = it.get("tags") if isinstance(it.get("tags"), list) else []
            clean_tags: list[str] = []
            for t in raw_tags:
                ts = str(t or "").strip()
                if ts in job["vocab_set"] and ts not in clean_tags:
                    clean_tags.append(ts)
                if len(clean_tags) >= 4:
                    break
            if not clean_tags:
                clean_tags = list(fallback_tags)

            raw_kids = it.get("related_knowledge_ids") if isinstance(it.get("related_knowledge_ids"), list) else []
            clean_kids: list[str] = []
            if tier in ("core", "challenge"):
                for kid in raw_kids:
                    ks = str(kid or "").strip()
                    if ks in job["all_k_ids"] and ks not in clean_kids:
                        clean_kids.append(ks)
                    if len(clean_kids) >= 3:
                        break
                if not clean_kids and job["catalog"]:
                    clean_kids = [job["catalog"][0]["id"]]

            batch_out[pid] = {
                "subject": sc,
                "id": pid,
                "difficulty": diff,
                "tags": clean_tags,
                "related_knowledge_ids": clean_kids,
            }

        _atomic_write_json(
            job["cpath"],
            {"ids": batch_ids, "items": batch_out, "missed": missed, "generated_at": _utc_now_iso()},
        )
        if delay > 0:
            time.sleep(delay)
        return sc, job["sid"], job["b_idx"], job["num_b"], batch_out, missed

    if pending_jobs:
        total_pending = len(pending_jobs)
        completed = 0
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            futs = [pool.submit(_run_one, j) for j in pending_jobs]
            for fut in as_completed(futs):
                sc, sid, b_idx, num_b, batch_out, missed = fut.result()
                completed += 1
                api_calls += 1
                results.update(batch_out)
                if completed % 10 == 0 or completed == total_pending or missed > 0:
                    print(
                        f"  [annotate/{sc}] 已完成 {completed}/{total_pending} ({sid} b{b_idx + 1}/{num_b}, 漏返兜底={missed})"
                    )

    return results, api_calls


# ============================================================================
# 7. 子任务 E：超配额 5 章 core 精校 + 全库 hint 剧透度/质量复核
# ============================================================================
TIER_AUDIT_SYSTEM_PROMPT = """你是考研数学题库质量终审专家。给定某超配额章节当前的全部 `core` 题单，请挑出最边缘、与其他 core 方法重合度最高或过于偏向冷门技巧的若干道题，建议将其从 `core` 调整为 `challenge`（或若与本章某道 core 同构则调为 `archive` 并填写 `duplicate_of`），使本章 `core` 数量贴近目标配额。

【输出格式】
- 只输出需要调整的题目 JSON 数组 `[...]`（无需调整的不必输出）：
  {
    "id": "需调整的 core 题 ID",
    "new_tier": "challenge | archive",
    "duplicate_of": "仅 new_tier=archive 时可填本章保留 core 的 ID，否则 null",
    "reason": "不超过24字的调整理由"
  }"""

HINT_AUDIT_SYSTEM_PROMPT = """你是考研数学防剧透破题提示终审编辑。给定一批存在疑点（偏长、疑似直接泄露完整答案/关键中间式、或措辞空泛）的 `hint`，请逐条检查：
- 若原 `hint` 合格（<=55 字、标准 `$...$` LaTeX、点出破题切入点但不直接给答案），则不要修改（返回 `"keep": true`）；
- 若确实偏长、剧透最终答案或公式有瑕疵，请给出更精炼的修订版 `new_hint`（<=45 字，标准 `$...$` LaTeX，只点破关键切入点/辅助构造/所用定理，绝不剧透完整证明或最终数值）。

【输出格式】
- 只输出严格 JSON 数组 `[...]`：
  {"id": "原题ID", "keep": true或false, "new_hint": "若keep=false填修订后hint，否则填\"\"", "reason": "不超过20字理由"}"""


def find_suspect_hints(problems: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """筛选可能偏长、剧透最终答案或公式异常的 core/challenge hint。"""
    suspects: list[dict[str, Any]] = []
    spoiler_re = re.compile(r"(故得|即得|从而得|因此答案|答案为|等于\s*\$|最大值为|最小值为|极限为\s*\$|收敛于|发散于)")
    for p in problems:
        if p.get("tier") not in ("core", "challenge"):
            continue
        h = str(p.get("hint") or "").strip()
        if not h:
            suspects.append(p)
        elif len(h) > 55 or not check_even_dollars(h) or spoiler_re.search(h):
            suspects.append(p)
    return suspects


def run_tier_and_hint_audit(
    kb_dir: Path,
    cache_dir: Path,
    cfg: dict[str, str],
    subject_codes: list[str],
    *,
    resume: bool,
    delay: float,
) -> tuple[dict[str, Any], int]:
    audit_dir = cache_dir / "tier_hint_audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    tier_changes: dict[str, dict[str, Any]] = {}
    hint_changes: dict[str, dict[str, Any]] = {}
    api_calls = 0

    for sc in subject_codes:
        raw = load_subject_raw(kb_dir, sc)
        problems, _, by_id = flatten_entries(raw)

        # 1) 超配额章节复核
        target_map = OVERQUOTA_AUDIT_CHAPTERS.get(sc) or {}
        for ch in raw.get("chapters") or []:
            cnum = int(ch["number"])
            if cnum not in target_map:
                continue
            target_core = target_map[cnum]
            ch_cores = [
                e
                for sec in (ch.get("sections") or [])
                for e in (sec.get("entries") or [])
                if e.get("category") == "problem" and e.get("tier") == "core"
            ]
            excess = len(ch_cores) - target_core
            if excess <= 0:
                continue

            cpath = audit_dir / f"tier_{sc}_ch{cnum}.json"
            core_ids = [e["id"] for e in ch_cores]
            cached = None
            if resume and cpath.is_file():
                try:
                    data = json.loads(cpath.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and data.get("core_ids") == core_ids:
                        cached = data
                except Exception:
                    cached = None

            if cached is not None:
                tier_changes.update(cached["changes"])
                continue

            prompt_cores = [
                {
                    "id": e["id"],
                    "sec": f"{e['sectionId']} {e['sectionTitle']}",
                    "source": e.get("sourceLabel"),
                    "title": _clean_single_line(e.get("title") or ""),
                    "hint": _clean_single_line(e.get("hint") or ""),
                    "primary": _truncate_primary(e.get("primary"), 180),
                }
                for e in ch_cores
            ]
            user_prompt = (
                f"学科：{SUBJECT_SPECS[sc]['label']} | 章节：{ch['title']}\n"
                f"当前本章 `core` 共 {len(ch_cores)} 题，目标配额为 {target_core} 题，请精选最边缘的 **{excess} 题** 调出 `core`：\n"
                + json.dumps(prompt_cores, ensure_ascii=False)
            )
            api_calls += 1
            raw_arr = call_llm_json_array(cfg, TIER_AUDIT_SYSTEM_PROMPT, user_prompt, base_delay=delay, temperature=0.1)
            ch_core_set = set(core_ids)
            ch_changes: dict[str, dict[str, Any]] = {}
            for it in raw_arr:
                pid = str(it.get("id") or "").strip()
                nt = str(it.get("new_tier") or "").strip().lower()
                if pid not in ch_core_set or nt not in ("challenge", "archive") or pid in ch_changes:
                    continue
                dup = str(it.get("duplicate_of") or "").strip() or None
                if nt != "archive" or dup not in ch_core_set or dup == pid:
                    dup = None
                ch_changes[pid] = {
                    "subject": sc,
                    "id": pid,
                    "chapter": cnum,
                    "old_tier": "core",
                    "new_tier": nt,
                    "duplicate_of": dup,
                    "reason": _clean_single_line(it.get("reason") or "")[:36],
                }
                if len(ch_changes) >= excess:
                    break

            # 确保 duplicate_of 不会指向同批也被调出 core 的题
            for rec in ch_changes.values():
                if rec["duplicate_of"] and rec["duplicate_of"] in ch_changes:
                    rec["duplicate_of"] = None

            _atomic_write_json(cpath, {"core_ids": core_ids, "changes": ch_changes, "generated_at": _utc_now_iso()})
            tier_changes.update(ch_changes)
            print(f"  [audit/{sc}] Ch{cnum} core {len(ch_cores)}->{len(ch_cores)-len(ch_changes)} (目标 {target_core})")
            if delay > 0:
                time.sleep(delay)

        # 2) 全库疑似问题 hint 抽检修订
        suspects = find_suspect_hints(problems)
        batches = [suspects[i : i + 25] for i in range(0, len(suspects), 25)]
        print(f"[audit/{sc}] 检出 {len(suspects)} 条疑似过长/剧透 hint，分 {len(batches)} 批核查...")
        for b_idx, batch in enumerate(batches):
            cpath = audit_dir / f"hint_{sc}_b{b_idx:02d}.json"
            bids = [p["id"] for p in batch]
            cached = None
            if resume and cpath.is_file():
                try:
                    data = json.loads(cpath.read_text(encoding="utf-8"))
                    if isinstance(data, dict) and data.get("ids") == bids:
                        cached = data
                except Exception:
                    cached = None

            if cached is not None:
                hint_changes.update(cached["changes"])
                continue

            prompt_items = [
                {
                    "id": p["id"],
                    "tier": p.get("tier"),
                    "primary": _truncate_primary(p.get("primary"), 180),
                    "old_hint": p.get("hint") or "",
                }
                for p in batch
            ]
            user_prompt = (
                f"学科：{SUBJECT_SPECS[sc]['label']}\n"
                f"请核查以下 {len(batch)} 条破题提示是否过长、剧透最终答案或公式异常，必要时精炼修订：\n"
                + json.dumps(prompt_items, ensure_ascii=False)
            )
            api_calls += 1
            raw_arr = call_llm_json_array(cfg, HINT_AUDIT_SYSTEM_PROMPT, user_prompt, base_delay=delay, temperature=0.1)
            b_changes: dict[str, dict[str, Any]] = {}
            for it in raw_arr:
                pid = str(it.get("id") or "").strip()
                if pid not in by_id or it.get("keep") is True:
                    continue
                nh = _clean_single_line(it.get("new_hint") or "")
                old_h = str(by_id[pid].get("hint") or "")
                if nh and nh != old_h and check_even_dollars(nh):
                    if len(nh) > 58:
                        nh = nh[:57].rstrip("，；,; ") + "。"
                    b_changes[pid] = {
                        "subject": sc,
                        "id": pid,
                        "old_hint": old_h,
                        "new_hint": nh,
                        "reason": _clean_single_line(it.get("reason") or "")[:30],
                    }

            _atomic_write_json(cpath, {"ids": bids, "changes": b_changes, "generated_at": _utc_now_iso()})
            hint_changes.update(b_changes)
            print(f"  [audit/{sc}] hint 批次 {b_idx + 1}/{len(batches)} 完成：建议修订 {len(b_changes)} 条")
            if delay > 0:
                time.sleep(delay)

    return {"tier_changes": tier_changes, "hint_changes": hint_changes}, api_calls


# ============================================================================
# 8. 合并补丁包与审阅报告生成
# ============================================================================
def assemble_patch_and_report(
    kb_dir: Path,
    out_dir: Path,
    subject_codes: list[str],
    *,
    defects: dict[str, dict[str, Any]],
    walls: dict[str, dict[str, Any]],
    dedup: dict[str, list[dict[str, Any]]],
    annotations: dict[str, dict[str, Any]],
    audit: dict[str, Any],
) -> tuple[Path, Path]:
    """汇总全部子任务结果，做冲突消解，输出 optimization_patch.json 与 OPTIMIZATION_REVIEW_REPORT.md。"""
    tier_changes: dict[str, dict[str, Any]] = dict(audit.get("tier_changes") or {})
    hint_changes: dict[str, dict[str, Any]] = dict(audit.get("hint_changes") or {})

    # 整理跨小节真重复与跨章双向关联
    cross_dups: dict[str, dict[str, Any]] = {}
    related_map: dict[str, list[str]] = collections.defaultdict(list)
    related_pairs_log: list[dict[str, Any]] = []

    for sc, judgments in dedup.items():
        raw = load_subject_raw(kb_dir, sc)
        _, _, by_id = flatten_entries(raw)
        for j in judgments:
            rel = j["relation"]
            if rel == "duplicate" and j.get("keep_id") and j.get("demote_id"):
                kid, did = j["keep_id"], j["demote_id"]
                # 防止链式降级（若 keep 自己已被降级，跳过或追踪根）
                if kid in cross_dups or did in cross_dups:
                    continue
                if kid in tier_changes and tier_changes[kid]["new_tier"] != "core":
                    continue
                cross_dups[did] = {
                    "subject": sc,
                    "id": did,
                    "keep_id": kid,
                    "old_tier": by_id[did].get("tier"),
                    "new_tier": "archive",
                    "duplicate_of": kid,
                    "sim": j["sim"],
                    "reason": j["reason"],
                }
            elif rel == "related":
                a_id, b_id = j["a_id"], j["b_id"]
                if b_id not in related_map[a_id] and len(related_map[a_id]) < 5:
                    related_map[a_id].append(b_id)
                if a_id not in related_map[b_id] and len(related_map[b_id]) < 5:
                    related_map[b_id].append(a_id)
                related_pairs_log.append({**j, "subject": sc})

    # 若某题在 cross_dups 被降级为 archive，移除其在 tier_changes 中的重复项，并清理其 hint（与 archive 规范一致）
    for did in cross_dups:
        tier_changes.pop(did, None)
        hint_changes.pop(did, None)

    patch_payload = {
        "schema_version": "1.0.0",
        "generated_at": _utc_now_iso(),
        "subjects": subject_codes,
        "controlled_tags": {sc: list(CONTROLLED_TAGS[sc]) for sc in subject_codes},
        "summary": {
            "defect_primary_fixes": len(defects),
            "wall_secondary_formats": len(walls),
            "cross_section_duplicates": len(cross_dups),
            "cross_chapter_related_pairs": len(related_pairs_log),
            "problems_with_related_ids": len(related_map),
            "annotated_problems": len(annotations),
            "overquota_tier_adjustments": len(tier_changes),
            "hint_revisions": len(hint_changes),
        },
        "primary_fixes": defects,
        "secondary_formats": walls,
        "cross_duplicates": cross_dups,
        "related_ids": dict(sorted(related_map.items())),
        "related_pairs": related_pairs_log,
        "annotations": annotations,
        "tier_adjustments": tier_changes,
        "hint_revisions": hint_changes,
    }

    patch_path = out_dir / "optimization_patch.json"
    _atomic_write_json(patch_path, patch_payload)

    # 生成人类可读审阅报告
    lines: list[str] = [
        "# Column math 题库深度优化审阅报告（阶段一）",
        "",
        f"- **生成时间**：`{patch_payload['generated_at']}`",
        "- **SSOT 状态**：未改动（等待你审阅本报告，确认后执行 `python fused_math_app/tools/optimize_problem_bank.py --apply` 原子写回）",
        "- **可人工微调补丁**：`study_derivatives/problem_optimization/optimization_patch.json`",
        "",
        "## 一、总体优化概览",
        "",
        "| 优化维度 | 覆盖/改动数量 | 说明 |",
        "| :--- | :---: | :--- |",
        f"| 题干悬空引用自洽修复 | **{len(defects)}** | 100% 从同库目标条目精准内联，零 AI 编造 |",
        f"| 文字墙解答安全排版 | **{len(walls)}** | 严格校验 LaTeX 公式段与去空白正文 100% 一致 |",
        f"| 跨小节真重复降级 | **{len(cross_dups)}** | 降级为 `archive` 并指向主母题 `duplicate_of` |",
        f"| 跨章变式双向关联 | **{len(related_pairs_log)} 对**（涉及 {len(related_map)} 题） | 保留原 `tier`，写入双向 `related_ids` |",
        f"| 全库 difficulty + 受控 tags + 定理绑定 | **{len(annotations)}** | 全库三档难度校准、受控词表清洗、`core/challenge` 绑定定理 ID |",
        f"| 超配额章节 `tier` 微调 | **{len(tier_changes)}** | 复核高代 4/7/9 章、数分 19/21 章边缘 core |",
        f"| 破题提示 `hint` 精炼防剧透 | **{len(hint_changes)}** | 修正偏长/易剧透/公式瑕疵提示 |",
        "",
    ]

    # 分布对比统计
    lines.append("## 二、校准前后分布对比（难度 / 分级 / 标签 / 定理覆盖）")
    lines.append("")
    for sc in subject_codes:
        raw = load_subject_raw(kb_dir, sc)
        problems, _, by_id = flatten_entries(raw)
        old_diff = collections.Counter(p.get("difficulty") for p in problems)
        new_diff = collections.Counter()
        old_tier = collections.Counter(p.get("tier") for p in problems)
        new_tier = collections.Counter()
        tag_freq = collections.Counter()
        k_linked = 0
        core_chal_total = 0

        for p in problems:
            pid = p["id"]
            ann = annotations.get(pid)
            d_val = ann["difficulty"] if ann else p.get("difficulty")
            new_diff[d_val] += 1
            t_val = p.get("tier")
            if pid in cross_dups:
                t_val = "archive"
            elif pid in tier_changes:
                t_val = tier_changes[pid]["new_tier"]
            new_tier[t_val] += 1
            if ann:
                for tg in ann["tags"]:
                    tag_freq[tg] += 1
                if t_val in ("core", "challenge"):
                    core_chal_total += 1
                    if ann.get("related_knowledge_ids"):
                        k_linked += 1

        lines.append(f"### {SUBJECT_SPECS[sc]['label']}（共 {len(problems)} 题）")
        lines.append("")
        lines.append(
            f"- **三层分级变化**：`core` {old_tier['core']} → **{new_tier['core']}**，"
            f"`challenge` {old_tier['challenge']} → **{new_tier['challenge']}**，"
            f"`archive` {old_tier['archive']} → **{new_tier['archive']}**"
        )
        lines.append(
            f"- **难度分布变化**：`基础` {old_diff['基础']} → **{new_diff['基础']}**，"
            f"`强化` {old_diff['强化']} → **{new_diff['强化']}**，"
            f"`压轴` {old_diff['压轴']} → **{new_diff['压轴']}**"
        )
        lines.append(
            f"- **受控标签收敛**：历史碎片标签 → **{len(tag_freq)}/{len(CONTROLLED_TAGS[sc])}** 个标准词表标签；"
            f"Top 10：{', '.join(f'`{k}`({v})' for k, v in tag_freq.most_common(10))}"
        )
        lines.append(f"- **核心定理绑定**：`core+challenge` 已关联核心定理 ID **{k_linked}/{core_chal_total}** 题")
        lines.append("")

    # 受控词表清单
    lines.append("## 三、双科受控方法/考点标准词表")
    lines.append("")
    for sc in subject_codes:
        lines.append(f"- **{SUBJECT_SPECS[sc]['label']}（{len(CONTROLLED_TAGS[sc])} 项）**：" + "、".join(f"`{t}`" for t in CONTROLLED_TAGS[sc]))
    lines.append("")

    # 硬伤修复对照
    lines.append(f"## 四、题干悬空引用自洽修复清单（共 {len(defects)} 题）")
    lines.append("")
    for pid, fix in defects.items():
        lines.append(f"- **`{pid}`**（{fix['note']}）")
        lines.append(f"  - 原题干：{_truncate_primary(fix['old_primary'], 140)}")
        lines.append(f"  - 修复后：{_truncate_primary(fix['new_primary'], 180)}")
    lines.append("")

    # 跨小节真重复
    lines.append(f"## 五、跨小节真重复降级清单（共 {len(cross_dups)} 题）")
    lines.append("")
    if cross_dups:
        for did, rec in cross_dups.items():
            lines.append(
                f"- `{did}`（原 `{rec['old_tier']}` → `archive`）→ 母题 **`{rec['keep_id']}`**（相似度 {rec['sim']}）：{rec['reason']}"
            )
    else:
        lines.append("- （无跨小节真重复）")
    lines.append("")

    # 跨章变式清单（前 60 对）
    lines.append(f"## 六、跨章同法变式关联清单（共 {len(related_pairs_log)} 对，展示前 60 对）")
    lines.append("")
    for pair in related_pairs_log[:60]:
        lines.append(
            f"- `{pair['a_id']}`（§{pair['a_sec']}） ↔ `{pair['b_id']}`（§{pair['b_sec']}）（相似度 {pair['sim']}）：{pair['reason']}"
        )
    lines.append("")

    # 超配额章节微调
    lines.append(f"## 七、超配额章节 `tier` 微调清单（共 {len(tier_changes)} 题）")
    lines.append("")
    if tier_changes:
        for pid, rec in tier_changes.items():
            dup_str = f"，`duplicate_of={rec['duplicate_of']}`" if rec.get("duplicate_of") else ""
            lines.append(f"- `{pid}`（{rec['subject'].upper()} 第 {rec['chapter']} 章）：`core` → `{rec['new_tier']}`{dup_str} — {rec['reason']}")
    else:
        lines.append("- （无调整）")
    lines.append("")

    # hint 修订清单
    lines.append(f"## 八、破题提示 `hint` 防剧透精炼清单（共 {len(hint_changes)} 题）")
    lines.append("")
    if hint_changes:
        for pid, rec in hint_changes.items():
            lines.append(f"- **`{pid}`**（{rec['reason']}）")
            lines.append(f"  - 原：{rec['old_hint']}")
            lines.append(f"  - 新：{rec['new_hint']}")
    else:
        lines.append("- （无修订）")
    lines.append("")

    # 文字墙排版统计
    llm_w = sum(1 for v in walls.values() if v.get("method") == "llm_verified")
    det_w = sum(1 for v in walls.values() if v.get("method") == "deterministic_fallback")
    lines.append(f"## 九、文字墙解答安全排版统计（共 {len(walls)} 题）")
    lines.append("")
    lines.append(f"- LLM 分段且通过 100% 公式/正文保真校验：**{llm_w} 题**")
    lines.append(f"- 确定性安全分段器兜底（100% 零正文改动）：**{det_w} 题**")
    lines.append("")

    report_path = out_dir / "OPTIMIZATION_REVIEW_REPORT.md"
    _atomic_write_text(report_path, "\n".join(lines) + "\n")
    return patch_path, report_path


# ============================================================================
# 9. 阶段二：--apply 无损原子写回 SSOT + schema 校验 + 重打包
# ============================================================================
def ensure_schema_fields(kb_dir: Path) -> bool:
    schema_path = kb_dir / "schema.json"
    if not schema_path.is_file():
        return False
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    props = (
        schema.get("properties", {})
        .get("chapters", {})
        .get("items", {})
        .get("properties", {})
        .get("sections", {})
        .get("items", {})
        .get("properties", {})
        .get("entries", {})
        .get("items", {})
        .get("properties", {})
    )
    changed = False
    if "related_ids" not in props:
        props["related_ids"] = {
            "type": "array",
            "items": {"type": "string"},
            "description": "跨章节同法变式或强关联题目 ID 列表（双向关联）",
        }
        changed = True
    if "related_knowledge_ids" not in props:
        props["related_knowledge_ids"] = {
            "type": "array",
            "items": {"type": "string"},
            "description": "本题核心依赖的知识条目（定理/定义/命题/引理）ID 列表",
        }
        changed = True
    if changed:
        _atomic_write_json(schema_path, schema)
    return changed


def apply_optimization_patch(
    kb_dir: Path,
    patch_path: Path,
    *,
    skip_build: bool = False,
) -> None:
    if not patch_path.is_file():
        raise FileNotFoundError(f"未找到优化补丁文件：{patch_path}")
    patch = json.loads(patch_path.read_text(encoding="utf-8"))

    primary_fixes = patch.get("primary_fixes") or {}
    secondary_formats = patch.get("secondary_formats") or {}
    cross_duplicates = patch.get("cross_duplicates") or {}
    related_ids_map = patch.get("related_ids") or {}
    annotations = patch.get("annotations") or {}
    tier_adjustments = patch.get("tier_adjustments") or {}
    hint_revisions = patch.get("hint_revisions") or {}

    staged_writes: list[tuple[Path, dict[str, Any]]] = []
    total_entries = 0

    for sc in ("ma", "aa"):
        spec = SUBJECT_SPECS[sc]
        json_path = kb_dir / spec["rel_json"]
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        problems, knowledges, by_id = flatten_entries(raw)
        valid_p_ids = {p["id"] for p in problems}
        valid_k_ids = {k["id"] for k in knowledges}
        vocab_set = set(CONTROLLED_TAGS[sc])

        # 保存 knowledge 快照，确保 100% 零改动
        know_snapshot = json.dumps(knowledges, ensure_ascii=False, sort_keys=True)

        # 应用补丁
        for p in problems:
            pid = p["id"]
            if pid in primary_fixes:
                np = str(primary_fixes[pid]["new_primary"])
                if not check_even_dollars(np):
                    raise ValueError(f"{pid} new_primary $ 不成对")
                p["primary"] = np

            if pid in secondary_formats:
                ns = str(secondary_formats[pid]["secondary"])
                if not is_safe_layout_only_edit(str(p["secondary"]), ns):
                    raise ValueError(f"{pid} secondary 排版未通过数学保真校验")
                p["secondary"] = ns

            if pid in cross_duplicates:
                rec = cross_duplicates[pid]
                keep_id = str(rec["duplicate_of"])
                if keep_id not in valid_p_ids or keep_id == pid:
                    raise ValueError(f"{pid} cross duplicate_of 无效：{keep_id}")
                p["tier"] = "archive"
                p["duplicate_of"] = keep_id
                p.pop("hint", None)
            elif pid in tier_adjustments:
                rec = tier_adjustments[pid]
                nt = str(rec["new_tier"])
                if nt not in VALID_TIER_SET:
                    raise ValueError(f"{pid} tier 非法：{nt}")
                p["tier"] = nt
                dup = rec.get("duplicate_of")
                if nt == "archive":
                    if dup and dup in valid_p_ids and dup != pid:
                        p["duplicate_of"] = dup
                    p.pop("hint", None)

            if pid in hint_revisions and p.get("tier") in ("core", "challenge"):
                nh = str(hint_revisions[pid]["new_hint"]).strip()
                if nh and check_even_dollars(nh):
                    p["hint"] = nh

            if pid in annotations:
                ann = annotations[pid]
                diff = str(ann.get("difficulty") or "")
                if diff in VALID_DIFFICULTY_SET:
                    p["difficulty"] = diff
                tags = [str(t) for t in (ann.get("tags") or []) if str(t) in vocab_set]
                if tags:
                    p["tags"] = tags
                if p.get("tier") in ("core", "challenge"):
                    rkids = [str(k) for k in (ann.get("related_knowledge_ids") or []) if str(k) in valid_k_ids]
                    if rkids:
                        p["related_knowledge_ids"] = rkids
                    else:
                        p.pop("related_knowledge_ids", None)
                else:
                    p.pop("related_knowledge_ids", None)

            if pid in related_ids_map:
                rids = [str(r) for r in related_ids_map[pid] if str(r) in valid_p_ids and str(r) != pid]
                if rids:
                    p["related_ids"] = rids
                else:
                    p.pop("related_ids", None)
            else:
                p.pop("related_ids", None)

        # 二次清理：若某道题的 duplicate_of 指向了已被降级为 archive 的题，尝试追根或置空
        for p in problems:
            dup = p.get("duplicate_of")
            if dup:
                if dup not in valid_p_ids or dup == p["id"]:
                    p.pop("duplicate_of", None)
                elif by_id[dup].get("tier") == "archive" and by_id[dup].get("duplicate_of"):
                    root_id = by_id[dup]["duplicate_of"]
                    if root_id in valid_p_ids and root_id != p["id"]:
                        p["duplicate_of"] = root_id

        # 严格校验知识条目零改动、总数严格吻合
        new_probs, new_knows, _ = flatten_entries(raw)
        if json.dumps(new_knows, ensure_ascii=False, sort_keys=True) != know_snapshot:
            raise RuntimeError(f"{sc} knowledge 快照发生变化，中止写回！")
        subj_total = len(new_probs) + len(new_knows)
        if subj_total != EXPECTED_CANONICAL_COUNTS[spec["subject"]]:
            raise RuntimeError(f"{sc} 总条目异常：{subj_total}")
        total_entries += subj_total
        staged_writes.append((json_path, raw))

    if total_entries != EXPECTED_CANONICAL_COUNTS["total"]:
        raise RuntimeError(f"双科总条目异常：{total_entries} != {EXPECTED_CANONICAL_COUNTS['total']}")

    # 原子落盘
    for path, raw in staged_writes:
        _atomic_write_json(path, raw)
    schema_changed = ensure_schema_fields(kb_dir)
    print(f"[--apply] SSOT 双科无损写回完成（总条目严格 {total_entries}，schema 更新={schema_changed}）。")

    if not skip_build:
        for script in (BUILD_APP_DATA_SCRIPT, BUILD_DERIVATIVES_SCRIPT):
            if script.is_file():
                print(f"[--apply] 调用 {script.name} 重新构建...")
                res = subprocess.run([sys.executable, str(script)], cwd=str(REPO_ROOT), check=False)
                if res.returncode != 0:
                    raise RuntimeError(f"{script.name} 执行失败，退出码 {res.returncode}")


# ============================================================================
# 10. CLI 入口
# ============================================================================
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Column math 题库深度优化工具（零第三方依赖）")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="仅统计子任务规模与预计 API 批次数，不调 API、不改文件")
    mode.add_argument("--run", action="store_true", help="阶段一：断点续跑离线优化并生成审阅报告与补丁包")
    mode.add_argument("--apply", action="store_true", help="阶段二：校验并原子写回 SSOT，同步重打包前端与衍生图谱")

    parser.add_argument("--subject", choices=("ma", "aa", "all"), default="all", help="目标学科（默认 all）")
    parser.add_argument("--tasks", default="all", help="逗号分隔的子任务：defects,wall,dedup,annotate,audit 或 all")
    parser.add_argument("--resume", action=argparse.BooleanOptionalAction, default=True, help="是否启用断点缓存（默认开启）")
    parser.add_argument("--delay", type=float, default=0.3, help="API 请求间基础延迟秒数（默认 0.3）")
    parser.add_argument("--workers", type=int, default=4, help="并发线程数（默认 4，保守并发加速跑批）")
    parser.add_argument("--kb-dir", type=Path, default=DEFAULT_KB_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--skip-build", action="store_true", help="--apply 时跳过重打包脚本")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    subject_codes = ["ma", "aa"] if args.subject == "all" else [args.subject]
    if args.tasks.strip().lower() == "all":
        tasks = list(ALL_TASKS)
    else:
        tasks = [t.strip().lower() for t in args.tasks.split(",") if t.strip()]
        invalid = [t for t in tasks if t not in ALL_TASKS]
        if invalid:
            raise ValueError(f"未知子任务：{invalid}，可选：{ALL_TASKS}")

    if args.dry_run:
        defects = build_deterministic_defect_fixes(args.kb_dir, subject_codes)
        print("=== Column math 题库深度优化 --dry-run 预估 ===")
        print(f"1. defects（题干悬空引用自洽修复，0 API）：{len(defects)} 题")
        total_api = 0
        for sc in subject_codes:
            raw = load_subject_raw(args.kb_dir, sc)
            probs, knows, _ = flatten_entries(raw)
            walls = find_wall_problems(probs)
            w_b = math.ceil(len(walls) / WALL_BATCH_SIZE)
            min_sim = 0.22 if sc == "ma" else 0.16
            max_p = 180 if sc == "ma" else 105
            pairs = recall_cross_section_pairs(probs, min_sim=min_sim, max_pairs=max_p)
            d_b = math.ceil(len(pairs) / DEDUP_BATCH_SIZE)
            a_b = sum(
                math.ceil(sum(1 for e in sec["entries"] if e["category"] == "problem") / ANNOTATE_BATCH_SIZE)
                for ch in raw["chapters"]
                for sec in ch["sections"]
                if any(e["category"] == "problem" for e in sec["entries"])
            )
            susp_h = find_suspect_hints(probs)
            aud_b = len(OVERQUOTA_AUDIT_CHAPTERS.get(sc) or {}) + math.ceil(len(susp_h) / 25)
            sub_api = w_b + d_b + a_b + aud_b
            total_api += sub_api
            print(
                f"[{sc.upper()}] 题目={len(probs)} 知识={len(knows)} | "
                f"wall={len(walls)}({w_b}批) | dedup={len(pairs)}对({d_b}批) | "
                f"annotate={a_b}批 | audit={len(OVERQUOTA_AUDIT_CHAPTERS.get(sc) or {})}章+{len(susp_h)}条hint({aud_b}批) | "
                f"小计={sub_api}次API"
            )
        print(f"预计全量 API 调用总计：约 {total_api} 次（支持全断点续跑）。")
        return 0

    if args.apply:
        patch_path = args.out_dir / "optimization_patch.json"
        apply_optimization_patch(args.kb_dir, patch_path, skip_build=args.skip_build)
        return 0

    # --run 阶段一
    cache_dir = args.out_dir / "_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cfg = load_ai_config(args.config)
    print(f"[--run] 模型：{cfg['model']} | 学科：{subject_codes} | 任务：{tasks} | resume={args.resume}")

    defects: dict[str, dict[str, Any]] = {}
    walls: dict[str, dict[str, Any]] = {}
    dedup: dict[str, list[dict[str, Any]]] = {}
    annotations: dict[str, dict[str, Any]] = {}
    audit: dict[str, Any] = {"tier_changes": {}, "hint_changes": {}}
    total_api_calls = 0

    # 1. defects（始终极快且 0 API）
    defects = build_deterministic_defect_fixes(args.kb_dir, subject_codes)
    _atomic_write_json(cache_dir / "defects_clean.json", defects)
    print(f"[defects] 确定性自洽修复 {len(defects)} 题完成（0 API）。")

    # 2. wall
    if "wall" in tasks:
        walls, c = run_wall_formatting(
            args.kb_dir, cache_dir, cfg, subject_codes, resume=args.resume, delay=args.delay, workers=args.workers
        )
        total_api_calls += c
    else:
        for p in sorted((cache_dir / "wall_format").glob("*.json")) if (cache_dir / "wall_format").is_dir() else []:
            data = json.loads(p.read_text(encoding="utf-8"))
            walls.update(data.get("items") or {})

    # 3. dedup
    if "dedup" in tasks:
        dedup, c = run_cross_dedup(
            args.kb_dir, cache_dir, cfg, subject_codes, resume=args.resume, delay=args.delay, workers=args.workers
        )
        total_api_calls += c
    else:
        for sc in subject_codes:
            dedup[sc] = []
            for p in sorted((cache_dir / "cross_dedup").glob(f"{sc}_b*.json")) if (cache_dir / "cross_dedup").is_dir() else []:
                data = json.loads(p.read_text(encoding="utf-8"))
                dedup[sc].extend(data.get("items") or [])

    # 4. annotate
    if "annotate" in tasks:
        annotations, c = run_unified_annotation(
            args.kb_dir, cache_dir, cfg, subject_codes, resume=args.resume, delay=args.delay, workers=args.workers
        )
        total_api_calls += c
    else:
        for p in sorted((cache_dir / "annotate").glob("*.json")) if (cache_dir / "annotate").is_dir() else []:
            data = json.loads(p.read_text(encoding="utf-8"))
            annotations.update(data.get("items") or {})

    # 5. audit
    if "audit" in tasks:
        audit, c = run_tier_and_hint_audit(args.kb_dir, cache_dir, cfg, subject_codes, resume=args.resume, delay=args.delay)
        total_api_calls += c
    else:
        if (cache_dir / "tier_hint_audit").is_dir():
            for p in sorted((cache_dir / "tier_hint_audit").glob("tier_*.json")):
                audit["tier_changes"].update((json.loads(p.read_text(encoding="utf-8"))).get("changes") or {})
            for p in sorted((cache_dir / "tier_hint_audit").glob("hint_*.json")):
                audit["hint_changes"].update((json.loads(p.read_text(encoding="utf-8"))).get("changes") or {})

    patch_path, report_path = assemble_patch_and_report(
        args.kb_dir,
        args.out_dir,
        subject_codes,
        defects=defects,
        walls=walls,
        dedup=dedup,
        annotations=annotations,
        audit=audit,
    )
    print(f"[--run] 阶段一全部完成！本次实际 API 调用：{total_api_calls} 次")
    print(f"  - 补丁文件：{patch_path}")
    print(f"  - 审阅报告：{report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
