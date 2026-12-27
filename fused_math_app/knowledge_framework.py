# -*- coding: utf-8 -*-
"""
knowledge_framework.py — 跨书打通的统一知识框架构建器（供模式二“知识库模式”与模式一“按专题刷题”使用）

功能:
1. 将两科全部条目无遗漏地映射到跨教材统一知识专题（数分 9 大模块 / 高代 6 大模块），包括附录、全书总习题与跨章节专题。
2. 为“知识库模式”生成完全去书本化、去来源前缀的 `frameworkTitle`（并为全部裸编号标题提供真实数学概念标题）。
3. 在每个知识专题内按“概念定义 -> 公理/核心定理 -> 判别/性质定理 -> 命题/推论 -> 方法与深化贯通 -> 反例辨析”的逻辑因果链重排 `topicOrder`。
4. 为每个知识专题构建前端可点击的「逻辑因果骨架图 (skeletonNodes)」与「跨模块桥梁 (bridges)」。
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

PROBLEM_TYPE_GROUPS = {"例题", "习题"}
_TAXONOMY_V3_CACHE: dict[str, Any] | None = None


def _load_taxonomy_v3() -> dict[str, Any]:
    global _TAXONOMY_V3_CACHE
    if _TAXONOMY_V3_CACHE is not None:
        return _TAXONOMY_V3_CACHE
    spec_path = Path(__file__).resolve().parent.parent / "fused_knowledge_base" / "spec_v3" / "taxonomy_v3.json"
    if spec_path.is_file():
        _TAXONOMY_V3_CACHE = json.loads(spec_path.read_text(encoding="utf-8"))
    else:
        _TAXONOMY_V3_CACHE = {}
    return _TAXONOMY_V3_CACHE


def get_subject_kp_index(subject: str) -> tuple[dict[str, dict[str, Any]], list[str]]:
    tax = _load_taxonomy_v3()
    subj = (tax.get("subjects") or {}).get(subject) or {}
    kp_map: dict[str, dict[str, Any]] = {}
    for mod in subj.get("modules") or []:
        for st in mod.get("stages") or []:
            for k in st.get("kps") or []:
                kp_map[k["kp_id"]] = {
                    "kp_id": k["kp_id"],
                    "code": k["code"],
                    "title": k["title"],
                    "scope": k.get("scope", ""),
                    "topic_id": k["topic_id"],
                    "stage_idx": k["stage_idx"],
                    "module_title": mod["title"],
                    "stage_title": st["title"],
                }
    return kp_map, list(subj.get("method_tags") or [])

# 132 条数分裸编号标题精确补全映射（按条目标识符一一对应，绝不丢失核心概念名）
MA_BARE_TITLE_MAP: dict[str, str] = {
    "MA-K-0002": "$(x+y)^\\alpha \\le x^\\alpha + y^\\alpha$ 幂次凹凸不等式",
    "MA-K-0007": "基本指对切线不等式（$e^x \\ge x+1$ 与 $\\ln x \\le x-1$）",
    "MA-K-0008": "常见数列增长速度阶链（$\\log_a n \\ll n^\\alpha \\ll b^n \\ll n! \\ll n^n$）",
    "MA-K-0011": "指数和开 $n$ 次方极限公式（$\\lim \\sqrt[n]{\\sum a_k^n}$）",
    "MA-K-0012": "Riemann 和转化为定积分极限公式",
    "MA-K-0023": "数列差分与比值极限的平均值推论（Cauchy-Stolz 特例）",
    "MA-K-0027": "$\\frac{0}{0}$ 型 Stolz 定理",
    "MA-K-0028": "周期可积函数的周期平移积分不变性",
    "MA-K-0014": "Euler 常数型离散和与定积分差极限收敛性",
    "MA-K-0021": "数列差分压缩条件收敛定理",
    "MA-K-0033": "取整函数极限推论（$\\lim_{x\\to\\infty} [xf(x)]/x$）",
    "MA-K-0035": "常用基本等价无穷小/无穷大量公式族",
    "MA-K-0036": "乘除法中的等价无穷小替换定理",
    "MA-K-0040": "单调函数复合 $f[f(x)]$ 的单调递增性",
    "MA-K-0048": "一致连续的数列刻画（双数列距离差准则）",
    "MA-K-0053": "单侧极限存在推开区间一致连续",
    "MA-K-0210": "函数列一致收敛的局部有界性",
    "MA-K-0217": "函数项级数一致收敛的必要条件",
    "MA-K-0220": "函数项级数 Dirichlet 与 Abel 一致收敛判别法",
    "MA-K-0245": "幂级数逐项积分与收敛域端点连续性",
    "MA-K-0384": "第二型曲面积分的对称性与方向判定（一）",
    "MA-K-0385": "第二型曲面积分的对称性与方向判定（二）",
    "MA-K-0050": "开区间一致连续的端点有限极限充要条件",
    "MA-K-0051": "Lipschitz 条件蕴含一致连续性",
    "MA-K-0052": "导数有界蕴含一致连续性（中值定理推论）",
    "MA-K-0054": "公共端点相邻区间上一致连续的拼接性",
    "MA-K-0057": "无穷远处渐近等价于一致连续函数推一致连续",
    "MA-K-0058": "存在斜渐近线推无穷区间一致连续",
    "MA-K-0060": "无穷区间一致连续函数被一次函数控制（$|f(x)/x|$ 有界）",
    "MA-K-0062": "右导数非正推闭区间连续函数单调递减",
    "MA-K-0070": "高阶 Rolle 定理（$n+1$ 互异实根推 $n$ 阶导数有根）",
    "MA-K-0037": "广义幂平均函数的极限与单调性",
    "MA-K-0039": "常见函数的 Peano 余项 Maclaurin 展开表",
    "MA-K-0100": "定积分的区间分割与 Riemann 和基础定义",
    "MA-K-0101": "Riemann 定积分的 $\\varepsilon$-$\\delta$ 定义",
    "MA-K-0103": "Darboux 上和、下和与振幅的定义",
    "MA-K-0106": "加密分割使振幅加权和 $\\sum \\omega_i \\Delta x_i$ 单调不增",
    "MA-K-0107": "有限个点处改变函数值不改变 Riemann 可积性与积分值",
    "MA-K-0108": "仅有单点聚点间断点列的有界函数 Riemann 可积",
    "MA-K-0111": "Riemann 可积函数必存在连续任意小振幅子区间",
    "MA-K-0128": "变上限积分表示与一阶振荡上下界估计",
    "MA-K-0133": "高阶边界零值函数的定积分恒等式",
    "MA-K-0135": "定积分的 Jensen 凸函数不等式",
    "MA-K-0136": "单调递增函数区间平均值的单调比较不等式",
    "MA-K-0115": "正余弦对称区间 $[0,\\pi/2]$ 积分对称恒等式",
    "MA-K-0120": "三角函数幂次关于 $x=\\pi/2$ 的对称性",
    "MA-K-0121": "Wallis 广义公式 $J(m,n) = \\int_0^\\pi \\cos^m x \\sin^n x\\,\\mathrm{d}x$",
    "MA-K-0122": "全周期三角幂积分公式 $K(m,n) = \\int_0^{2\\pi} \\cos^m x \\sin^n x\\,\\mathrm{d}x$",
    "MA-K-0123": "Euler 对数正弦积分 $\\int_0^{\\pi/2} \\ln\\sin x\\,\\mathrm{d}x = -\\frac{\\pi}{2}\\ln 2$",
    "MA-K-0124": "对称消去 $x$ 因子积分公式 $\\int_0^\\pi x f(\\sin x)\\,\\mathrm{d}x$",
    "MA-K-0126": "Dirichlet 核定积分公式",
    "MA-K-0139": "无穷区间反常积分收敛与发散的定义",
    "MA-K-0140": "反常积分 $p$-比较基准结论（$[0,1]$ 瑕积分与 $[1,+\\infty)$ 无穷积分）",
    "MA-K-0141": "反常积分收敛的 Cauchy 准则",
    "MA-K-0147": "无穷积分的线性性、单调性与区间可加性",
    "MA-K-0148": "反常积分敛散判定三大高频极限阶基准",
    "MA-K-0151": "典型振荡积分 $\\int_1^{+\\infty} \\frac{\\sin x}{x^p}\\mathrm{d}x$ 绝对/条件收敛谱系",
    "MA-K-0152": "含奇点与无穷双端积分 $\\int_0^{+\\infty} \\frac{\\sin x}{x^p}\\mathrm{d}x$ 收敛谱系",
    "MA-K-0153": "倒数变换（$x \\mapsto 1/x$）实现瑕积分与无穷积分互化",
    "MA-K-0154": "对数幂积分封闭公式 $\\int_0^1 x^m(\\ln x)^n\\mathrm{d}x$",
    "MA-K-0157": "数项级数、部分和与级数收敛的定义",
    "MA-K-0158": "几何级数（等比级数）敛散性与求和公式",
    "MA-K-0159": "裂项级数 $\\sum(\\frac{1}{a_n}-\\frac{1}{a_{n+1}})$ 收敛与求和结论",
    "MA-K-0161": "差比级数（等差乘等比）求和法",
    "MA-K-0166": "正项级数比值不等式比较判别法",
    "MA-K-0168": "D'Alembert 比式判别法与 Cauchy 根式判别法",
    "MA-K-0178": "收敛级数的结合律（任意加括号不改变收敛性与和）",
    "MA-K-0179": "通项趋于 0 时加括号收敛推原级数收敛判别准则",
    "MA-K-0180": "绝对收敛级数的正负部级数同时收敛性质",
    "MA-K-0181": "有限位移重排（$|f(n)-n| \\le M$）保任意级数敛散性",
    "MA-K-0182": "正项收敛级数的重排不变性",
    "MA-K-0183": "Dirichlet 绝对收敛级数重排定理",
    "MA-K-0185": "绝对收敛级数的二重级数与 Cauchy 乘积乘法定理",
    "MA-K-0186": "Mertens 定理（其一绝对收敛时的 Cauchy 乘积收敛性）",
    "MA-K-0187": "Abel 级数乘法定理（双方及乘积均收敛时的极限乘积）",
    "MA-K-0188": "级数乘幂函数与部分和生成函数关系",
    "MA-K-0189": "级数夹逼反例辨析（通项夹逼收敛未必推中项级数收敛）",
    "MA-K-0191": "函数列一致收敛的 $\\varepsilon$-$N$ 定义",
    "MA-K-0192": "函数列一致收敛的控制数列判别引理",
    "MA-K-0193": "函数列一致收敛的上确界刻画与 Cauchy 准则",
    "MA-K-0215": "函数项级数一致收敛的定义",
    "MA-K-0216": "函数项级数一致收敛推通项一致趋于 0（必要条件）",
    "MA-K-0222": "函数项级数端点发散反推不一致收敛判别推论",
    "MA-K-0223": "一致收敛函数项级数的逐项取极限（可交换）定理",
    "MA-K-0224": "一致收敛函数项级数的逐项连续性（连续和函数）",
    "MA-K-0198": "函数列端点发散反推不一致收敛判别法",
    "MA-K-0200": "开区间一致收敛函数列向端点闭区间延拓的一致收敛与极限交换",
    "MA-K-0205": "一致收敛函数列的逐项定积分与乘权积分交换定理",
    "MA-K-0209": "Arzelà 控制收敛型结论（内闭一致收敛与一致有界推逐项积分）",
    "MA-K-0213": "无穷区间内闭一致收敛与控制函数推无穷积分交换",
    "MA-K-0234": "幂级数的内闭一致收敛性定理",
    "MA-K-0235": "幂级数和函数在收敛域上的连续性",
    "MA-K-0236": "幂级数在收敛区间内的逐项可微与逐项可积定理",
    "MA-K-0237": "幂级数在收敛区间内无穷次逐项求导定理",
    "MA-K-0239": "逐项积分后幂级数端点收敛与和函数可微延拓",
    "MA-K-0240": "几何型基本幂级数和函数公式族",
    "MA-K-0241": "高阶幂级数 $n x^n$ 类和函数递推公式族",
    "MA-K-0242": "$\\arctan x$ 的 Maclaurin 幂级数展开及端点收敛",
    "MA-K-0243": "指数函数 $e^x$ 的幂级数展开及推论",
    "MA-K-0246": "正余弦函数 $\\sin x, \\cos x$ 的幂级数展开",
    "MA-K-0247": "二项式函数 $(1+x)^\\alpha$ 的幂级数展开与边界敛散谱",
    "MA-K-0248": "$\\frac{1}{\\sqrt{1-x}}$ 的中心二项系数幂级数展开",
    "MA-K-0255": "非负系数幂级数在收敛半径左端点的径向极限定理",
    "MA-K-0250": "函数可展开成 Taylor 级数的余项趋零充要判别",
    "MA-K-0253": "带有积分型余项的 Taylor 展开定理",
    "MA-K-0257": "复幂级数收敛圆与 Cauchy-Hadamard 半径公式",
    "MA-K-0259": "复指数函数 $e^z$ 的加法定理与 Euler 公式",
    "MA-K-0261": "Fourier 系数与周期函数 Fourier 级数的定义",
    "MA-K-0279": "Fourier 展开常用三角正交积基础定积分公式",
    "MA-K-0288": "道路连通集与连通集的蕴含关系及反例辨析",
    "MA-K-0303": "多元有界函数上下确界运算法则",
    "MA-K-0307": "多元函数可微蕴含全方向导数存在及梯度内积公式",
    "MA-K-0308": "偏导数在邻域存在且有界蕴含多元函数连续",
    "MA-K-0319": "$k$ 次齐次函数的定义",
    "MA-K-0320": "齐次函数的 Euler 定理",
    "MA-K-0338": "含参量反常积分的定义",
    "MA-K-0339": "含参量反常积分一致收敛的 $\\varepsilon$-$N$ 定义",
    "MA-K-0341": "含参量反常积分一致收敛的余项上确界与 Cauchy 准则",
    "MA-K-0350": "含参量反常积分一致收敛与函数项级数的等价刻画",
    "MA-K-0352": "一致极限与含参量积分交换性质",
    "MA-K-0353": "内闭一致收敛函数列与含参量反常积分的极限定理",
    "MA-K-0354": "内闭一致收敛函数项级数与含参量反常积分的逐项积分定理",
    "MA-K-0355": "含参指数余弦 Fourier 积分公式 $\\int_0^{+\\infty} e^{-px^2}\\cos rx\\,\\mathrm{d}x$",
    "MA-K-0356": "Dawson 型积分公式 $\\int_0^{+\\infty} e^{-x^2}\\sin 2rx\\,\\mathrm{d}x$",
    "MA-K-0359": "Beta 函数与 Gamma 函数的联系公式 $B(p,q)=\\frac{\\Gamma(p)\\Gamma(q)}{\\Gamma(p+q)}$",
    "MA-K-0369": "平面有向光滑曲线单位切向量与两类曲线积分转化",
    "MA-K-0370": "空间有向光滑曲线切方向余弦与两类曲线积分转化",
    "MA-K-0372": "绕奇点向量场的 Green 公式与曲线积分路径绕数",
    "MA-K-0373": "椭圆型向量场环路积分 $\\oint \\frac{x\\mathrm{d}y-y\\mathrm{d}x}{ax^2+2bxy+cy^2}$ 值定理",
    "MA-K-0375": "平面二阶连续可微函数的 Green 第一恒等式与环路法向导数",
    "MA-K-0361": "特殊偏心圆与双纽线的极坐标方程汇总",
    "MA-K-0362": "广义极坐标变换与 Jacobi 行列式公式",
    "MA-K-0363": "重积分第一中值定理",
    "MA-K-0365": "球体上线性组合函数积分化为一维定积分公式",
    "MA-K-0377": "正交变换下的三重积分变量替换不变性",
    "MA-K-0378": "单位球内函数 $(1-r^2)$ 延拓与球对称积分简化",
    "MA-K-0383": "Gauss 公式在原点奇性球面通量（$4\\pi$ 立体角定理）中的推论",
    "MA-K-0387": "空间单连通区域第二型曲线积分与路径无关四大等价条件",
}

# 高代全书总习题 (WANG-P-TOT-*) 精准归口至 6 大高代统一专题
AA_TOT_TOPIC_MAP: dict[str, str] = {
    "WANG-P-TOT-01to08-Q1": "aa_det_sys",
    "WANG-P-TOT-01to08-Q2": "aa_det_sys",
    "WANG-P-TOT-01to08-Q3": "aa_det_sys",
    "WANG-P-TOT-01to08-Q4": "aa_euclid_quad",
    "WANG-P-TOT-01to08-Q5": "aa_jordan_spec",
    "WANG-P-TOT-01to08-Q6": "aa_det_sys",
    "WANG-P-TOT-01to08-Q7": "aa_euclid_quad",
    "WANG-P-TOT-01to08-Q8": "aa_det_sys",
    "WANG-P-TOT-09to16-Q1": "aa_poly",
    "WANG-P-TOT-09to16-Q2": "aa_matrix",
    "WANG-P-TOT-09to16-Q3": "aa_jordan_spec",
    "WANG-P-TOT-09to16-Q4": "aa_matrix",
    "WANG-P-TOT-09to16-Q5": "aa_jordan_spec",
    "WANG-P-TOT-09to16-Q6": "aa_euclid_quad",
    "WANG-P-TOT-09to16-Q7": "aa_euclid_quad",
    "WANG-P-TOT-09to16-Q8": "aa_euclid_quad",
    "WANG-P-TOT-17to25-Q1": "aa_poly",
    "WANG-P-TOT-17to25-Q2": "aa_euclid_quad",
    "WANG-P-TOT-17to25-Q3": "aa_poly",
    "WANG-P-TOT-17to25-Q4": "aa_euclid_quad",
    "WANG-P-TOT-17to25-Q6": "aa_euclid_quad",
    "WANG-P-TOT-17to25-Q7": "aa_poly",
    "WANG-P-TOT-17to25-Q8": "aa_poly",
    "WANG-P-TOT-17to25-Q9": "aa_poly",
    "WANG-P-TOT-26to33-Q1": "aa_poly",
    "WANG-P-TOT-26to33-Q2": "aa_poly",
    "WANG-P-TOT-26to33-Q4": "aa_poly",
    "WANG-P-TOT-26to33-Q5": "aa_space_map",
    "WANG-P-TOT-26to33-Q6": "aa_matrix",
    "WANG-P-TOT-26to33-Q7": "aa_space_map",
    "WANG-P-TOT-34to40-Q1": "aa_jordan_spec",
    "WANG-P-TOT-34to40-Q2": "aa_jordan_spec",
    "WANG-P-TOT-34to40-Q3": "aa_jordan_spec",
    "WANG-P-TOT-34to40-Q4": "aa_jordan_spec",
    "WANG-P-TOT-34to40-Q5": "aa_matrix",
    "WANG-P-TOT-34to40-Q6": "aa_jordan_spec",
    "WANG-P-TOT-34to40-Q7": "aa_jordan_spec",
}

# ==============================================================================
# 统一知识专题目录定义（含子链 Stage、因果骨架图节点与跨模块桥梁）
# ==============================================================================

MA_TOPICS: list[dict[str, Any]] = [
    {
        "id": "ma_limit",
        "title": "实数完备性与极限论",
        "subtitle": "Dedekind/Cantor 实数构造 → 完备性七大等价定理 → 数列与函数极限体系",
        "subchains": ["实数构造与确界", "完备性七大等价定理", "数列极限与单调迭代", "函数极限与局部阶估计"],
        "skeletonNodes": [
            {"key": "const", "label": "实数公理与构造", "tier": "定义/构造", "keywords": ["实数", "Dedekind", "Cauchy 列", "十进小数"]},
            {"key": "sup", "label": "确界原理", "tier": "公理起点", "keywords": ["确界原理"]},
            {"key": "equiv7", "label": "完备性七定理循环等价", "tier": "核心等价", "keywords": ["完备性", "单调有界", "区间套", "Bolzano", "Heine-Borel", "Cauchy"]},
            {"key": "seq", "label": "数列极限 · Stolz/压缩迭代", "tier": "计算推论", "keywords": ["Stolz", "迭代", "压缩映射"]},
            {"key": "fun", "label": "函数极限 · Heine 归结与无穷小阶", "tier": "桥梁", "keywords": ["Heine", "归结原理", "等价无穷小"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_cont", "label": "紧致性与一致连续", "direction": "out"},
            {"targetTopicId": "ma_diff", "label": "中值定理完备性证明", "direction": "out"},
            {"targetTopicId": "ma_series", "label": "级数 Cauchy 收敛体系", "direction": "out"},
        ],
    },
    {
        "id": "ma_cont",
        "title": "函数特性与连续性理论",
        "subtitle": "间断分类与局部保号 → 闭区间连续四大全局性质 → 一致连续与 Lipschitz 控制",
        "subchains": ["函数特性与间断点", "闭区间连续全局性质", "一致连续性与紧致判定"],
        "skeletonNodes": [
            {"key": "local", "label": "点连续与间断点分类", "tier": "定义", "keywords": ["连续", "间断", "Dirichlet", "Riemann"]},
            {"key": "compact", "label": "有界性 · 最值 · 介值与反函数", "tier": "核心定理", "keywords": ["有界性", "最值", "介值", "零点"]},
            {"key": "unif", "label": "Cantor 一致连续定理", "tier": "核心定理", "keywords": ["Cantor", "一致连续"]},
            {"key": "lip", "label": "端点极限 · Lipschitz 与渐近控制", "tier": "判别深化", "keywords": ["Lipschitz", "端点", "渐近线", "双数列"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_limit", "label": "区间套与有限覆盖支撑", "direction": "in"},
            {"targetTopicId": "ma_diff", "label": "介值推 Darboux 与 Rolle", "direction": "out"},
            {"targetTopicId": "ma_integral", "label": "连续函数必 Riemann 可积", "direction": "out"},
        ],
    },
    {
        "id": "ma_diff",
        "title": "一元微分学、中值定理与凸性",
        "subtitle": "导数微分几何意义 → Rolle-Lagrange-Cauchy 中值谱系 → Taylor 展开与凸分析",
        "subchains": ["导数微分与高阶运算法则", "微分中值定理与 Darboux 性质", "Taylor 展开与函数凸性极值"],
        "skeletonNodes": [
            {"key": "deriv", "label": "可导与可微 · Leibniz 高阶公式", "tier": "定义/法则", "keywords": ["可微", "导数", "Leibniz"]},
            {"key": "darboux", "label": "Fermat 与 Darboux 介值定理", "tier": "关键性质", "keywords": ["Fermat", "Darboux"]},
            {"key": "mvt", "label": "Rolle → Lagrange → Cauchy 链", "tier": "核心定理", "keywords": ["Rolle", "Lagrange", "Cauchy", "中值"]},
            {"key": "taylor", "label": "Peano/Lagrange/积分余项 Taylor 公式", "tier": "核心定理", "keywords": ["Taylor", "泰勒", "Maclaurin"]},
            {"key": "convex", "label": "凸函数 Jensen/Young/Hölder 链", "tier": "深化应用", "keywords": ["凸", "Jensen", "不等式"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_cont", "label": "基于最值与介值定理", "direction": "in"},
            {"targetTopicId": "ma_integral", "label": "原函数与 Newton-Leibniz", "direction": "out"},
            {"targetTopicId": "ma_multivar_diff", "label": "向全微分与高维 Taylor 推广", "direction": "out"},
        ],
    },
    {
        "id": "ma_integral",
        "title": "不定积分与定积分（Riemann 可积）",
        "subtitle": "原函数封闭结构 → Darboux 和与 Lebesgue 可积充要刻画 → 微积分基本定理与不等式",
        "subchains": ["原函数与不定积分算法", "Darboux 和与 Riemann 可积理论", "微积分基本定理、估值与几何应用"],
        "skeletonNodes": [
            {"key": "prim", "label": "原函数构造与有理三角无理积分", "tier": "定义/方法", "keywords": ["原函数", "分部积分", "不定积分"]},
            {"key": "darboux", "label": "Darboux 上下和与振幅准则", "tier": "可积核心", "keywords": ["Darboux", "上和", "振幅", "分割"]},
            {"key": "lebesgue", "label": "Riemann 可积充要与零测度集", "tier": "深层定理", "keywords": ["Lebesgue", "零测", "Riemann 可积"]},
            {"key": "ftc", "label": "变限积分与 Newton-Leibniz 公式", "tier": "基本定理", "keywords": ["变限", "Newton", "牛顿"]},
            {"key": "ineq", "label": "双积分中值 · Cauchy-Schwarz 与 Wallis", "tier": "推论/应用", "keywords": ["积分中值", "Wallis", "Euler 对数"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_diff", "label": "微分与积分互逆闭环", "direction": "in"},
            {"targetTopicId": "ma_series", "label": "积分判别法与反常积分延拓", "direction": "out"},
            {"targetTopicId": "ma_multivar_int", "label": "推广至 Jordan 测度与重积分", "direction": "out"},
        ],
    },
    {
        "id": "ma_series",
        "title": "反常积分与数项级数",
        "subtitle": "无穷与瑕积分 Cauchy 准则 → 正项级数阶链判别 → 一般项 Abel-Dirichlet 与重排乘法",
        "subchains": ["反常积分敛散与对称判别", "正项级数与阶标尺判别体系", "一般项级数、重排与 Cauchy 乘积"],
        "skeletonNodes": [
            {"key": "imp", "label": "反常积分收敛定义与 p-基准", "tier": "连续模拟", "keywords": ["反常积分", "无穷积分", "瑕积分"]},
            {"key": "pos", "label": "正项比较 · 比式/根式 · Raabe/积分判别", "tier": "正项判别", "keywords": ["正项", "D'Alembert", "Raabe", "比较"]},
            {"key": "gen", "label": "Abel 与 Dirichlet 判别法", "tier": "条件收敛", "keywords": ["Dirichlet", "Abel", "Leibniz", "分部求和"]},
            {"key": "rearr", "label": "绝对/条件收敛与 Riemann 重排", "tier": "深层定理", "keywords": ["重排", "绝对收敛", "条件收敛"]},
            {"key": "prod", "label": "Cauchy 乘积与 Mertens/Abel 乘法定理", "tier": "级数乘法", "keywords": ["乘积", "Mertens"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_integral", "label": "积分判别与分部积分模拟", "direction": "in"},
            {"targetTopicId": "ma_func_series", "label": "M 判别法与 Abel-Dirichlet 推广", "direction": "out"},
        ],
    },
    {
        "id": "ma_func_series",
        "title": "一致收敛、幂级数与 Fourier 分析",
        "subtitle": "一致收敛保分析性质 → 幂级数内闭一致收敛与解析性 → 三角正交与 Fourier 收敛",
        "subchains": ["函数列/级数一致收敛与三换定理", "幂级数收敛域、Abel 定理与幂展开", "正交系、Fourier 展开与 Parseval 等式"],
        "skeletonNodes": [
            {"key": "unif", "label": "一致收敛定义 · M/Abel/Dirichlet 判别", "tier": "核心框架", "keywords": ["一致收敛", "Weierstrass", "Dini"]},
            {"key": "exch", "label": "极限、连续、求导与积分顺序交换", "tier": "四大定理", "keywords": ["逐项积分", "逐项求导", "逐项极限", "Arzelà"]},
            {"key": "power", "label": "幂级数收敛半径与内闭一致收敛", "tier": "特化分析", "keywords": ["幂级数", "收敛半径", "Hadamard"]},
            {"key": "abel", "label": "Abel 第二定理与 Taylor 展开充要性", "tier": "边界与解析", "keywords": ["Abel 第二定理", "Taylor 级数", "Maclaurin"]},
            {"key": "fourier", "label": "Riemann-Lebesgue · Dirichlet 核与 Parseval", "tier": "正交展开", "keywords": ["Fourier", "傅里叶", "Parseval", "Dirichlet 核"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_series", "label": "数项判别法升维至函数列", "direction": "in"},
            {"targetTopicId": "ma_param", "label": "完全同构迁移至含参量积分", "direction": "out"},
        ],
    },
    {
        "id": "ma_param",
        "title": "含参量积分与 Euler 积分",
        "subtitle": "含参常义积分 Leibniz 微分 → 含参广义积分一致收敛与换序 → Gamma 与 Beta 特殊函数",
        "subchains": ["含参常义积分连续/可微/可积性", "含参反常积分一致收敛与分析性质", "Gamma 与 Beta 函数（余元/倍元/Stirling）"],
        "skeletonNodes": [
            {"key": "prop", "label": "含参常义积分连续与 Leibniz 求导", "tier": "基础定理", "keywords": ["Leibniz", "含参量正常积分"]},
            {"key": "imp", "label": "含参反常一致收敛 · M/Abel/Dirichlet", "tier": "判别定理", "keywords": ["含参量反常积分", "一致收敛"]},
            {"key": "swap", "label": "积分号下求导与无穷积分换序", "tier": "计算神技", "keywords": ["Dirichlet 积分", "Gauss", "交换积分"]},
            {"key": "euler", "label": "Gamma/Beta 函数与余元/B-Γ 关系", "tier": "特殊函数", "keywords": ["Gamma", "Beta", "欧拉积分", "Stirling"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_func_series", "label": "离散求和 ↔ 连续积分对偶", "direction": "in"},
            {"targetTopicId": "ma_multivar_int", "label": "Fubini 换序证 B-Γ 公式", "direction": "out"},
        ],
    },
    {
        "id": "ma_multivar_diff",
        "title": "多元极限、微分与隐函数理论",
        "subtitle": "欧氏空间紧致连通拓扑 → Fréchet 全微分与链式法则 → 隐/逆映射与流形条件极值",
        "subchains": ["欧氏空间拓扑与多元极限连续", "偏导、全微分、方向导数与无约束极值", "隐映射、逆映射、微分同胚与流形条件极值"],
        "skeletonNodes": [
            {"key": "topo", "label": "欧氏完备 · 紧集与道路连通", "tier": "拓扑底座", "keywords": ["连通", "紧", "多元函数极限"]},
            {"key": "diff", "label": "全微分 · Fréchet 导数与混合偏导对称", "tier": "核心定义", "keywords": ["全微分", "可微", "Fréchet", "混合偏导"]},
            {"key": "grad", "label": "方向导数、梯度与高维 Taylor/极值", "tier": "分析工具", "keywords": ["梯度", "方向导数", "Hessian", "极值"]},
            {"key": "imp", "label": "逆映射定理与隐函数（组）定理", "tier": "核心定理", "keywords": ["隐函数", "逆映射", "Jacobi"]},
            {"key": "manif", "label": "切空间与 Lagrange 乘数法二阶判别", "tier": "几何流形", "keywords": ["条件极值", "切平面", "Lagrange", "流形"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_diff", "label": "一维中值与 Taylor 高维推广", "direction": "in"},
            {"targetTopicId": "ma_multivar_int", "label": "微分同胚提供重积分换元 Jacobi", "direction": "out"},
        ],
    },
    {
        "id": "ma_multivar_int",
        "title": "重积分、曲线曲面积分与场论",
        "subtitle": "Jordan 测度与重积分变元替换 → 一/二型线面积分 → Green-Gauss-Stokes 与调和场论",
        "subchains": ["Jordan 测度、二重/三重积分与 Jacobi 换元", "两类曲线积分与平面 Green 公式", "两类曲面积分、Gauss/Stokes 与调和函数"],
        "skeletonNodes": [
            {"key": "jordan", "label": "Jordan 可测集与 Fubini 化累次积分", "tier": "测度基础", "keywords": ["Jordan", "Fubini", "二重积分", "三重积分"]},
            {"key": "jacobi", "label": "柱球广义坐标与 Jacobi 行列式换元", "tier": "计算定理", "keywords": ["球坐标", "极坐标", "Jacobi", "对称性"]},
            {"key": "curve", "label": "两类曲线积分与 Green 公式（绕数）", "tier": "二维边界", "keywords": ["曲线积分", "Green", "格林"]},
            {"key": "surf", "label": "曲面积分与 Gauss 散度 / Stokes 旋度", "tier": "三维边界", "keywords": ["曲面积分", "Gauss", "Stokes"]},
            {"key": "field", "label": "保守场路径无关与调和函数极值原理", "tier": "场论统一", "keywords": ["场论", "路径无关", "调和函数", "散度"]},
        ],
        "bridges": [
            {"targetTopicId": "ma_multivar_diff", "label": "由 Jacobi 微分与隐函数几何驱动", "direction": "in"},
            {"targetTopicId": "ma_param", "label": "重积分换序导出含参反常值", "direction": "in"},
        ],
    },
]

AA_TOPICS: list[dict[str, Any]] = [
    {
        "id": "aa_poly",
        "title": "多项式代数与因式分解理论",
        "subtitle": "带余除法与 Bézout 理想 → 唯一析因分解与重因式 → 复/实/有理域分解与对称恒等式",
        "subchains": ["带余除法、最大公因式与 Bézout 等式", "不可约多项式、唯一分解与微商重因式", "数域特化（代数基本定理/Eisenstein/Lagrange/Newton）"],
        "skeletonNodes": [
            {"key": "div", "label": "带余除法与 Euclid 辗转相除", "tier": "代数底座", "keywords": ["带余除法", "整除"]},
            {"key": "gcd", "label": "最大公因式 · Bézout 等式与互素", "tier": "核心定理", "keywords": ["最大公因式", "Bézout", "中国剩余"]},
            {"key": "ufd", "label": "唯一析因分解与重因式微商判别", "tier": "结构定理", "keywords": ["不可约", "唯一分解", "重因式"]},
            {"key": "field", "label": "代数基本定理与实系数共轭分解", "tier": "复/实域", "keywords": ["复数", "实系数", "代数基本定理"]},
            {"key": "rat", "label": "本原多项式 · Eisenstein · Lagrange 插值与 Newton 幂和", "tier": "有理/对称", "keywords": ["Eisenstein", "有理根", "Lagrange", "Newton"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_jordan_spec", "label": "互素分解零化多项式引出不变子空间直和", "direction": "out"},
            {"targetTopicId": "aa_det_sys", "label": "Vandermonde 行列式与多项式插值", "direction": "out"},
        ],
    },
    {
        "id": "aa_det_sys",
        "title": "行列式、线性相关性与线性方程组",
        "subtitle": "排列逆序与 Laplace 展开 → 线性相关性替换定理 → Gauss 消元与解空间结构",
        "subchains": ["行列式公理化定义、性质与降阶计算技巧", "向量线性相关性、替换定理与极大无关组秩", "Cramer 法则与线性方程组解空间结构"],
        "skeletonNodes": [
            {"key": "detdef", "label": "行列式定义、基本性质与范德蒙德", "tier": "定义/工具", "keywords": ["行列式", "Vandermonde", "三对角", "循环"]},
            {"key": "laplace", "label": "按行列展开 · Laplace 定理与 Cramer", "tier": "核心展开", "keywords": ["Laplace", "代数余子式", "Cramer"]},
            {"key": "indep", "label": "线性相关/无关与替换定理", "tier": "几何核心", "keywords": ["线性相关", "替换定理", "向量组的秩"]},
            {"key": "sol", "label": "齐次基础解系与非齐次通解结构", "tier": "核心定理", "keywords": ["基础解系", "线性方程组", "通解"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_matrix", "label": "初等变换与矩阵秩统一刻画", "direction": "out"},
            {"targetTopicId": "aa_space_map", "label": "替换定理直接生成抽象线性空间维数", "direction": "out"},
        ],
    },
    {
        "id": "aa_matrix",
        "title": "矩阵代数、秩理论与分块初等变换",
        "subtitle": "初等矩阵与逆/伴随代数 → 满秩分解与 Sylvester 秩不等式 → 分块打洞与 Schur 补",
        "subchains": ["矩阵代数、特殊阵族与可逆/伴随阵", "矩阵秩不等式、满秩分解与等价标准形", "分块矩阵初等变换、打洞原理与 Schur 补"],
        "skeletonNodes": [
            {"key": "alg", "label": "矩阵运算、迹与特殊阵（幂零/幂等/秩1）", "tier": "基础结构", "keywords": ["迹", "幂零", "秩$1$", "对角"]},
            {"key": "inv", "label": "可逆判别、伴随矩阵 $A^*$ 与逆的分式技巧", "tier": "核心工具", "keywords": ["逆矩阵", "伴随", "捉逆"]},
            {"key": "rank", "label": "Frobenius/Sylvester 秩不等式与满秩分解", "tier": "核心定理", "keywords": ["秩不等式", "满秩分解", "Sylvester"]},
            {"key": "block", "label": "分块初等变换 · 打洞降维与 Schur 补", "tier": "高阶方法", "keywords": ["分块", "打洞", "Schur"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_det_sys", "label": "推广方程组秩判别与消元", "direction": "in"},
            {"targetTopicId": "aa_space_map", "label": "等价标准形对应线性映射双基简化", "direction": "out"},
        ],
    },
    {
        "id": "aa_space_map",
        "title": "线性空间、直和同构与线性变换结构",
        "subtitle": "基/维数/坐标同构 → 子空间和交与直和分解 → 线性映射核值域与对偶空间",
        "subchains": ["线性空间公理、基变换与同构", "子空间和交维数公式与直和分解", "线性映射矩阵表示、核值域与对偶空间"],
        "skeletonNodes": [
            {"key": "basis", "label": "基、维数、坐标与同构定理", "tier": "结构底座", "keywords": ["基", "维数", "同构", "覆盖定理"]},
            {"key": "sub", "label": "和与交维数公式 · 直和充要刻画", "tier": "分解核心", "keywords": ["维数公式", "直和", "和与交"]},
            {"key": "map", "label": "线性变换在不同基下的相似矩阵", "tier": "算子桥梁", "keywords": ["线性变换", "矩阵的相似", "过渡矩阵"]},
            {"key": "kerim", "label": "秩-零化度定理（值域与核维数）", "tier": "核心定理", "keywords": ["核与值域", "值域", "维数"]},
            {"key": "dual", "label": "线性函数、对偶基与二次对偶自然同构", "tier": "对偶升华", "keywords": ["线性函数", "对偶空间", "对偶基"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_matrix", "label": "矩阵等价/相似的几何本体", "direction": "in"},
            {"targetTopicId": "aa_jordan_spec", "label": "不变子空间直和分解通向标准形", "direction": "out"},
            {"targetTopicId": "aa_euclid_quad", "label": "对偶映射自然延伸为双线性函数", "direction": "out"},
        ],
    },
    {
        "id": "aa_jordan_spec",
        "title": "特征值、最小多项式、λ-矩阵与标准形",
        "subtitle": "特征谱与可对角化 → 不变子空间与最小多项式 → λ-矩阵 Smith/Jordan/有理标准形统一",
        "subchains": ["特征值、特征向量与相似对角化判别", "不变子空间、核空间分解与最小多项式", "λ-矩阵 Smith 标准形、循环分解与中心化子"],
        "skeletonNodes": [
            {"key": "eigen", "label": "特征多项式与 Cayley-Hamilton 定理", "tier": "谱起点", "keywords": ["特征值", "Cayley", "特征多项式"]},
            {"key": "diag", "label": "矩阵可对角化四大等价充要条件", "tier": "核心分支", "keywords": ["对角化", "幂等"]},
            {"key": "minpoly", "label": "最小多项式与准素不变子空间分解", "tier": "几何核心", "keywords": ["最小多项式", "不变子空间", "核分解"]},
            {"key": "smith", "label": "$\\lambda$-矩阵 Smith 标准形与三大因子", "tier": "代数核心", "keywords": ["$\\lambda$", "不变因子", "初等因子", "行列式因子"]},
            {"key": "jordan", "label": "Jordan 与有理标准形等价统一 · 中心化子", "tier": "终极统合", "keywords": ["循环分解", "有理标准形", "若尔当", "Jordan", "中心化子"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_poly", "label": "由多项式 Bézout/互素提供主理想分解", "direction": "in"},
            {"targetTopicId": "aa_space_map", "label": "循环子空间实现核与矩阵分块统一", "direction": "in"},
            {"targetTopicId": "aa_euclid_quad", "label": "对称与正规矩阵谱必可实正交/酉对角化", "direction": "out"},
        ],
    },
    {
        "id": "aa_euclid_quad",
        "title": "内积空间、二次型与双线性辛空间",
        "subtitle": "二次型合同惯性与正定 → 内积度量与正交镜像分解 → 实对称/酉正规谱定理与辛空间",
        "subchains": ["二次型合同标准形、惯性定理与正定判定", "欧氏内积、Schmidt 正交与 Cartan 反射分解", "实对称谱定理、酉正规算子与双线性辛空间"],
        "skeletonNodes": [
            {"key": "quad", "label": "矩阵合同、惯性定理与正定主子式", "tier": "双线性实形", "keywords": ["二次型", "合同", "正定", "Hadamard"]},
            {"key": "inner", "label": "内积 · Cauchy-Schwarz 与度量矩阵", "tier": "几何度量", "keywords": ["内积", "度量矩阵", "标准正交基"]},
            {"key": "orth", "label": "正交/酉变换与 Cartan-Dieudonné 反射", "tier": "保距算子", "keywords": ["正交变换", "QR", "镜面反射"]},
            {"key": "spec", "label": "实对称与正规算子正交/酉谱定理", "tier": "最高谱论", "keywords": ["对称变换", "实对称", "正规变换", "酉空间"]},
            {"key": "symp", "label": "一般双线性函数与辛空间 Witt 定理", "tier": "现代几何", "keywords": ["双线性", "辛空间", "Witt"]},
        ],
        "bridges": [
            {"targetTopicId": "aa_jordan_spec", "label": "受限为无亏损的半单正交标准形", "direction": "in"},
            {"targetTopicId": "aa_space_map", "label": "内积诱导自伴随 $V \\cong V^*$", "direction": "in"},
        ],
    },
]

# 章节与节号到统一专题 ID 的全覆盖映射
MA_SECTION_OVERRIDES: dict[tuple[str, str], str] = {
    ("ch01_实数集与函数", "1.1"): "ma_limit",
    ("ch01_实数集与函数", "1.2"): "ma_limit",
    ("ch01_实数集与函数", "1.3"): "ma_cont",
    ("ch01_实数集与函数", "1.4"): "ma_cont",
}

MA_CHAPTER_MAP: dict[str, str] = {
    "app01_实数理论": "ma_limit",
    "ch02_数列极限": "ma_limit",
    "ch03_函数极限": "ma_limit",
    "ch07_实数的完备性": "ma_limit",
    "ch04_函数的连续性": "ma_cont",
    "ch05_导数和微分": "ma_diff",
    "ch06_微分中值定理及其应用": "ma_diff",
    "ch08_不定积分": "ma_integral",
    "ch09_定积分": "ma_integral",
    "ch10_定积分的应用": "ma_integral",
    "ch11_反常积分": "ma_series",
    "ch12_数项级数": "ma_series",
    "ch13_函数列与函数项级数": "ma_func_series",
    "ch14_幂级数": "ma_func_series",
    "ch15_傅里叶级数": "ma_func_series",
    "ch19_含参量积分": "ma_param",
    "ch16_多元函数的极限与连续": "ma_multivar_diff",
    "ch17_多元函数微分学": "ma_multivar_diff",
    "ch18_隐函数定理及其应用": "ma_multivar_diff",
    "ch23_向量函数微分学": "ma_multivar_diff",
    "ch20_曲线积分": "ma_multivar_int",
    "ch21_重积分": "ma_multivar_int",
    "ch22_曲面积分": "ma_multivar_int",
}

AA_SECTION_OVERRIDES: dict[tuple[str, str], str] = {
    ("ch07_线性变换", "7.1"): "aa_space_map",
    ("ch07_线性变换", "7.3"): "aa_space_map",
    ("ch07_线性变换", "7.2"): "aa_jordan_spec",
    ("ch07_线性变换", "7.4"): "aa_jordan_spec",
    ("ch10_双线性函数与辛空间", "10.1"): "aa_space_map",
    ("ch10_双线性函数与辛空间", "10.2"): "aa_euclid_quad",
}

AA_CHAPTER_MAP: dict[str, str] = {
    "ch01_多项式": "aa_poly",
    "ch02_行列式": "aa_det_sys",
    "ch03_线性方程组": "aa_det_sys",
    "ch04_矩阵": "aa_matrix",
    "ch06_线性空间": "aa_space_map",
    "ch08_λ-矩阵": "aa_jordan_spec",
    "app_附录与总览": "aa_jordan_spec",
    "ch05_二次型": "aa_euclid_quad",
    "ch09_欧几里得空间": "aa_euclid_quad",
}


def resolve_topic_id(subject: str, entry: dict[str, Any]) -> str:
    eid = entry.get("id", "")
    ch = entry.get("chapterSlug", "")
    sec = entry.get("sectionId", "")
    if subject == "math_analysis":
        if (ch, sec) in MA_SECTION_OVERRIDES:
            return MA_SECTION_OVERRIDES[(ch, sec)]
        if ch in MA_CHAPTER_MAP:
            return MA_CHAPTER_MAP[ch]
        return "ma_limit"
    else:
        if eid in AA_TOT_TOPIC_MAP:
            return AA_TOT_TOPIC_MAP[eid]
        if (ch, sec) in AA_SECTION_OVERRIDES:
            return AA_SECTION_OVERRIDES[(ch, sec)]
        if ch in AA_CHAPTER_MAP:
            return AA_CHAPTER_MAP[ch]
        return "aa_jordan_spec"


def _substage_index(subject: str, topic_id: str, entry: dict[str, Any]) -> int:
    """将各模块内部条目划分到因果子链阶段（决定骨架先后，再按定义→定理→推论→方法→反例排）。"""
    ch = entry.get("chapterSlug", "")
    sec = entry.get("sectionId", "")
    title = entry.get("title", "")

    if subject == "math_analysis":
        if topic_id == "ma_limit":
            if ch in ("ch01_实数集与函数", "app01_实数理论"):
                return 0
            if ch == "ch07_实数的完备性":
                return 1
            if ch == "ch02_数列极限":
                return 2
            return 3
        if topic_id == "ma_cont":
            if ch == "ch01_实数集与函数" or sec == "4.1":
                return 0
            if "一致连续" in title or "Lipschitz" in title or entry.get("id", "") in {
                "MA-K-0047", "MA-K-0048", "MA-K-0050", "MA-K-0051", "MA-K-0052",
                "MA-K-0054", "MA-K-0057", "MA-K-0058", "MA-K-0060", "MA-CORE-4.2-05",
                "MA-CORE-4.2-06", "MA-CORE-4.2-07",
            }:
                return 2
            return 1
        if topic_id == "ma_diff":
            if ch == "ch05_导数和微分":
                return 0
            if sec in ("6.1", "6.2"):
                return 1
            return 2
        if topic_id == "ma_integral":
            if ch == "ch08_不定积分":
                return 0
            if sec in ("9.1", "9.2", "9.3"):
                return 1
            return 2
        if topic_id == "ma_series":
            if ch == "ch11_反常积分":
                return 0
            if sec in ("12.1", "12.2"):
                return 1
            return 2
        if topic_id == "ma_func_series":
            if ch == "ch13_函数列与函数项级数":
                return 0
            if ch == "ch14_幂级数":
                return 1
            return 2
        if topic_id == "ma_param":
            return {"19.1": 0, "19.2": 1, "19.3": 2}.get(sec, 1)
        if topic_id == "ma_multivar_diff":
            if ch == "ch16_多元函数的极限与连续":
                return 0
            if ch == "ch17_多元函数微分学":
                return 1
            return 2
        if topic_id == "ma_multivar_int":
            if ch == "ch21_重积分" and sec != "21.2":
                return 0
            if ch == "ch20_曲线积分" or sec == "21.2":
                return 1
            return 2
    else:
        if topic_id == "aa_poly":
            if sec in ("1.1", "1.2"):
                return 0
            if sec in ("1.3", "1.4"):
                return 1
            return 2
        if topic_id == "aa_det_sys":
            if ch == "ch02_行列式":
                return 0
            if sec in ("3.1", "3.2"):
                return 1
            return 2
        if topic_id == "aa_matrix":
            if sec in ("4.1", "4.3"):
                return 0
            if sec == "4.2":
                return 1
            return 2
        if topic_id == "aa_space_map":
            if ch == "ch06_线性空间" and sec == "6.1":
                return 0
            if ch == "ch06_线性空间":
                return 1
            return 2
        if topic_id == "aa_jordan_spec":
            if sec == "7.2":
                return 0
            if sec == "7.4":
                return 1
            return 2
        if topic_id == "aa_euclid_quad":
            if ch == "ch05_二次型":
                return 0
            if sec in ("9.1", "9.2"):
                return 1
            return 2
    return 0


def _causal_role_tier(entry: dict[str, Any]) -> int:
    """在每个知识子阶段内，按数学因果链排序：定义(0) -> 核心/公理定理(1) -> 一般定理/引理(2) -> 命题/推论(3) -> 反例(4)。"""
    tg = entry.get("typeGroup") or entry.get("type") or ""
    t = entry.get("title", "")
    if tg == "反例":
        return 4
    if tg == "定义":
        return 0
    if tg == "定理":
        if entry.get("bucket") == "core" or any(k in t for k in ("基本定理", "公理", "完备性", "存在性", "谱定理", "唯一")):
            return 1
        return 2
    if tg == "引理":
        return 2
    if tg in ("命题", "推论"):
        return 3
    return 5


_CORE_LECTURE_PREFIX_RE = re.compile(
    r"^(?:核心讲义|专题定理)\s*(?:[\d.\-]+|第)\s*\((.+)\)\s*$"
)
_BOOK_DEBRAND_PAREN_RE = re.compile(
    r"[（(][^()（）]*(?:华师大|王高代|王萼芳|李扬|谢惠民|程艺|教材|主线|第\s*\d+\s*版|融合)[^()（）]*[）)]"
)
_TRAILING_COLON_PREFIX_RE = re.compile(r"^(?:附录[一二三四五六\d]+|第\s*\d+\s*章)\s*[：:]\s*")


def clean_framework_title(entry: dict[str, Any]) -> str:
    """生成模式二（知识库模式）的纯净跨书概念标题，剥离书目出处、章节编号与教材版本号。"""
    eid = entry.get("id", "")
    if eid in MA_BARE_TITLE_MAP:
        return MA_BARE_TITLE_MAP[eid]

    raw = (entry.get("title") or "").strip()
    if not raw:
        return eid

    # 1. 问题类一般不在模式二中直接列出，但若用于“按专题刷题”保留清晰的“书目节号 · 真实题号”
    if entry.get("typeGroup") in PROBLEM_TYPE_GROUPS:
        if " · " in raw:
            parts = [p.strip() for p in raw.split(" · ") if p.strip()]
            if len(parts) >= 2 and re.match(
                r"^(?:题|练习题|思考题|参考题|综合题|补充题|第一组|第二组|二组|其余练习|习题|一-|二-|三-|\d+\.\d+)",
                parts[-1],
            ):
                return raw
            return parts[-1]
        return raw

    # 2. “核心讲义 X.Y (具体主题)” -> 提取括号内主题
    m = _CORE_LECTURE_PREFIX_RE.match(raw)
    if m:
        inner = m.group(1).strip()
        # 清理内部 "$—$" 为 "—"
        inner = inner.replace("$—$", "—").replace("第 ", "")
        return inner

    # 3. 含 “前缀 · 真实数学概念标题” 的，提取最后一个非空语义段
    if " · " in raw:
        parts = [p.strip() for p in raw.split(" · ") if p.strip()]
        candidate = parts[-1]
    else:
        candidate = raw

    # 4. 清理括号内教材/作者归属字样，以及开头的 "附录四：" / "第 18 章："
    candidate = _BOOK_DEBRAND_PAREN_RE.sub("", candidate).strip()
    candidate = _TRAILING_COLON_PREFIX_RE.sub("", candidate).strip()
    candidate = re.sub(r"^(?:定理|命题|推论|引理|定义|例/反例)\s*[A\d.\-]+\s*", "", candidate).strip()
    candidate = candidate.replace("$—$", "—")

    # 清理末尾残留分隔符
    candidate = candidate.strip(" ·：:-—")
    # 若整个标题被一对匹配的圆括号包裹（如 "(泰勒定理)" / "(向量组的秩)"），安全剥离最外层括号
    for lbr, rbr in (("(", ")"), ("（", "）")):
        if len(candidate) >= 3 and candidate.startswith(lbr) and candidate.endswith(rbr):
            depth = 0
            wraps_whole = True
            for idx, ch in enumerate(candidate):
                if ch == lbr:
                    depth += 1
                elif ch == rbr:
                    depth -= 1
                if depth == 0 and idx < len(candidate) - 1:
                    wraps_whole = False
                    break
            if wraps_whole and depth == 0:
                candidate = candidate[1:-1].strip()
    return candidate or raw


def _resolve_skeleton_anchors(
    nodes: list[dict[str, Any]],
    knowledge_entries: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """为骨架图每个概念节点绑定一条最匹配的知识条目 id（点击即精确跳转）。"""
    resolved = []
    used_ids: set[str] = set()
    for node in nodes:
        kws = node.get("keywords", [])
        best_id = None
        best_score = -1
        for e in knowledge_entries:
            eid = e["id"]
            ft = e.get("frameworkTitle", "")
            prim = (e.get("primary") or "")[:200]
            score = 0
            for kw in kws:
                if kw.lower() in ft.lower():
                    score += 4
                elif kw.lower() in prim.lower():
                    score += 1
            if eid not in used_ids and score > 0:
                score += 2
            if score > best_score and score > 0:
                best_score = score
                best_id = eid
        if not best_id and knowledge_entries:
            best_id = knowledge_entries[0]["id"]
        if best_id:
            used_ids.add(best_id)
        resolved.append({
            "key": node["key"],
            "label": node["label"],
            "tier": node["tier"],
            "entryId": best_id or "",
        })
    return resolved


def enrich_entries_with_framework(subject: str, entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    给规范化后的 entries 注入跨书框架字段：
      - topicId, topicTitle, topicOrder, topicStage, frameworkTitle
      - 若条目带有 v3 `primary_kp`，按细粒度考点树精确覆写 topicId / topicStageIdx 并注入 kpCode / kpTitle
    并返回供前端目录、三级考点树与骨架图使用的 topics 元数据列表。
    """
    topic_defs = MA_TOPICS if subject == "math_analysis" else AA_TOPICS
    topic_by_id = {t["id"]: t for t in topic_defs}
    kp_map, _ = get_subject_kp_index(subject)

    grouped_k: dict[str, list[dict[str, Any]]] = {t["id"]: [] for t in topic_defs}
    grouped_p: dict[str, list[dict[str, Any]]] = {t["id"]: [] for t in topic_defs}
    kp_k_ids: dict[str, list[str]] = {kid: [] for kid in kp_map}
    kp_prob_stats: dict[str, dict[str, Any]] = {
        kid: {
            "problemCount": 0,
            "motherCount": 0,
            "secondaryCount": 0,
            "levelCounts": {"L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0},
        }
        for kid in kp_map
    }

    for e in entries:
        pkp = e.get("primary_kp")
        kp_info = kp_map.get(pkp) if isinstance(pkp, str) else None
        if kp_info and kp_info["topic_id"] in topic_by_id:
            tid = kp_info["topic_id"]
            stage_idx = int(kp_info["stage_idx"])
            e["kpCode"] = kp_info["code"]
            e["kpTitle"] = kp_info["title"]
        else:
            tid = resolve_topic_id(subject, e)
            stage_idx = _substage_index(subject, tid, e)

        tmeta = topic_by_id[tid]
        subchains = tmeta.get("subchains", [])
        stage_label = subchains[stage_idx] if 0 <= stage_idx < len(subchains) else tmeta["title"]

        e["topicId"] = tid
        e["topicTitle"] = tmeta["title"]
        e["topicStageIdx"] = stage_idx
        e["topicStage"] = stage_label
        e["frameworkTitle"] = clean_framework_title(e)

        if e.get("typeGroup") in PROBLEM_TYPE_GROUPS:
            grouped_p[tid].append(e)
            if kp_info:
                st_rec = kp_prob_stats[pkp]
                st_rec["problemCount"] += 1
                if e.get("role") != "variant":
                    st_rec["motherCount"] += 1
                lv = e.get("difficulty_level")
                if lv in st_rec["levelCounts"]:
                    st_rec["levelCounts"][lv] += 1
            for skp in (e.get("secondary_kps") or []):
                if skp in kp_prob_stats:
                    kp_prob_stats[skp]["secondaryCount"] += 1
        else:
            grouped_k[tid].append(e)
            if kp_info:
                kp_k_ids[pkp].append(e["id"])

    # 在每个统一专题内，为知识条目计算逻辑因果顺序 topicOrder，题目优先按三级考点 kp_order 阶梯混排
    for tid, k_list in grouped_k.items():
        k_list.sort(key=lambda x: (x["topicStageIdx"], _causal_role_tier(x), x.get("order", 0), x["id"]))
        for idx, e in enumerate(k_list, start=1):
            e["topicOrder"] = idx

    for tid, p_list in grouped_p.items():
        p_list.sort(
            key=lambda x: (
                x["topicStageIdx"],
                x.get("kpCode", "ZZZ"),
                x.get("kp_order", 99999),
                x.get("order", 0),
                x["id"],
            )
        )
        for idx, e in enumerate(p_list, start=1):
            e["topicOrder"] = 10000 + idx

    topics_meta: list[dict[str, Any]] = []
    for order_idx, t in enumerate(topic_defs, start=1):
        tid = t["id"]
        k_list = grouped_k[tid]
        p_list = grouped_p[tid]
        resolved_nodes = _resolve_skeleton_anchors(t["skeletonNodes"], k_list)
        bridges = []
        for b in t.get("bridges", []):
            target = topic_by_id.get(b["targetTopicId"])
            if target:
                bridges.append({
                    "targetTopicId": b["targetTopicId"],
                    "targetTitle": target["title"],
                    "label": b["label"],
                    "direction": b["direction"],
                })
        # 挂载三级考点树结构（按 stage_idx 分组）
        stage_kps: list[list[dict[str, Any]]] = [[] for _ in t.get("subchains", [])]
        for kid, kinfo in kp_map.items():
            if kinfo["topic_id"] == tid and 0 <= kinfo["stage_idx"] < len(stage_kps):
                srec = kp_prob_stats[kid]
                stage_kps[kinfo["stage_idx"]].append({
                    "kp_id": kid,
                    "code": kinfo["code"],
                    "title": kinfo["title"],
                    "scope": kinfo["scope"],
                    "problemCount": srec["problemCount"],
                    "motherCount": srec["motherCount"],
                    "secondaryCount": srec["secondaryCount"],
                    "levelCounts": srec["levelCounts"],
                    "knowledgeIds": kp_k_ids.get(kid, []),
                })
        for arr in stage_kps:
            arr.sort(key=lambda x: x["code"])

        v3_prob_count = sum(1 for p in p_list if p.get("difficulty_level") in ("L1", "L2", "L3", "L4", "L5"))
        topics_meta.append({
            "id": tid,
            "order": order_idx,
            "title": t["title"],
            "subtitle": t["subtitle"],
            "subchains": t["subchains"],
            "stageKps": stage_kps,
            "v3ProblemCount": v3_prob_count,
            "knowledgeCount": len(k_list),
            "problemCount": len(p_list),
            "totalCount": len(k_list) + len(p_list),
            "skeletonNodes": resolved_nodes,
            "bridges": bridges,
        })

    return topics_meta
