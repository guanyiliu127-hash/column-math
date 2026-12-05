# -*- coding: utf-8 -*-
"""
dedup_and_merge.py — 考研数学知识库 v4.0 规范化去重、推论归拢与单题拆分引擎

由 fused_math_app/build_app_data.py 与 study_derivatives/build_derivatives.py 共同调用，
确保工作台前端数据包、定理依赖图谱、反例索引与 Anki 速记卡共享完全一致的规范化条目与稳定 ID。

核心原则：
  1. 原始多书存档 fused_knowledge_base/ 保持只读不动；所有结构优化在此纯函数层完成。
  2. 单题拆分 100% 零丢失：仅在所有解答块都能无歧义归位时才拆分，否则完整保留原题组。
  3. 严禁盲目自动合并同书相邻变式题；所有跨书同义定理合并、依附推论归拢与跨书重题合并均经人工核验。
  4. 生成完整的 idRedirects（旧 ID -> 规范 ID）映射表，保障用户已有复习进度零丢失自动迁移。
  5. 生成人工可复核的 study_derivatives/去重与结构优化清单.md。
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

try:
    from aa_errata_patch import (
        apply_aa_entry_fixes,
        apply_aa_errata_patches,
        apply_aa_substring_fixes,
    )
    from ma_errata_patch import apply_ma_errata_patches
except ImportError:
    from fused_math_app.aa_errata_patch import (
        apply_aa_entry_fixes,
        apply_aa_errata_patches,
        apply_aa_substring_fixes,
    )
    from fused_math_app.ma_errata_patch import apply_ma_errata_patches

SCHEMA_VERSION = "4.1.0"

BOILERPLATE_PROOFS = {
    "该条目主要以结论记忆为主，证明细节请参考基础教材或结合相关例题推导。",
    "该条目主要以结论记忆为主,证明细节请参考基础教材或结合相关例题推导.",
    "该结论由基本定义或前置定理直接导出（详见本节讲义推导与下方例题应用）。",
    "该结论由基本定义或前置定理直接导出(详见本节讲义推导与下方例题应用).",
    "本结论可由本节前置定义或上方相邻定理直接推得，详见本节配套例题应用。",
    "**提示与解析.** 本题为讲义留作读者同步演练的巩固题，其核心变形与放缩步骤同本节上方紧邻例题及对应定理完全一致，建议对照上方基本公式与方法独立推导验证。",
    "以上小题在原书精选汇编中仅收录题干或已将核心提示融入题目条件，建议结合本节核心定理独立推导，或点击本条目的 PDF 页码直达原书核对。",
    "本节核心公式与方法梳理，详见上方完整讲义表述及下方配套定理与例题。",
    "基本定义与核心概念界定，请结合本节后续定理及典型例题深入理解。",
    "提示：请结合本节定理与核心方法独立完成推导。",
    "本条为章节核心概念、基本公式或前置性质综述，建议结合下方定理与例题深化理解。",
}

# ============================================================================
# 1. 经人工逐条核验的跨书同义定理合并清单 (canonical_id, [absorbed_ids], 说明)
# ============================================================================
THEOREM_MERGES: dict[str, list[tuple[str, list[str], str]]] = {
    "math_analysis": [
        ("MA-CORE-4.2-04", ["MA-K-0041", "MA-K-0042"], "零点存在定理与介值性定理（华师大主线 + 李扬讲义）"),
        ("MA-CORE-4.2-05", ["MA-K-0047", "MA-K-0049"], "一致连续的定义与 Cantor 闭区间一致连续定理"),
        ("MA-CORE-5.1-01", ["MA-K-0061"], "导数与单侧导数定义"),
        ("MA-CORE-5.4-01", ["MA-K-0065"], "Leibniz 高阶求导公式"),
        ("MA-CORE-6.1-01", ["MA-K-0069"], "Rolle 中值定理"),
        ("MA-CORE-6.1-02", ["MA-K-0071"], "Lagrange 中值定理"),
        ("MA-CORE-6.2-01", ["MA-K-0072"], "Cauchy 中值定理"),
        ("MA-CORE-6.5-02", ["MA-K-0091"], "凸函数 Jensen 不等式"),
        ("MA-CORE-9.3-01", ["MA-K-0102"], "可积必有界"),
        ("MA-CORE-9.3-02", ["MA-K-0104"], "Riemann 可积充要条件"),
        ("MA-CORE-9.3-03", ["MA-K-0105"], "三类基本可积函数"),
        ("MA-CORE-9.4-01", ["MA-K-0113"], "积分第一中值定理"),
        ("MA-CORE-9.4-02", ["MA-K-0114"], "积分第二中值定理"),
        ("MA-CORE-9.5-01", ["MA-K-0112"], "微积分基本定理（Newton-Leibniz 公式）"),
        ("MA-CORE-11.2-02", ["MA-K-0150"], "反常积分 Dirichlet / Abel 判别法"),
        ("MA-CORE-12.3-02", ["MA-K-0176"], "数项级数 Abel-Dirichlet 判别法"),
        ("MA-CORE-14.1-01", ["MA-K-0230", "MA-K-0231"], "幂级数 Abel 定理与 Cauchy-Hadamard 收敛半径公式"),
        ("MA-CORE-14.2-02", ["MA-K-0258"], "Euler 复指数公式"),
        ("MA-CORE-15.1-01", ["MA-K-0262"], "Fourier 级数收敛定理"),
        ("MA-CORE-16.2-01", ["MA-K-0297"], "重极限与累次极限的关系"),
        ("MA-CORE-18.3-01", ["MA-K-0331"], "Lagrange 乘数法"),
        ("MA-CORE-21.2-01", ["MA-K-0371"], "Green 公式"),
        ("MA-CORE-21.2-02", ["MA-K-0374"], "平面曲线积分路径无关等价条件"),
        ("MA-CORE-22.2-01", ["MA-K-0381"], "第二型曲面积分合一投影法"),
        ("MA-CORE-22.3-01", ["MA-K-0382"], "Gauss 散度公式"),
        ("MA-CORE-22.3-02", ["MA-K-0386"], "Stokes 公式"),
        ("XIE-1.3.1", ["MA-K-0006"], "Bernoulli 不等式（谢惠民 + 李扬）"),
        ("XIE-1.3.3", ["MA-K-0004"], "平均值不等式 AM-GM（谢惠民 + 李扬）"),
        ("XIE-1.3.5", ["MA-K-0005"], "Cauchy 不等式（谢惠民 + 李扬）"),
        ("MA-CORE-3.3-01", ["MA-K-0032"], "Heine 归结原理（华师大 + 李扬）"),
    ],
    "advanced_algebra": [
        ("AA-CORE-2.2-01", ["AA-K-0042"], "Vandermonde 行列式"),
        ("AA-CORE-3.3-01", ["AA-K-0064", "AA-K-0065"], "线性方程组解的存在定理"),
        ("AA-CORE-4.4-01", ["AA-K-0137"], "矩阵等价标准形"),
        ("AA-CORE-5.2-01", ["AA-K-0189"], "二次型惯性定理"),
        ("AA-CORE-6.2-01", ["AA-K-0100"], "Grassmann 子空间维数公式"),
        ("AA-CORE-7.3-02", ["AA-K-0215"], "线性映射秩-零度定理"),
        ("AA-CORE-9.2-01", ["AA-K-0305"], "正交变换的等价刻画"),
        ("AA-CORE-9.3-01", ["AA-K-0172"], "实对称矩阵正交对角化谱定理"),
        ("WANG-1.11-NEWTON", ["AA-K-0030"], "Newton 幂和公式（王高代 + 李扬）"),
        ("AA-CORE-1.2-01", ["AA-K-0016"], "整除与带余除法定理（王高代 + 李扬）"),
        ("WANG-1.4-BEZOUT", ["AA-K-0018"], "最大公因式 Bézout 等式（王高代 + 李扬）"),
        ("AA-CORE-1.4-01", ["AA-K-0027"], "微商判别重因式定理（王高代 + 李扬）"),
        ("AA-CORE-1.5-01", ["AA-K-0005"], "有理系数多项式有理根判别法（王高代 + 李扬）"),
    ],
}

# ============================================================================
# 2. 直接依附于母定理的简短推论归拢清单 (parent_id, [corollary_ids], 说明)
#    注意：有独立证明或重要考点/命名的推论（如控制收敛、格林恒等式、Sylvester、
#    Sherman-Morrison、同时上三角化、幂零无平方根等）刻意保留为独立条目！
# ============================================================================
COROLLARY_FOLDS: dict[str, list[tuple[str, list[str], str]]] = {
    "math_analysis": [
        ("MA-K-0002", ["MA-K-0003"], "根式差绝对值直接推论"),
        ("MA-K-0023", ["MA-K-0024"], "等差子列极限一致推论"),
        ("MA-CORE-4.2-04", ["MA-K-0043"], "连续函数介值性直接推论"),
        ("MA-CORE-4.2-02", ["MA-K-0044", "MA-K-0045"], "闭区间连续函数有界性直接推论 2 条"),
        ("MA-K-0075", ["MA-K-0076", "MA-K-0077"], "导数介值定理（Darboux）直接推论 2 条"),
        ("MA-K-0037", ["MA-K-0038"], "幂平均极限直接推论"),
        ("MA-K-0129", ["MA-K-0130", "MA-K-0131", "MA-K-0132"], "积分 Schwarz 不等式直接推论 3 条"),
        ("MA-K-0145", ["MA-K-0146"], "反常积分比较原则推论"),
        ("MA-K-0159", ["MA-K-0160"], "等差倒数级数推论"),
        ("MA-K-0171", ["MA-K-0172"], "Raabe 判别法极限形式推论"),
        ("MA-K-0225", ["MA-K-0226", "MA-K-0227"], "函数项级数连续性/内闭一致连续性推论 2 条"),
        ("MA-K-0201", ["MA-K-0202", "MA-K-0203"], "函数列连续性/内闭一致连续性推论 2 条"),
        ("MA-K-0206", ["MA-K-0207"], "函数列局部可微性推论"),
        ("MA-K-0231", ["MA-K-0232"], "缺项幂级数收敛半径推论（随母定理归入 MA-CORE-14.1-01）"),
        ("MA-K-0243", ["MA-K-0244"], "指数幂级数求导直接推论"),
        ("MA-K-0250", ["MA-K-0251"], "高阶导数有界展成 Taylor 级数推论"),
        ("MA-K-0272", ["MA-K-0273"], "Fourier 系数衰减阶推论"),
        ("MA-K-0274", ["MA-K-0275", "MA-K-0276", "MA-K-0277", "MA-K-0278"], "常值与典型级数 Fourier 展开直接推论 4 条"),
        ("MA-K-0279", ["MA-K-0280"], "一次函数余弦/正弦级数推论"),
        ("MA-K-0268", ["MA-K-0269", "MA-K-0270"], "Bessel 不等式直接推论 2 条"),
        ("MA-CORE-16.2-01", ["MA-K-0298", "MA-K-0299"], "重极限与累次极限判定直接推论 2 条"),
        ("MA-K-0309", ["MA-K-0310"], "区域偏导恒为零必常值推论"),
        ("MA-CORE-18.3-01", ["MA-K-0332"], "Lagrange 乘数法导出 Cauchy 极值推论"),
    ],
    "advanced_algebra": [
        ("AA-K-0001", ["AA-K-0002"], "公因式与重因式不随数域扩大改变推论"),
        ("AA-K-0019", ["AA-K-0020", "AA-K-0021"], "多项式整除直接推论 2 条"),
        ("AA-K-0023", ["AA-K-0024", "AA-K-0025", "AA-K-0026"], "x^n±a^n 实标准分解直接推论 3 条"),
        ("AA-K-0049", ["AA-K-0050"], "互素多项式矩阵可逆直接推论"),
        ("AA-K-0061", ["AA-K-0062"], "矩阵秩三角不等式推论"),
        ("AA-K-0072", ["AA-K-0073"], "方阵幂秩平稳直接推论"),
        ("AA-K-0093", ["AA-K-0094"], "线性无关组满秩线性表出推论"),
        ("AA-CORE-7.3-02", ["AA-K-0216"], "合成映射核维数不等式推论"),
        ("AA-K-0232", ["AA-K-0233"], "特征多项式等于最小多项式存在循环向量推论"),
        ("AA-K-0236", ["AA-K-0237"], "特征子空间直和分解推论"),
        ("AA-K-0260", ["AA-K-0261"], "核分解维数求和推论"),
        ("AA-K-0299", ["AA-K-0300"], "度量矩阵秩等于向量组秩推论"),
        ("AA-CORE-9.3-01", ["AA-K-0173", "AA-K-0174", "AA-K-0175", "AA-K-0176"], "实对称谱定理直接推论 4 条（正定/半正定/相似/正交化标准形）"),
        ("AA-K-0324", ["AA-K-0325"], "伴随变换核像正交补对偶推论"),
        ("AA-K-0328", ["AA-K-0329"], "正规变换核像关系推论"),
    ],
}

# ============================================================================
# 3. 经人工核验的跨书完全重复题目合并清单
#    (canonical_ly_id, supp_parent_id, sub_label_token, 说明)
# ============================================================================
PROBLEM_MERGES: dict[str, list[tuple[str, str, str, str]]] = {
    "math_analysis": [
        ("MA-P-1067", "XIE-P-23.4.2-EULER", "14", "Raabe 积分 ∫_0^1 ln Γ(x) dx = 1/2 ln(2π)"),
        ("MA-P-0033", "XIE-P-2.7.3-G2-Iter", "1", "嵌套根式数列 √(1+√(2+…+√n)) 收敛性"),
        ("MA-P-0714", "CHENG1-P-7.2", "6", "Riemann ζ 函数在 (1,+∞) 上无穷次可微"),
        ("MA-P-0562", "XIE-P-12.3.3", "4", "Frullani 积分求值"),
        ("MA-P-1003", "XIE-P-23.1.3", "6", "含参二重积分 F(t) 二阶导数公式"),
        ("MA-P-0528", "XIE-P-12.5.2-G1", "8", "反常积分 [(1 - sin x / x)^(-1/3) - 1] 收敛性"),
        ("MA-P-0050", "XIE-P-2.6.3", "9", "Halley 三次收敛开方迭代"),
        ("MA-P-1008", "XIE-P-23.1.3", "1", "含参积分 ∫_0^π ln(1 + θ cos x) dx"),
        ("MA-P-0377", "XIE-P-9.1.6", "6", "∫ cos^m x sin^n x dx 递推公式"),
        ("MA-P-0772", "XIE-P-14.3.4", "11", "Euler 双对数函数反射公式"),
        ("MA-P-0943", "XIE-P-21.6.2-GEO", "第一组 1", "锥面切平面恒过定点"),
        ("MA-P-0079", "XIE-P-2.7.3-G2-Toeplitz", "12", "指数加权平均 a_n + λa_{n-1} + … + λ^n a_0 极限"),
        ("MA-P-0440", "CHENG1-P-5.1-1to9-24to28", "综合题 4", "∫_0^{π/4} tan^n x dx 上下界估计"),
        ("MA-P-1188", "XIE-P-24.3.3", "6", "椭圆奇点环路第二型曲线积分"),
        ("MA-P-1080", "XIE-P-22.1.4", "3", "菱形域 |x|+|y|≤1 上二重积分化一元积分"),
        ("MA-P-1022", "XIE-P-23.2.3", "2", "Mellin 型含参积分 ∫ x^λ f(x) dx 区间一致收敛"),
        ("MA-P-0542", "XIE-P-12.4.2", "4", "反常积分收敛且 xf(x) 单调推 xf(x)ln x → 0"),
        ("MA-P-1138", "XIE-P-22.3.5", "8", "球域径向函数三重积分求导"),
        ("MA-P-0485", "XIE-P-11.2.5", "2", "凸函数积分平均保持凸性"),
        ("MA-P-0181", "XIE-P-5.1.4", "11", "Jensen 中点连续函数方程"),
        ("MA-P-1017", "XIE-P-23.2.3", "3", "∫_0^{+∞} x e^{-xy} dy 非一致收敛"),
        ("MA-P-0128", "XIE-P-4.5.2-6to11", "11", "缓变函数 f(2x)/f(x)→1 推 f(ax)/f(x)→1"),
        ("MA-P-0114", "XIE-P-3.7.3-LimSup", "一-9", "正数列上极限 Putnam 竞赛名题 (1)"),
        ("MA-P-0114", "XIE-P-3.7.3-LimSup", "一-10", "正数列上极限 IMC 竞赛名题 (2)"),
    ],
    "advanced_algebra": [
        ("AA-P-0212", "WANG-P-3.S-07to09_11to14", "11", "过空间四点求球面方程"),
        ("AA-P-0213", "WANG-P-3.S-07to09_11to14", "12", "过平面五点求二次曲线方程"),
        ("AA-P-0166", "WANG-P-3.S-05to06_10", "6", "向量组与合并向量组秩的关系"),
        ("AA-P-0457", "WANG-P-7.S-09to11", "9", "子空间像与核交维数公式 dim(AW)+dim(Ker A ∩ W)=dim W"),
        ("AA-P-0220", "WANG-P-6.S-01to02", "1", "Lagrange 插值基多项式组线性无关"),
        ("AA-P-0242", "WANG-P-7.S-01to03_08", "8", "有限个互异线性变换存在公用分离向量"),
        ("AA-P-0029", "WANG-P-TOT-26to33", "28", "有理多项式整除 ∑ a_i x^{2^i}"),
        ("AA-P-0507", "WANG-P-7.S-09to11", "11", "两个幂等变换相似充要条件"),
        ("AA-P-0205", "WANG-P-3.S-07to09_11to14", "9", "非齐次特解与基础解系和的线性无关性"),
        ("AA-P-0325", "WANG-P-TOT-26to33", "33", "零迹矩阵必可表为单个换位子 XY-YX"),
        ("AA-P-0449", "WANG-P-TOT-17to25", "21", "实可逆矩阵极分解 A=TS_1=S_2T 存在唯一性"),
        ("AA-P-0609", "WANG-P-9.S-01to05_09", "5", "内积相等向量组之间存在正交变换映射"),
    ],
}

# 极少量 OCR 前缀残缺顺手修净
TEXT_PREFIX_FIXES: dict[str, tuple[str, str]] = {
    "MA-K-0211": (".) ", ""),
    "MA-K-0052": ("1**. ", ""),
}

# ============================================================================
# 3B. 人工逐条核验的缺漏公式补全、错乱矩阵重建与书眉残片清理清单
#     format: entry_id -> list of (field, old_substring, new_substring)
# ============================================================================
ENTRY_TEXT_PATCHES: dict[str, list[tuple[str, str, str]]] = {
    # --- 7 处 OCR 漏掉的整行居中公式精准补全 ---
    "AA-CORE-7.3-02": [
        (
            "secondary",
            "于是可设\n即$k_{1}\\alpha_{1}+",
            "于是可设\n$$ k_{s+1}\\alpha_{s+1}+\\cdots +k_{n}\\alpha_{n}=k_{1}\\alpha_{1}+\\cdots +k_{s}\\alpha_{s}, $$\n即$k_{1}\\alpha_{1}+",
        ),
    ],
    "AA-K-0093": [
        (
            "primary",
            "是线性无关的向量组,且\n则向量组$\\beta_{1}",
            "是线性无关的向量组,且\n$$ (\\beta_{1},\\beta_{2},\\dots ,\\beta_{s})=(\\alpha_{1},\\alpha_{2},\\dots ,\\alpha_{n})A, $$\n则向量组$\\beta_{1}",
        ),
    ],
    "AA-P-0222": [
        (
            "secondary",
            "\\in P$满足\n则有$l_{0}+l_{1}x+",
            "\\in P$满足\n$$ l_{0}g(x)+l_{1}xg(x)+\\cdots +l_{n-k-1}x^{n-k-1}g(x)=0, $$\n则有$l_{0}+l_{1}x+",
        ),
    ],
    "AA-P-0356": [
        (
            "secondary",
            "上式取转置就有\n所以",
            "上式取转置就有\n$$ \\beta^{T}A^{T}\\eta +\\eta^{T}A^{T}\\beta \\neq 0, $$\n所以",
        ),
        (
            "secondary",
            "\n半正定虽然重要,但是在如下的例题中却是无效的$!$",
            "",
        ),
    ],
    "AA-K-0278": [
        (
            "secondary",
            "\\alpha_{n}$,使得\n由此可知$\\mathcal{A}\\alpha_{1}",
            "\\alpha_{n}$,使得\n$$ \\mathcal{A}(\\alpha_{1},\\alpha_{2},\\dots ,\\alpha_{n})=(\\alpha_{1},\\alpha_{2},\\dots ,\\alpha_{n})J, $$\n由此可知$\\mathcal{A}\\alpha_{1}",
        ),
    ],
    "AA-P-0367": [
        (
            "secondary",
            "矩阵$P$,使得\n即",
            "矩阵$P$,使得\n$$ P^{T}(A+E)(A+E)^{T}P=(A+E)^{T}(A+E), $$\n即",
        ),
    ],
    "AA-P-0372": [
        (
            "secondary",
            "易知$\\eta  = (1,1,1)^{T}$是$A$的属于特征值$3$的单位特征向量,同时再设$\\eta ,\\eta$是$A$\n$$ 1 \\sqrt[1]{3} 2 3 $$\n的属于特征值$1$的两个正交的单位特征向量,记$T=(\\eta_{1},\\eta_{2},\\eta_{3})$,则$T$是一个正交矩阵,且\n于是\n$$ A=Tdiag\\{3,1,1\\}T^{T}=(\\eta_{1}\\eta_{2}\\eta_{3})\\begin{pmatrix} 3 \\\\ 1 \\\\ 1 \\end{pmatrix}\\begin{pmatrix} \\eta_{1}^{T} \\\\ \\eta_{2}^{T} \\\\ \\eta_{3}^{T} \\end{pmatrix}=3\\eta_{1}\\eta_{1}^{T}+\\eta_{2}\\eta_{2}^{T}+\\eta_{3}\\eta_{3}^{T}. (5.3) $$",
            "易知$\\eta_{1} = \\frac{1}{\\sqrt{3}}(1,1,1)^{T}$是$A$的属于特征值$3$的单位特征向量，同时再设$\\eta_{2}, \\eta_{3}$是$A$的属于特征值$1$的两个正交的单位特征向量，记$T=(\\eta_{1},\\eta_{2},\\eta_{3})$，则$T$是一个正交矩阵，且\n$$ T^{T}AT = \\operatorname{diag}(3, 1, 1), $$\n于是\n$$ A=T\\operatorname{diag}(3,1,1)T^{T}=(\\eta_{1},\\eta_{2},\\eta_{3})\\begin{pmatrix} 3 & 0 & 0 \\\\ 0 & 1 & 0 \\\\ 0 & 0 & 1 \\end{pmatrix}\\begin{pmatrix} \\eta_{1}^{T} \\\\ \\eta_{2}^{T} \\\\ \\eta_{3}^{T} \\end{pmatrix}=3\\eta_{1}\\eta_{1}^{T}+\\eta_{2}\\eta_{2}^{T}+\\eta_{3}\\eta_{3}^{T}. \\quad (5.3) $$",
        ),
    ],
    # --- 3 处 OCR 严重错乱的正交矩阵完整数学验算重建 ---
    "AA-P-0369": [
        (
            "primary",
            "(1) 求$\\beta$的值.",
            "(1) 求$\\beta$的值;\n(2) 求一个正交变换$x=Ty$,将二次型$f$化为标准形.",
        ),
        (
            "secondary",
            "-3 & | & 3 & \\lambda -3",
            "-3 & 3 & \\lambda -3",
        ),
        (
            "secondary",
            "$$ T=(\\eta_{1},\\eta_{2},\\eta_{3})=\\begin{pmatrix} -_{√}^{1} & √1 & √1 \\\\ \\sqrt[1]{6} & \\sqrt[1]{2} & -_{√}^{31} \\\\ \\sqrt[2]{6}_{6} & 0^{2} & \\sqrt[1]{3}_{3} \\end{pmatrix}, $$\n$$ ( ) $$",
            "$$ T=(\\eta_{1},\\eta_{2},\\eta_{3})=\\begin{pmatrix} -\\frac{1}{\\sqrt{6}} & \\frac{1}{\\sqrt{2}} & \\frac{1}{\\sqrt{3}} \\\\ \\frac{1}{\\sqrt{6}} & \\frac{1}{\\sqrt{2}} & -\\frac{1}{\\sqrt{3}} \\\\ \\frac{2}{\\sqrt{6}} & 0 & \\frac{1}{\\sqrt{3}} \\end{pmatrix}, $$\n则正交变换$x=Ty$将二次型$f$化为标准形$4y_{2}^{2}+9y_{3}^{2}$.",
        ),
    ],
    "AA-P-0370": [
        (
            "secondary",
            "单位化得$\\eta_{3}=(_{3}^{1},_{3}^{2},-_{3}^{2})^{T}$.取\n$$ T=\\begin{pmatrix} -\\sqrt[2]{51}_{√} & \\sqrt[324]{5}\\sqrt{} & 132 \\\\ 0^{5} & 3\\sqrt[35]{5}_{5} & -_{3}^{32} \\end{pmatrix}, $$",
            "单位化得$\\eta_{3}=(\\frac{1}{3},\\frac{2}{3},-\\frac{2}{3})^{T}$.取\n$$ T=(\\eta_{1},\\eta_{2},\\eta_{3})=\\begin{pmatrix} \\frac{2}{\\sqrt{5}} & \\frac{2}{3\\sqrt{5}} & \\frac{1}{3} \\\\ -\\frac{1}{\\sqrt{5}} & \\frac{4}{3\\sqrt{5}} & \\frac{2}{3} \\\\ 0 & \\frac{5}{3\\sqrt{5}} & -\\frac{2}{3} \\end{pmatrix}, $$",
        ),
    ],
    "AA-P-0599": [
        (
            "secondary",
            "首先,$(B_{1},B_{1})=3$,所以$√ √$\n$$ C_{1}=\\frac{B_{1}}{\\sqrt{(B_{1},B_{1})}}=\\frac{\\sqrt{3}}{3}B_{1}=\\begin{pmatrix} 3 & -\\sqrt{}^{3} \\\\ 0^{3} & 33 \\end{pmatrix} $$\n是一个单位向量.接下来,由施密特正交化有$3$\n$$ C =B-\\frac{(B_{2},B_{1})}{B_{1},B_{1}}B =B+\\frac{1}{3}B =\\begin{pmatrix} 1 & -^{1} \\\\ 1^{3} & -^{32} \\end{pmatrix}. $$\n$$ 2 2 ( ) 1 2 1 3 $$\n再计算$(C_{2},C_{2})=\\frac{5}{3}$,单位化$C_{2}$就有\n$$ C \\sqrt{15} 1-^{1} \\sqrt{15}-\\sqrt{15} $$\n$$ \\sqrt 2 = (^{3} 3)=(^{√15} √^{15}). $$\n故$W^{\\perp}$的一组标准正交基为\n$$ \\begin{pmatrix} 3 & -\\sqrt{}^{3} \\\\ 0^{3} & 33 \\end{pmatrix}_{3}^{√ √}, \\begin{pmatrix} 15 & -^{15} \\\\ \\sqrt[1]{15}^{5} & -\\sqrt[215]{15} \\end{pmatrix}_{5 15}^{√ √}. $$",
            "首先,$(B_{1},B_{1})=3$,所以\n$$ C_{1}=\\frac{B_{1}}{\\sqrt{(B_{1},B_{1})}}=\\frac{\\sqrt{3}}{3}B_{1}=\\begin{pmatrix} \\frac{\\sqrt{3}}{3} & -\\frac{\\sqrt{3}}{3} \\\\ 0 & \\frac{\\sqrt{3}}{3} \\end{pmatrix} $$\n是一个单位向量.接下来,由施密特正交化有\n$$ C_{2}'=B_{2}-\\frac{(B_{2},B_{1})}{(B_{1},B_{1})}B_{1}=B_{2}+\\frac{1}{3}B_{1}=\\begin{pmatrix} \\frac{1}{3} & -\\frac{1}{3} \\\\ 1 & -\\frac{2}{3} \\end{pmatrix}. $$\n再计算$(C_{2}',C_{2}')=\\frac{5}{3}$,将$C_{2}'$单位化可得\n$$ C_{2}=\\frac{C_{2}'}{\\sqrt{(C_{2}',C_{2}')}}=\\frac{\\sqrt{15}}{5}\\begin{pmatrix} \\frac{1}{3} & -\\frac{1}{3} \\\\ 1 & -\\frac{2}{3} \\end{pmatrix}=\\begin{pmatrix} \\frac{\\sqrt{15}}{15} & -\\frac{\\sqrt{15}}{15} \\\\ \\frac{\\sqrt{15}}{5} & -\\frac{2\\sqrt{15}}{15} \\end{pmatrix}. $$\n故$W^{\\perp}$的一组标准正交基为\n$$ C_{1}=\\begin{pmatrix} \\frac{\\sqrt{3}}{3} & -\\frac{\\sqrt{3}}{3} \\\\ 0 & \\frac{\\sqrt{3}}{3} \\end{pmatrix}, \\quad C_{2}=\\begin{pmatrix} \\frac{\\sqrt{15}}{15} & -\\frac{\\sqrt{15}}{15} \\\\ \\frac{\\sqrt{15}}{5} & -\\frac{2\\sqrt{15}}{15} \\end{pmatrix}. $$",
        ),
    ],
    # --- 错位分式、错乱标题、误入书眉与下节过渡段清理 ---
    "AA-P-0426": [
        ("secondary", "$(lnx)''=-_{x}^{1_{2}}<0$可知$lnx$", "$(\\ln x)''=-\\frac{1}{x^{2}}<0$可知$\\ln x$"),
        ("secondary", "\n接下来研究正定矩阵的问题,一般地,$|A+B|$与$|A|+|B|$没有直接的大小关系,但是如\n果做一些限制,那就不一样了.", ""),
    ],
    "AA-P-0195": [("secondary", "\\cos _{2}^{2\\theta}", "\\cos^{2}\\frac{\\theta}{2}")],
    "AA-P-0354": [("primary", "x\\bar =_{n}^{1}", "\\bar{x}=\\frac{1}{n}")],
    "AA-P-0409": [("secondary", "e^{2_{n}^{\\pi}i}", "e^{\\frac{2\\pi}{n}i}")],
    "AA-P-0450": [("secondary", "x_{i}=_{\\lambda}^{1_{i}}A\\eta_{i}", "x_{i}=\\frac{1}{\\lambda_{i}}A\\eta_{i}")],
    "AA-K-0159": [("secondary", "(_{O}^{C})", "\\begin{pmatrix} C \\\\ O \\end{pmatrix}")],
    "AA-K-0023": [("title", "($xn\\pm 1$的分解)", "($x^{n}\\pm 1$ 的分解)")],
    "MA-P-0556": [("secondary", "\n\n## 第 6 竃 反常积分\n\n", "\n\n")],
    "MA-P-0173": [("primary", "\n\n## 周期函数", "")],
    "MA-P-0175": [("secondary", "\n\n## 最值问题", "")],
    "MA-P-0574": [("secondary", "\n\n## 裂项相消", "")],
    "MA-P-0648": [("secondary", "\n\n## 相互控制思想", "")],
    "MA-P-1038": [("secondary", "\n\n## 一致连续性的证明", "")],
    "MA-K-0039": [
        ("secondary", "所以只需记住前三项。\n\n项即可；", "所以只需记住前三项即可；"),
        ("secondary", "\n\n具体计算——到底需要展开到哪一项？", ""),
    ],
    "MA-K-0211": [("title", "推论 8.2.8 (推论 2(控制收敛)", "推论 8.2.8 (控制收敛)")],
}


# ============================================================================
# 4. 知识层级与筛选类型归一化（拆分 定理 / 命题 / 推论/引理）
# ============================================================================
def classify_knowledge_tier(category: str, raw_type: str, bucket: str, title: str = "") -> str:
    if category == "problem":
        return "problem"
    if bucket == "fusion":
        return "note"
    t = (raw_type or "").strip()
    if "推论" in t:
        return "corollary"
    if "引理" in t:
        return "lemma"
    if "命题" in t:
        return "proposition"
    if "定义" in t or "概念" in t:
        return "definition"
    if "反例" in t or "核心讲义" in t or "方法" in t or "专题" in t or "性质" in t:
        return "note"
    if "定理" in t or bucket == "core":
        return "theorem"
    # Fallback by title
    if title.startswith("推论"):
        return "corollary"
    if title.startswith("引理"):
        return "lemma"
    if title.startswith("命题"):
        return "proposition"
    if title.startswith("定义"):
        return "definition"
    return "theorem"


def classify_type_group_v4(category: str, raw_type: str, bucket: str, title: str = "") -> str:
    t = (raw_type or "").strip()
    if bucket == "fusion":
        return "深化/注记"

    if category == "problem":
        if "补充题" in t or "总习题" in t:
            return "补充/总习题"
        if "例题" in t or "典例" in t or "真题" in t:
            return "例题/典例"
        if "练习" in t or "习题" in t or "参考题" in t:
            return "练习/习题"
        return "例题/典例"

    if "反例" in t:
        return "反例/辨析"
    if "定义" in t or "概念" in t or "性质" in t:
        return "定义/概念"
    if "核心讲义" in t or "公式" in t or "方法" in t or "专题" in t or "极限" in t or "理论" in t:
        return "讲义/方法"
    if "推论" in t or "引理" in t or title.startswith("推论") or title.startswith("引理"):
        return "推论/引理"
    if "命题" in t or title.startswith("命题"):
        return "命题"
    return "定理"


# ============================================================================
# 5. supp_p 多题打包卡片精准单题拆分器（100% 零丢失解答）
# ============================================================================
_PAT_BULLET_TOP = re.compile(r"^-\s+\*{0,2}((?:[^：:\n（(]|（[^）]*）|\([^)]*\)){1,64}?)\*{0,2}\s*[：:]\s*(.*)$")
_PAT_BULLET_INDENT = re.compile(r"^\s*-\s+\*{0,2}((?:[^：:\n（(]|（[^）]*）|\([^)]*\)){1,64}?)\*{0,2}\s*[：:]\s*(.*)$")
_PAT_NUM = re.compile(r"^(\d{1,2})\.\s+(.*)$")


def _parse_labeled_blocks(text: str) -> list[tuple[str, str]]:
    lines = (text or "").strip().splitlines()
    # 若文本使用顶格 "- ..." 作为顶级题目分割，则缩进的 "  - ..." 子项保持归属父块
    has_top_bullet = any(_PAT_BULLET_TOP.match(ln) for ln in lines)
    pat_bullet = _PAT_BULLET_TOP if has_top_bullet else _PAT_BULLET_INDENT

    blocks: list[tuple[str, str]] = []
    cur_label: str | None = None
    cur_lines: list[str] = []
    for ln in lines:
        m1 = pat_bullet.match(ln)
        m2 = _PAT_NUM.match(ln) if (not m1 and not has_top_bullet) else None
        if m1:
            if cur_label is not None:
                blocks.append((cur_label, "\n".join(cur_lines).strip()))
            cur_label = m1.group(1).strip().strip("*").strip()
            cur_lines = [m1.group(2)]
        elif m2:
            if cur_label is not None:
                blocks.append((cur_label, "\n".join(cur_lines).strip()))
            cur_label = f"题 {m2.group(1)}"
            cur_lines = [m2.group(2)]
        else:
            if cur_label is not None:
                cur_lines.append(ln)
            else:
                cur_label = "__PRE__"
                cur_lines = [ln]
    if cur_label is not None:
        blocks.append((cur_label, "\n".join(cur_lines).strip()))
    return blocks


def _detect_label_kind(text: str) -> str:
    """识别题号标签的显式子类别，防止同一题组中“思考题 1”与“练习题 1”跨类串题。"""
    s = str(text or "")
    for kw, tag in (
        ("思考题", "思考"),
        ("思考", "思考"),
        ("练习题", "练习"),
        ("参考题", "参考"),
        ("综合习题", "综合"),
        ("综合题", "综合"),
        ("补充题", "补充"),
        ("总习题", "总习"),
        ("例题", "例"),
    ):
        if kw in s:
            return tag
    return ""


def _parse_label_token_info(label: str) -> tuple[bool, set[str], set[str], str]:
    """
    将题号标签拆解为 (是否含节号前缀, 节号限定 token 集, 裸题号 token 集, 显式题类标签)。
    若存在多个 `&`/`和`/`vs` 并联子段且含各自节号（如 "例 3.5.1 & 3.5.3 题 1–4"），分段独立提取防止串号。
    """
    raw = label.replace("**", "").strip()
    raw = re.sub(r"（[^）]*）", "", raw)
    raw = re.sub(r"\([^)]*\)", "", raw)
    raw = re.sub(r"[–—\-~]\s*$", "", raw).strip()

    kind_tag = _detect_label_kind(raw)
    sub_segments = re.split(r"\s*(?:&|和|vs)\s*", raw) if len(re.findall(r"\d+\.\d+", raw)) >= 2 else [raw]

    has_sec = False
    sec_tokens: set[str] = set()
    bare_tokens: set[str] = set()

    for seg in sub_segments:
        s = seg.strip()
        if not s:
            continue
        s = re.sub(r"第\s*(\d+)\s*题", r"题 \1", s)
        sec_prefix = ""
        m_sec = re.match(r"^(?:谢|程[一二三]?|习题|总习题)?\s*(\d+(?:\.\d+)+)\s*(?:题|例)?\s*(.*)$", s)
        if m_sec:
            has_sec = True
            sec_prefix = m_sec.group(1) + "#"
            s = m_sec.group(2).strip()
            if not s:
                # 诸如 "例 3.5.1" 自身即完整节例号
                sec_tokens.add(sec_prefix.rstrip("#"))
                continue
        else:
            s = re.sub(r"^(?:谢|程[一二三]?)\s+", "", s)

        grp_prefix = ""
        m_grp = re.match(r"^(第?[一二三]组?|综合题?)\s*[-–—]?\s*(.+)$", s)
        if m_grp:
            g = m_grp.group(1).replace("第", "").replace("组", "")
            grp_prefix = g + "-"
            s = m_grp.group(2).strip()

        s = re.sub(r"^(?:例题?|习题?|补充题?|总习题?|练习题?|思考题?|参考题?|题)\s*", "", s).strip()

        for part in re.split(r"[,，、&和与\s]+", s):
            part = part.strip().strip(".")
            if not part:
                continue
            mr = re.match(r"^(\d+)[–—\-~](\d+)$", part)
            if mr:
                a, b = int(mr.group(1)), int(mr.group(2))
                if 0 <= b - a <= 25:
                    for x in range(a, b + 1):
                        bare_tokens.add(f"{grp_prefix}{x}")
                        if sec_prefix:
                            sec_tokens.add(f"{sec_prefix}{grp_prefix}{x}")
                else:
                    bare_tokens.add(f"{grp_prefix}{part}")
                    if sec_prefix:
                        sec_tokens.add(f"{sec_prefix}{grp_prefix}{part}")
            else:
                bare_tokens.add(f"{grp_prefix}{part}")
                if sec_prefix:
                    sec_tokens.add(f"{sec_prefix}{grp_prefix}{part}")

    return has_sec, sec_tokens, bare_tokens, kind_tag


def _extract_label_tokens(label: str) -> set[str]:
    """将各种题号标签（如 '题 17(3)–(4)', '第 7 题（可数）', '第一组 1', '谢 5.5.2 题 1'）归一化为可匹配 token 集合。"""
    _, sec_toks, bare_toks, _ = _parse_label_token_info(label)
    return sec_toks | bare_toks


def _labels_match(
    q_info: tuple[bool, set[str], set[str], str],
    s_info: tuple[bool, set[str], set[str], str],
) -> bool:
    q_has_sec, q_sec, q_bare, q_kind = q_info
    s_has_sec, s_sec, s_bare, s_kind = s_info
    if q_kind and s_kind and q_kind != s_kind:
        return False
    if q_has_sec and s_has_sec:
        return bool(q_sec & s_sec)
    return bool((q_sec | q_bare) & (s_sec | s_bare))


def _strip_group_range_suffix(seg: str) -> str:
    """剥离旧题组标题末尾的题号范围（如 `1–12`、`第 6–10 题`、`6, 8–9, 11–12`、`精选/全量`）。"""
    # 先剥离全角中文括号注释（可安全吞掉内部含 ASCII 括号的 LaTeX 公式）
    s = re.sub(r"（[^（）]*）", "", seg or "").strip()
    # 先剥离含小题括号的 "第 1(1)–(4),(14), 2(1)–(5), 3–6 题" 整体范围后缀
    s = re.sub(r"\s*第\s*\d[\d\s()（）–—\-~,，、]*题\s*$", "", s).strip()
    # 再剥离残留半角括号注释
    s = re.sub(r"\([^()]*\)", "", s).strip()
    s = re.sub(r"(?:全量精选|全量|精选|精华|习题全解)\s*$", "", s).strip()
    # 循环剥离末尾的题号范围列举（如 "第 1–10 题" / "1–5" / "6, 8–9, 11–12" / "一组 1, 3"）
    range_tail_re = re.compile(
        r"(?:\s*(?:第\s*)?\d+(?:\s*[–—\-~]\s*\d+)?(?:\s*[,，、]\s*\d+(?:\s*[–—\-~]\s*\d+)?)*\s*题?)\s*$"
    )
    prev = None
    while prev != s:
        prev = s
        # 避免把节号（如 "谢 6.1.4" / "习题 14.1"）误删
        m = range_tail_re.search(s)
        if not m:
            break
        prefix = s[: m.start()].rstrip()
        if not prefix or prefix.endswith(".") or re.search(r"\d\.$", prefix):
            break
        # 若前缀本身仅剩书名（如 "Ch1"），说明数字前还有 "补充题" 等，已在 prefix 中保留
        s = prefix
        s = re.sub(r"(?:全量精选|全量|精选|精华)\s*$", "", s).strip()
    return s.strip(" ·：:-—&")


def _build_split_card_title(base_code: str, ql: str) -> str:
    """为拆出的单题/合题卡片生成干净标题：剥离老题组题号范围，仅保留书目+节号+本题真实题号。"""
    ql_clean = (ql or "").strip()
    # 先剥离 base_code 中的全角括号注释，避免括号内的 `&` 干扰多段切分
    raw_base = re.sub(r"（[^（）]*）", "", (base_code or "")).strip()
    if not raw_base:
        return ql_clean

    # 若 ql 本身已自带完整书目+题号（如 "程二 13.1 题 1"、"谢 12.2.3 题 2(1) & 3 & 7"），直接使用
    if re.match(r"^(?:谢|程[一二三]?|王高代)\s+(?:\d+\.\d+|综合题|习题|练习题|思考题|参考题)", ql_clean):
        return ql_clean

    # 提取书目前缀（如 "谢"、"程一"、"程二"、"程三"）
    m_book = re.match(r"^(谢|程[一二三]?|王高代|全书总习题|Ch\d+)\b", raw_base)
    book_prefix = m_book.group(1) if m_book else ""

    # 若 ql 本身已含明确节号（如 "10.5.2 二组题 2 & 3"、"习题 18.3 题 3"、"5.3.3 题 1"）
    if re.match(r"^(?:习题\s*)?\d+\.\d+", ql_clean):
        if book_prefix and not ql_clean.startswith(book_prefix):
            return f"{book_prefix} · {ql_clean}"
        return ql_clean

    # 若 base_code 含 `&` 串联多个小节/题类，优先挑出与 ql 同类的子段
    chosen_base = raw_base
    if "&" in raw_base:
        segs = [seg.strip() for seg in raw_base.split("&") if seg.strip()]
        q_kind = _detect_label_kind(ql_clean)
        picked = None
        if q_kind:
            for seg in segs:
                if _detect_label_kind(seg) == q_kind:
                    picked = seg
                    break
        if not picked and re.search(r"综合", ql_clean):
            for seg in segs:
                if "综合" in seg:
                    picked = seg
                    break
        if picked:
            if book_prefix and not picked.startswith(book_prefix):
                chosen_base = f"{book_prefix} {picked}"
            else:
                chosen_base = picked
        else:
            chosen_base = segs[0]

    clean_prefix = _strip_group_range_suffix(chosen_base)
    if not clean_prefix:
        return ql_clean

    # 若 ql 开头重复了 prefix 末尾的子题类（如 prefix="谢 22.1.4 练习题", ql="练习题 1"），去掉重复词
    for kind_word in ("思考题", "练习题", "参考题", "综合习题", "综合题", "补充题", "总习题", "习题"):
        if clean_prefix.endswith(kind_word) and ql_clean.startswith(kind_word):
            trimmed = clean_prefix[: -len(kind_word)].strip()
            if trimmed:
                clean_prefix = trimmed
            break

    return f"{clean_prefix} · {ql_clean}"


def _dollars_balanced(text: str) -> bool:
    """确认拆分后的卡片不存在落单未闭合的 $ 或 $$。"""
    s = re.sub(r"\\\$", "", text or "")
    # 剥离 $$...$$ 块
    parts = s.split("$$")
    if len(parts) % 2 == 0:
        return False
    # 仅检查 $$ 外部的单 $
    outside = " ".join(parts[0::2])
    return outside.count("$") % 2 == 0


def split_supp_problem_entry(entry: dict[str, Any]) -> tuple[list[dict[str, Any]], bool]:
    """
    尝试将单个 supp_p 多题组拆分为单题（或共享合答范围题）卡片列表。
    返回 (结果卡片列表, 是否成功拆分)。
    铁律：
      1) 必须 100% 匹配掉原解答中的每一个解答块（len(used_s) == len(s_real)），绝不丢失任何解答文字！
      2) 按二分图连通分量分组：每一段解答块至多归属 1 张卡片，绝不跨卡复用造成串题；
         若 2 道以上相邻题共享同一段合并解答（如题 9–10），自动并成 1 张精准范围卡。
      3) 每张拆分卡片必须满足 LaTeX 定界符平衡，否则放弃拆分、完整保留原组。
      4) 若有极少数题干块在原书中未附单独解答，将其合并入一张精炼伴随卡片（非空解答注记），保证 0 空字段。
    """
    q_blks = _parse_labeled_blocks(entry.get("primary", ""))
    s_blks = _parse_labeled_blocks(entry.get("secondary", ""))

    q_pre = "\n".join(b[1] for b in q_blks if b[0] == "__PRE__").strip()
    s_pre = "\n".join(b[1] for b in s_blks if b[0] == "__PRE__").strip()
    q_real = [b for b in q_blks if b[0] != "__PRE__"]
    s_real = [b for b in s_blks if b[0] != "__PRE__"]

    if len(q_real) <= 1 or len(s_real) <= 1:
        return [entry], False

    q_tokens = [_parse_label_token_info(ql) for ql, _ in q_real]
    s_tokens = [_parse_label_token_info(sl) for sl, _ in s_real]

    q_adj: list[list[int]] = [[] for _ in range(len(q_real))]
    s_adj: list[list[int]] = [[] for _ in range(len(s_real))]
    for qi, qt in enumerate(q_tokens):
        for si, st in enumerate(s_tokens):
            if _labels_match(qt, st):
                q_adj[qi].append(si)
                s_adj[si].append(qi)

    # 铁律 1：必须 100% 消耗掉所有解答块
    if any(not s_adj[si] for si in range(len(s_real))):
        return [entry], False

    # 计算二分图连通分量，保证每段解答块严格 1 对 1 归属单张卡片
    visited_q: set[int] = set()
    visited_s: set[int] = set()
    components: list[tuple[list[int], list[int]]] = []
    unmatched_q: list[tuple[str, str]] = []

    for qi in range(len(q_real)):
        if not q_adj[qi]:
            unmatched_q.append(q_real[qi])
            continue
        if qi in visited_q:
            continue
        comp_q: list[int] = []
        comp_s: list[int] = []
        stack: list[tuple[str, int]] = [("q", qi)]
        visited_q.add(qi)
        while stack:
            kind, idx_node = stack.pop()
            if kind == "q":
                comp_q.append(idx_node)
                for si in q_adj[idx_node]:
                    if si not in visited_s:
                        visited_s.add(si)
                        stack.append(("s", si))
            else:
                comp_s.append(idx_node)
                for nqi in s_adj[idx_node]:
                    if nqi not in visited_q:
                        visited_q.add(nqi)
                        stack.append(("q", nqi))
        comp_q.sort()
        comp_s.sort()
        components.append((comp_q, comp_s))

    components.sort(key=lambda c: c[0][0])

    # 至少拆出 2 张带完整解答的卡片才值得拆分
    if len(components) < 2:
        return [entry], False

    out_cards: list[dict[str, Any]] = []
    base_id = entry["id"]
    base_code = entry.get("code") or ""

    for idx, (comp_q, comp_s) in enumerate(components, 1):
        if len(comp_q) == 1:
            ql, qb = q_real[comp_q[0]]
            card_label = ql
            body_q = qb
        else:
            # 多道相邻题共享同一段合答：合并题干并使用精准范围标签
            body_q = "\n\n".join(f"- **{q_real[i][0]}**：{q_real[i][1]}" for i in comp_q)
            if len(comp_s) == 1:
                card_label = s_real[comp_s[0]][0]
            else:
                card_label = " & ".join(q_real[i][0] for i in comp_q)

        if len(comp_s) == 1:
            sol_text = s_real[comp_s[0]][1]
        else:
            sol_text = "\n\n".join(f"- **{s_real[j][0]}**：{s_real[j][1]}" for j in comp_s)

        full_q = f"{q_pre}\n\n{body_q}" if q_pre else body_q
        full_s = sol_text
        if s_pre and idx == 1:
            full_s = f"{s_pre}\n\n{sol_text}"
        if not full_q.strip() or not full_s.strip():
            return [entry], False
        if not (_dollars_balanced(full_q) and _dollars_balanced(full_s)):
            return [entry], False

        clean_title = _build_split_card_title(base_code, card_label)
        card = copy.deepcopy(entry)
        card["id"] = f"{base_id}-Q{idx}"
        card["code"] = clean_title
        card["title"] = clean_title
        card["primary"] = full_q.strip()
        card["secondary"] = full_s.strip()
        card["_splitParent"] = base_id
        card["_splitLabel"] = card_label
        out_cards.append(card)

    # 若原题组中有 1~几道无单独解答的基础小题，保留为精炼伴随卡，做到 0 丢字 + 0 空解答
    if unmatched_q:
        rem_q = "\n".join(f"- **{ql}**：{qb}" for ql, qb in unmatched_q)
        if q_pre:
            rem_q = f"{q_pre}\n\n{rem_q}"
        if not _dollars_balanced(rem_q):
            return [entry], False
        rem_labels = "、".join(ql for ql, _ in unmatched_q[:4])
        if len(unmatched_q) > 4:
            rem_labels += f" 等 {len(unmatched_q)} 题"
        rem_title = _build_split_card_title(base_code, f"{rem_labels}（练习）")
        rem_card = copy.deepcopy(entry)
        rem_card["id"] = f"{base_id}-QREM"
        rem_card["code"] = _build_split_card_title(base_code, "其余练习")
        rem_card["title"] = rem_title
        rem_card["primary"] = rem_q.strip()
        rem_card["secondary"] = (
            "以上小题在原书精选汇编中仅收录题干或已将核心提示融入题目条件，"
            "建议结合本节核心定理独立推导，或点击本条目的 PDF 页码直达原书核对。"
        )
        rem_card["_splitParent"] = base_id
        rem_card["_splitLabel"] = unmatched_q[0][0] if len(unmatched_q) == 1 else "__REM__"
        out_cards.append(rem_card)

    return out_cards, True


# ============================================================================
# 6. 合并辅助工具
# ============================================================================
def _is_boilerplate_proof(text: str) -> bool:
    t = (text or "").strip()
    return (not t) or (t in BOILERPLATE_PROOFS)


def _merge_list_unique(a: list[str], b: list[str]) -> list[str]:
    out = list(a)
    for x in b:
        if x and x not in out:
            out.append(x)
    return out


def _merge_label(a: str, b: str) -> str:
    parts = [p.strip() for p in (a or "").split("·") if p.strip()]
    for p in (b or "").split("·"):
        p = p.strip()
        if p and p not in parts:
            parts.append(p)
    return " · ".join(parts)


def _merge_origin(a: str, b: str) -> str:
    a, b = (a or "").strip(), (b or "").strip()
    if not a:
        return b
    if not b or b in a:
        return a
    return f"{a} ｜ {b}"


def _clean_text_glitches(entries: list[dict[str, Any]]) -> None:
    for e in entries:
        fix = TEXT_PREFIX_FIXES.get(e["id"])
        if fix:
            old_p, new_p = fix
            if e["primary"].startswith(old_p):
                e["primary"] = new_p + e["primary"][len(old_p):]


_RE_NESTED_OP = re.compile(r"\\operatorname\s*\{\s*\\operatorname\s*\{([^}]+)\}\s*\}")
_RE_ORPHAN_FRAC = re.compile(r"(?<=[=\+\-,\(\[\s])_\{([a-zA-Z0-9\\| ]{1,14})\}\^\{([a-zA-Z0-9\\| ]{1,14})\}")
_RE_MATH_SPLIT = re.compile(r"(\$\$[\s\S]*?\$\$|\$[^$\n]+?\$)")
_RE_BROKEN_NOTE = re.compile(r"\*\*注\.\*\*\s*(\d+)[\.．]\*\*")
_RE_CJK_WRAP_NL = re.compile(
    r"(?<![。？！：；\.!\?:])([\u4e00-\u9fff])\n(?!注[\.\s0-9]|解[\.\s]|证[\.\s]|答[\.\s]|特例|反例|思考|方法|推论|定理|命题|引理|例题)([\u4e00-\u9fff])"
)


_RE_MATRIX_ENV = re.compile(r"\\begin\{([pbvV]?matrix)\}([\s\S]*?)\\end\{\1\}")
_RE_ELLIPSIS_ONLY_ROW = re.compile(r"^(?:\\vdots|\\ddots|\\cdots|\\dots|\s|&)+$")


def _align_matrix_vdots_rows(seg: str) -> str:
    """Pad pure-ellipsis rows (e.g. \\vdots) in flat matrices to match uniform row column count."""

    def _fix_matrix(m: re.Match[str]) -> str:
        env, body = m.group(1), m.group(2)
        if "\\begin{" in body:
            return m.group(0)
        raw_rows = body.split("\\\\")
        non_empty = [r for r in raw_rows if r.strip()]
        if len(non_empty) < 2:
            return m.group(0)
        fixed_cols = {
            r.count("&") + 1
            for r in non_empty
            if not _RE_ELLIPSIS_ONLY_ROW.match(r.strip())
        }
        if len(fixed_cols) != 1:
            return m.group(0)
        target_cols = next(iter(fixed_cols))
        if target_cols < 2:
            return m.group(0)

        changed = False
        new_rows: list[str] = []
        for r in raw_rows:
            s = r.strip()
            if s and _RE_ELLIPSIS_ONLY_ROW.match(s):
                cells = [c.strip() for c in s.split("&")]
                if len(cells) < target_cols and any("\\vdots" in c or "\\ddots" in c for c in cells):
                    while len(cells) < target_cols:
                        if "\\ddots" not in cells and target_cols >= 3 and len(cells) >= 2:
                            cells.insert(-1, "\\ddots")
                        else:
                            cells.insert(max(len(cells) - 1, 0), "\\vdots")
                    leading_ws = r[: len(r) - len(r.lstrip())]
                    trailing_ws = r[len(r.rstrip()) :]
                    r = f"{leading_ws}{' & '.join(cells)}{trailing_ws}"
                    changed = True
            new_rows.append(r)
        if not changed:
            return m.group(0)
        return f"\\begin{{{env}}}{'\\\\'.join(new_rows)}\\end{{{env}}}"

    return _RE_MATRIX_ENV.sub(_fix_matrix, seg)


def _polish_math_segment(seg: str) -> str:
    s = _RE_NESTED_OP.sub(lambda m: f"\\operatorname{{{m.group(1).strip()}}}", seg)
    s = re.sub(r"(?<![\\a-zA-Z])cosn(?![a-zA-Z])", r"\\cos n", s)
    s = re.sub(r"(?<![\\a-zA-Z])sinn(?![a-zA-Z])", r"\\sin n", s)
    s = re.sub(r"(?<![\\a-zA-Z])tln(?![a-zA-Z])", r"t\\ln ", s)
    s = re.sub(r"(?<![\\a-zA-Z])diag(?=\s*[\(\{])", r"\\operatorname{diag}", s)

    def _fix_orphan_frac(m: re.Match) -> str:
        denom, num = m.group(1).strip(), m.group(2).strip()
        if denom in ("E", "O") and num in ("A", "C", "B"):
            return m.group(0)
        if "_" in denom or "^" in denom or "_" in num or "^" in num:
            return m.group(0)
        return f"\\frac{{{num}}}{{{denom}}}"

    s = _RE_ORPHAN_FRAC.sub(_fix_orphan_frac, s)
    s = _align_matrix_vdots_rows(s)
    # KaTeX 默认未定义 \arccot，统一规范为 \operatorname{arccot}（兼容 KaTeX 与 Anki MathJax）
    s = re.sub(r"\\arccot\b", r"\\operatorname{arccot}", s)
    return s


def _polish_prose_segment(seg: str) -> str:
    s = seg
    s = s.replace("对与本题", "对于本题")
    s = _RE_BROKEN_NOTE.sub(r"**注 \1.**", s)
    for bad, good in (
        ("注意 到", "注意到"),
        ("余数 定理", "余数定理"),
        ("所 以", "所以"),
        ("是 格外", "是格外"),
        ("一样 的", "一样的"),
        ("的 结果", "的结果"),
        ("充分性 可由必要性", "充分性可由必要性"),
        ("下来 证明 直和", "下来证明直和"),
    ):
        s = s.replace(bad, good)
    # 合并 OCR 强行换行导致的中文词内断裂空格（保留段落空行 \n\n 与列表/小标题）
    s = _RE_CJK_WRAP_NL.sub(r"\1\2", s)
    return s


def _polish_rich_text(text: str) -> str:
    if not text:
        return text
    s = text.replace("$!$", "！")
    parts = _RE_MATH_SPLIT.split(s)
    for i, part in enumerate(parts):
        if i % 2 == 1:
            parts[i] = _polish_math_segment(part)
        else:
            parts[i] = _polish_prose_segment(part)
    out = "".join(parts).strip()
    # 清理末尾因 OCR 粘连残留的孤立 Markdown 小节标题（如 "### 柯西准则" / "## 级数的乘积"）
    out = re.sub(r"(?:\n+#{1,4}\s+[^\n]+)+\s*$", "", out).strip()
    return out


def _polish_title(title: str) -> str:
    t_raw = (title or "").replace("$—$", "—")
    parts = _RE_MATH_SPLIT.split(t_raw)
    t = "".join(p if i % 2 == 1 else p.replace("**", "") for i, p in enumerate(parts)).strip()
    t = re.sub(r"\s*\(推论\.?\)\s*$", "", t)
    t = re.sub(r"\s*\(推论\s*(\d+)\.?\)\s*$", r" (\1)", t)
    t = re.sub(r"[:：]\s*\)$", ")", t)
    # 修复极少数拆分后缺失闭合中文右括号的标题
    if t.count("（") == t.count("）") + 1 and t.endswith("（练习）"):
        t = t[:-4] + "）（练习）"
    return t.strip()


def _polish_all_entries(entries: list[dict[str, Any]], subject: str = "") -> dict[str, int]:
    stats = {"patched_entries": 0, "polished_titles": 0, "polished_texts": 0}
    for e in entries:
        eid = e["id"]
        # 1. 精准条目级人工核验补丁
        if eid == "MA-P-0929":
            marker = "可知 $w_u = 0$."
            sec = e.get("secondary", "")
            pos = sec.find(marker)
            if pos != -1 and "第 12 竾" in sec[pos:]:
                e["secondary"] = sec[: pos + len(marker)]
                stats["patched_entries"] += 1

        patches = ENTRY_TEXT_PATCHES.get(eid)
        if patches:
            did = False
            for field, old_sub, new_sub in patches:
                cur = e.get(field, "") or ""
                if old_sub in cur:
                    e[field] = cur.replace(old_sub, new_sub)
                    did = True
            if did:
                stats["patched_entries"] += 1

        # 2. 标题净化
        old_t = e.get("title", "")
        new_t = _polish_title(old_t)
        if new_t != old_t:
            e["title"] = new_t
            stats["polished_titles"] += 1

        # 3. 正文与解答全局 LaTeX + 文本净化
        text_changed = False
        for field in ("primary", "secondary"):
            old_v = e.get(field, "") or ""
            new_v = _polish_rich_text(old_v)
            if new_v != old_v:
                e[field] = new_v
                text_changed = True
        if text_changed:
            stats["polished_texts"] += 1

    # 4. 后置学科勘误补丁（基于净化后文本精确匹配，完成后再做一轮幂等净化）
    patched_now = 0
    if subject == "advanced_algebra":
        patched_now = apply_aa_substring_fixes(entries)
    elif subject == "math_analysis":
        patched_now = apply_ma_errata_patches(entries)
    stats["patched_entries"] += patched_now

    if patched_now:
        for e in entries:
            e["title"] = _polish_title(e.get("title", ""))
            for field in ("primary", "secondary"):
                if e.get(field):
                    e[field] = _polish_rich_text(e[field])

    return stats


# ============================================================================
# 7. 主规范化流水线：拆题 -> 同义定理合并 -> 依附推论归拢 -> 跨书重题合并 -> 重建统计
# ============================================================================
def normalize_subject_entries(
    subject: str,
    raw_entries: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, Any]]:
    """
    对单个学科的原始条目列表执行全部 v4.0 结构化清洗。
    返回:
      - entries: 规范化后的最终条目列表（含 knowledgeTier、v4 typeGroup、重新排号的 order）
      - id_redirects: {旧 ID: 规范目标 ID}，用于前端进度零丢失自动迁移
      - report: 结构化优化审计数据（用于生成去重与结构优化清单.md）
    """
    entries = copy.deepcopy(raw_entries)
    _clean_text_glitches(entries)
    # 高代整条勘误补丁须在 Phase B 定理合并前注入，避免被吸收的条目（如 AA-K-0016/0018/0005）将未修 OCR 污染进主条目
    if subject == "advanced_algebra":
        apply_aa_entry_fixes(entries)

    id_redirects: dict[str, str] = {}
    report: dict[str, Any] = {
        "subject": subject,
        "raw_count": len(entries),
        "split_groups": 0,
        "split_into_cards": 0,
        "kept_groups": 0,
        "theorem_merges": [],
        "corollary_folds": [],
        "problem_merges": [],
    }

    # --- Phase A: supp_p 多题打包卡片精准单题拆分 ---
    expanded: list[dict[str, Any]] = []
    for e in entries:
        if e.get("bucket") == "supp_p":
            cards, did_split = split_supp_problem_entry(e)
            if did_split:
                report["split_groups"] += 1
                report["split_into_cards"] += len(cards)
                # 旧组 ID 重定向到第一道拆出的单题，保证已有书签/笔记跳转有效
                id_redirects[e["id"]] = cards[0]["id"]
                expanded.extend(cards)
            else:
                report["kept_groups"] += 1
                expanded.append(e)
        else:
            expanded.append(e)
    entries = expanded

    by_id: dict[str, dict[str, Any]] = {e["id"]: e for e in entries}
    removed_ids: set[str] = set()

    # --- Phase B: 跨书同义定理合并 ---
    for canon_id, absorbed_list, reason in THEOREM_MERGES.get(subject, []):
        canon = by_id.get(canon_id)
        if not canon or canon_id in removed_ids:
            continue
        merged_from: list[str] = []
        for abs_id in absorbed_list:
            ab = by_id.get(abs_id)
            if not ab or abs_id in removed_ids:
                continue
            # 合并来源与标签
            canon["sourceGroups"] = _merge_list_unique(canon.get("sourceGroups", []), ab.get("sourceGroups", []))
            canon["sourceLabel"] = _merge_label(canon.get("sourceLabel", ""), ab.get("sourceLabel", ""))
            canon["origin"] = _merge_origin(canon.get("origin", ""), ab.get("origin", ""))
            canon["tags"] = _merge_list_unique(canon.get("tags", []), ab.get("tags", []))

            # 若被合并条目（如李扬强化讲义）有实质证明，追加为多书互证区块
            ab_sec = (ab.get("secondary") or "").strip()
            if not _is_boilerplate_proof(ab_sec):
                src_tag = ab.get("sourceLabel") or "李扬强化讲义"
                ab_title_short = ab.get("code") or ab.get("title") or abs_id
                block = f"**【{src_tag} · {ab_title_short} 详证】**\n\n{ab_sec}"
                if (canon.get("secondary") or "").strip():
                    canon["secondary"] = canon["secondary"].rstrip() + "\n\n---\n\n" + block
                else:
                    canon["secondary"] = block

            removed_ids.add(abs_id)
            id_redirects[abs_id] = canon_id
            merged_from.append(f"{abs_id}（{ab.get('title', '')}）")

        if merged_from:
            report["theorem_merges"].append({
                "canonical_id": canon_id,
                "canonical_title": canon.get("title", ""),
                "absorbed": merged_from,
                "reason": reason,
            })

    # --- Phase C: 直接依附推论归拢至母定理 ---
    for parent_id, cor_ids, reason in COROLLARY_FOLDS.get(subject, []):
        # 若母定理刚在 Phase B 被吸收，自动顺延到其规范主条目
        actual_parent_id = id_redirects.get(parent_id, parent_id)
        parent = by_id.get(actual_parent_id)
        if not parent or actual_parent_id in removed_ids:
            continue

        folded_blocks: list[str] = []
        folded_names: list[str] = []
        for cid in cor_ids:
            cor = by_id.get(cid)
            if not cor or cid in removed_ids:
                continue
            c_stmt = (cor.get("primary") or "").strip()
            c_code = cor.get("code") or cor.get("title") or cid
            if c_stmt.startswith("$$"):
                folded_blocks.append(f"- **{c_code}**：\n\n{c_stmt}")
            else:
                folded_blocks.append(f"- **{c_code}**：{c_stmt}")
            c_proof = (cor.get("secondary") or "").strip()
            if not _is_boilerplate_proof(c_proof):
                folded_blocks.append(f"  *证明要点*：{c_proof}")

            parent["sourceGroups"] = _merge_list_unique(parent.get("sourceGroups", []), cor.get("sourceGroups", []))
            parent["origin"] = _merge_origin(parent.get("origin", ""), cor.get("origin", ""))
            removed_ids.add(cid)
            id_redirects[cid] = actual_parent_id
            folded_names.append(f"{cid}（{c_code}）")

        if folded_blocks:
            appendix = "\n\n---\n\n**【附：直接推论】**\n\n" + "\n\n".join(folded_blocks)
            parent["primary"] = parent["primary"].rstrip() + appendix
            report["corollary_folds"].append({
                "parent_id": actual_parent_id,
                "parent_title": parent.get("title", ""),
                "folded": folded_names,
                "reason": reason,
            })

    # --- Phase D: 跨书完全重复题目合并 ---
    # 建索引方便通过 (splitParent, splitLabel) 精准定位拆出的单题
    split_lookup: list[dict[str, Any]] = [e for e in entries if e.get("_splitParent")]
    for ly_id, supp_parent_id, label_kw, reason in PROBLEM_MERGES.get(subject, []):
        canon = by_id.get(ly_id)
        if not canon or ly_id in removed_ids:
            continue
        # 查找目标单题（精确匹配 _splitParent 且 _splitLabel 含目标题号）
        target_supp = None
        kw_toks = _extract_label_tokens(label_kw)
        for cand in split_lookup:
            if cand["id"] in removed_ids:
                continue
            if cand.get("_splitParent") != supp_parent_id:
                continue
            sl = cand.get("_splitLabel", "")
            if sl == "__REM__":
                continue
            if label_kw == sl or (kw_toks and (kw_toks & _extract_label_tokens(sl))):
                target_supp = cand
                break
        if not target_supp:
            continue

        supp_id = target_supp["id"]
        supp_src = target_supp.get("sourceLabel") or "参考书"
        supp_title = target_supp.get("title") or supp_id
        supp_sol = (target_supp.get("secondary") or "").strip()

        canon["sourceGroups"] = _merge_list_unique(canon.get("sourceGroups", []), target_supp.get("sourceGroups", []))
        canon["sourceLabel"] = _merge_label(canon.get("sourceLabel", ""), supp_src)
        canon["origin"] = _merge_origin(canon.get("origin", ""), f"{supp_title}（{target_supp.get('origin', '')}）")
        canon["tags"] = _merge_list_unique(canon.get("tags", []), target_supp.get("tags", []))

        if supp_sol and not _is_boilerplate_proof(supp_sol):
            alt_block = f"**【另解 · {supp_src}（{supp_title}）】**\n\n{supp_sol}"
            if (canon.get("secondary") or "").strip():
                canon["secondary"] = canon["secondary"].rstrip() + "\n\n---\n\n" + alt_block
            else:
                canon["secondary"] = alt_block

        removed_ids.add(supp_id)
        id_redirects[supp_id] = ly_id
        report["problem_merges"].append({
            "canonical_id": ly_id,
            "canonical_title": canon.get("title", ""),
            "absorbed_id": supp_id,
            "absorbed_title": supp_title,
            "reason": reason,
        })

    # --- Phase E: 压缩重定向传递链、清理内部临时字段、补齐 v4 层级字段与连续排序号 ---
    def resolve_redirect(oid: str) -> str:
        cur = oid
        seen_hop = set()
        while cur in id_redirects and cur not in seen_hop:
            seen_hop.add(cur)
            cur = id_redirects[cur]
        return cur

    final_redirects = {k: resolve_redirect(v) for k, v in id_redirects.items() if resolve_redirect(v) != k}

    final_entries: list[dict[str, Any]] = []
    for idx, e in enumerate(entries):
        if e["id"] in removed_ids:
            continue
        e.pop("_splitParent", None)
        e.pop("_splitLabel", None)
        e["knowledgeTier"] = classify_knowledge_tier(e["category"], e.get("type", ""), e.get("bucket", ""), e.get("title", ""))
        e["typeGroup"] = classify_type_group_v4(e["category"], e.get("type", ""), e.get("bucket", ""), e.get("title", ""))
        final_entries.append(e)

    for order_i, e in enumerate(final_entries, 1):
        e["order"] = order_i

    polish_stats = _polish_all_entries(final_entries, subject=subject)
    report["polish_stats"] = polish_stats
    report["final_count"] = len(final_entries)
    report["removed_count"] = len(removed_ids)
    report["redirect_count"] = len(final_redirects)
    return final_entries, final_redirects, report


# ============================================================================
# 8. 生成人工可复核的《去重与结构优化清单.md》
# ============================================================================
def write_optimization_manifest(reports: list[dict[str, Any]], out_path: Path) -> None:
    lines: list[str] = [
        "# 考研数学全库去重、推论归拢与单题拆分清单（v4.0）",
        "",
        "> 本清单由 `fused_math_app/dedup_and_merge.py` 自动生成。原始多书存档 `fused_knowledge_base/` 保持 100% 只读不动；"
        "所有合并与归拢条目均生成了 `idRedirects` 自动迁移映射，已有复习进度、收藏与笔记零丢失。",
        "",
        "## 一、全局体量变化总览",
        "",
        "| 学科 | 原始条目 | 拆题组数 → 单题卡片 | 保留不可拆题组 | 跨书合并定理 | 归拢依附推论 | 跨书合并重题 | 最终规范条目 | 进度重定向数 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    subj_names = {"math_analysis": "数学分析", "advanced_algebra": "高等代数"}
    for r in reports:
        t_abs = sum(len(x["absorbed"]) for x in r["theorem_merges"])
        c_abs = sum(len(x["folded"]) for x in r["corollary_folds"])
        p_abs = len(r["problem_merges"])
        lines.append(
            f"| **{subj_names.get(r['subject'], r['subject'])}** | {r['raw_count']} | "
            f"{r['split_groups']} 组 → {r['split_into_cards']} 卡 | {r['kept_groups']} 组 | "
            f"{len(r['theorem_merges'])} 处（-{t_abs}） | {len(r['corollary_folds'])} 组（-{c_abs}） | "
            f"{p_abs} 处（-{p_abs}） | **{r['final_count']}** | {r['redirect_count']} |"
        )
    lines.append("")

    for r in reports:
        sname = subj_names.get(r["subject"], r["subject"])
        lines.append(f"## 二、{sname} 详细变更清单")
        lines.append("")

        lines.append(f"### 1. 跨书同义定理合并（{len(r['theorem_merges'])} 处）")
        lines.append("")
        lines.append("| 保留规范条目 | 并入来源条目（详证已追加） | 说明 |")
        lines.append("| :--- | :--- | :--- |")
        for m in r["theorem_merges"]:
            lines.append(f"| `{m['canonical_id']}` {m['canonical_title']} | {'；'.join(m['absorbed'])} | {m['reason']} |")
        lines.append("")

        lines.append(f"### 2. 直接依附推论归拢（{len(r['corollary_folds'])} 组）")
        lines.append("")
        lines.append("| 母定理 / 命题 | 归拢的直接推论（全文并入「附：直接推论」） | 说明 |")
        lines.append("| :--- | :--- | :--- |")
        for f in r["corollary_folds"]:
            lines.append(f"| `{f['parent_id']}` {f['parent_title']} | {'；'.join(f['folded'])} | {f['reason']} |")
        lines.append("")

        lines.append(f"### 3. 跨书完全重复题目合并（{len(r['problem_merges'])} 处）")
        lines.append("")
        lines.append("| 保留规范题目 | 并入跨书同题（另解与来源已追加） | 题目内容 |")
        lines.append("| :--- | :--- | :--- |")
        for p in r["problem_merges"]:
            lines.append(
                f"| `{p['canonical_id']}` {p['canonical_title']} | `{p['absorbed_id']}` {p['absorbed_title']} | {p['reason']} |"
            )
        lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


# ============================================================================
# 9. 公共 JSON 知识库加载器（供 build_app_data.py 与 build_derivatives.py 共用）
# ============================================================================
def classify_sources(subject: str, bucket: str, raw_source: str) -> tuple[list[str], str]:
    """返回 (sourceGroups 列表, 卡片显示的精简来源标签)。"""
    s = (raw_source or "").strip()
    if bucket == "core":
        if subject == "math_analysis":
            return ["core"], "华师大第5版主线"
        return ["core"], "王高代第5版主线"

    if bucket == "fusion":
        label = f"多书深化 · {s}" if s else "多书深化注记"
        groups = ["fusion"]
        if "谢惠民" in s:
            groups.append("xie")
        if "程艺" in s:
            groups.append("cheng")
        if "李扬" in s:
            groups.append("liyang")
        if "王高代" in s or "王萼芳" in s:
            groups.append("wang")
        return groups, label

    if bucket in ("ly_k", "ly_p"):
        return ["liyang"], "李扬强化讲义"

    groups = []
    if "谢惠民" in s:
        groups.append("xie")
    if "程艺" in s:
        groups.append("cheng")
    if "王萼芳" in s or "王高代" in s:
        groups.append("wang")
    if "李扬" in s:
        groups.append("liyang")
    if not groups:
        groups = ["wang" if subject == "advanced_algebra" else "xie"]

    if "谢惠民" in s and "程艺" in s:
        label = "谢惠民 & 程艺"
    elif "谢惠民" in s:
        if "上册" in s or "上" in s:
            label = "谢惠民 · 上册"
        elif "下册" in s or "下" in s:
            label = "谢惠民 · 下册"
        else:
            label = "谢惠民讲义"
    elif "程艺" in s:
        if "第一册" in s:
            label = "程艺 · 第一册"
        elif "第二册" in s:
            label = "程艺 · 第二册"
        elif "第三册" in s:
            label = "程艺 · 第三册"
        else:
            label = "程艺讲义"
    elif "王萼芳" in s or "王高代" in s:
        label = "王高代第5版原书"
    else:
        label = s or "补充资料"

    return groups, label


def get_vol_group(subject: str, ch_num: int, ch_vol: str) -> str:
    if subject == "math_analysis":
        return "下册" if ch_vol == "下册" else "上册"
    return "第1–5章" if 1 <= ch_num <= 5 else "第6–10章及附录"


def load_raw_subject_entries(json_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """读取上游只读知识库 JSON 并生成统一结构的 chapters_meta 与原始 entries 列表。"""
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    subject = raw["subject"]
    prefix = "MA" if subject == "math_analysis" else "AA"

    chapters_meta: list[dict[str, Any]] = []
    entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    order_counter = 0

    def register_entry(entry: dict[str, Any]) -> None:
        nonlocal order_counter
        eid = entry["id"]
        if eid in seen_ids:
            idx = 2
            while f"{eid}-{idx}" in seen_ids:
                idx += 1
            eid = f"{eid}-{idx}"
            entry["id"] = eid
        seen_ids.add(eid)
        order_counter += 1
        entry["order"] = order_counter
        entries.append(entry)

    for ch in raw["chapters"]:
        ch_num = ch["number"]
        ch_slug = ch["slug"]
        ch_title = ch["title"]
        ch_vol = ch["volume"]
        vol_group = get_vol_group(subject, ch_num, ch_vol)

        sec_metas: list[dict[str, Any]] = []
        ch_total = 0
        ch_k = 0
        ch_p = 0

        for sec in ch["sections"]:
            sec_id = sec["id"]
            sec_title = sec["title"]
            sec_book_pages = sec.get("book_pages", "")
            sec_pdf_pages = sec.get("pdf_pages", "")
            sec_refs = sec.get("xie_cheng_refs", [])
            sec_count = 0

            def add_item(
                *,
                eid: str,
                category: str,
                bucket: str,
                raw_src: str,
                raw_type: str,
                code: str,
                title: str,
                primary: str,
                secondary: str,
                difficulty: str,
                origin: str,
                tags: list[str],
            ) -> None:
                nonlocal sec_count, ch_k, ch_p
                src_groups, src_label = classify_sources(subject, bucket, raw_src)
                register_entry({
                    "id": eid,
                    "subject": subject,
                    "category": category,
                    "bucket": bucket,
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group_v4(category, raw_type, bucket, title),
                    "title": title,
                    "primary": primary,
                    "secondary": secondary,
                    "difficulty": difficulty,
                    "origin": origin,
                    "tags": tags,
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                if category == "knowledge":
                    ch_k += 1
                else:
                    ch_p += 1

            for idx, item in enumerate(sec.get("core_theorems", []), 1):
                raw_type = item.get("type") or "定理"
                code = item.get("code") or ""
                title = item.get("title") or code or "主线核心条目"
                display_title = f"{code} · {title}" if code and code not in title else title
                origin_parts = [p for p in [f"书 p.{sec_book_pages}" if sec_book_pages else "", f"PDF p.{sec_pdf_pages}" if sec_pdf_pages else ""] if p]
                add_item(
                    eid=f"{prefix}-CORE-{sec_id}-{idx:02d}",
                    category="knowledge",
                    bucket="core",
                    raw_src="",
                    raw_type=raw_type,
                    code=code,
                    title=display_title,
                    primary=item.get("statement", ""),
                    secondary=item.get("proof_outline", ""),
                    difficulty="",
                    origin=" / ".join(origin_parts),
                    tags=["主线核心", raw_type],
                )

            for idx, item in enumerate(sec.get("fusion_notes", []), 1):
                raw_src = item.get("source", "")
                add_item(
                    eid=f"{prefix}-FUSION-{sec_id}-{idx:02d}",
                    category="knowledge",
                    bucket="fusion",
                    raw_src=raw_src,
                    raw_type="深化注记",
                    code="",
                    title=item.get("topic") or "多书融合深化注记",
                    primary=item.get("content", ""),
                    secondary="",
                    difficulty="",
                    origin=raw_src,
                    tags=["多书深化", "思想贯通"],
                )

            for idx, item in enumerate(sec.get("supplement_knowledge", []), 1):
                raw_type = item.get("type") or "命题"
                code = item.get("code") or ""
                title = item.get("title") or code
                display_title = f"{code} · {title}" if code and code not in title else title
                add_item(
                    eid=item.get("id") or f"{prefix}-SUPPK-{sec_id}-{idx:02d}",
                    category="knowledge",
                    bucket="supp_k",
                    raw_src=item.get("source", ""),
                    raw_type=raw_type,
                    code=code,
                    title=display_title,
                    primary=item.get("statement", ""),
                    secondary=item.get("proof", ""),
                    difficulty="",
                    origin=item.get("origin", ""),
                    tags=list(item.get("tags") or []),
                )

            for idx, item in enumerate(sec.get("liyang_knowledge", []), 1):
                code = item.get("code") or ""
                add_item(
                    eid=item.get("id") or f"{prefix}-LYK-{sec_id}-{idx:02d}",
                    category="knowledge",
                    bucket="ly_k",
                    raw_src=item.get("source", "李扬强化讲义"),
                    raw_type=item.get("type") or "定理",
                    code=code,
                    title=item.get("title") or code,
                    primary=item.get("statement", ""),
                    secondary=item.get("proof", ""),
                    difficulty="",
                    origin=item.get("origin", ""),
                    tags=list(item.get("tags") or []),
                )

            for idx, item in enumerate(sec.get("supplement_problems", []), 1):
                raw_type = item.get("type") or "习题"
                code = item.get("code") or ""
                title = item.get("title") or code
                display_title = f"{code} · {title}" if code and code not in title else title
                add_item(
                    eid=item.get("id") or f"{prefix}-SUPPP-{sec_id}-{idx:02d}",
                    category="problem",
                    bucket="supp_p",
                    raw_src=item.get("source", ""),
                    raw_type=raw_type,
                    code=code,
                    title=display_title,
                    primary=item.get("question", ""),
                    secondary=item.get("solution", ""),
                    difficulty=item.get("difficulty") or "强化",
                    origin=item.get("origin", ""),
                    tags=list(item.get("tags") or []),
                )

            for idx, item in enumerate(sec.get("liyang_problems", []), 1):
                code = item.get("code") or ""
                add_item(
                    eid=item.get("id") or f"{prefix}-LYP-{sec_id}-{idx:02d}",
                    category="problem",
                    bucket="ly_p",
                    raw_src=item.get("source", "李扬强化讲义"),
                    raw_type=item.get("type") or "例题",
                    code=code,
                    title=item.get("title") or code,
                    primary=item.get("question", ""),
                    secondary=item.get("solution", ""),
                    difficulty=item.get("difficulty") or "强化",
                    origin=item.get("origin", ""),
                    tags=list(item.get("tags") or []),
                )

            ch_total += sec_count
            sec_metas.append({
                "id": sec_id,
                "title": sec_title,
                "book_pages": sec_book_pages,
                "pdf_pages": sec_pdf_pages,
                "xie_cheng_refs": sec_refs,
                "count": sec_count,
            })

        chapters_meta.append({
            "slug": ch_slug,
            "number": ch_num,
            "title": ch_title,
            "volume": ch_vol,
            "volGroup": vol_group,
            "book_pages": ch.get("book_pages", ""),
            "pdf_pages": ch.get("pdf_pages", ""),
            "pdf_file": ch.get("pdf_file", ""),
            "summary": ch.get("summary", ""),
            "cross_refs": ch.get("cross_refs", []),
            "sections": sec_metas,
            "knowledgeCount": ch_k,
            "problemCount": ch_p,
            "totalCount": ch_total,
        })

    return raw, chapters_meta, entries
