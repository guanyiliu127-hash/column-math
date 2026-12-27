# -*- coding: utf-8 -*-
"""
build_derivatives.py — 基于 fused_knowledge_base (v1.2.0) 一键生成三大考研知识衍生资产：
  1. 定理证明依赖图谱（Markdown + Mermaid 图 + 工作台交互数据 fused_math_app/data_graph.js）
  2. 高频反例与易错陷阱速查手册（精编 42 大双科经典反例总表 + 全库反例条目索引）
  3. Anki 速记卡包（原生 .apkg 数据库包 + 标准 Anki 2.1.54+ UTF-8 .txt，自动转换 MathJax \\(...\\) / \\[...\\]）

全部使用 Python 标准库（json, re, sqlite3, zipfile, hashlib, pathlib），零第三方依赖。
"""

import hashlib
import html
import json
import re
import sqlite3
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "fused_knowledge_base"
APP_DIR = ROOT / "fused_math_app"
OUT_DIR = Path(__file__).resolve().parent
ANKI_DIR = OUT_DIR / "anki"

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
from build_app_data import load_canonical_subject


# ============================================================================
# 1. 与 fused_math_app/build_app_data.py 共用 SSOT 规范化知识库加载器
# ============================================================================
def load_canonical_entries(json_path: Path) -> tuple[dict, list[dict]]:
    raw, _, entries, _ = load_canonical_subject(json_path)
    return raw, entries


# ============================================================================
# 2. 八大核心定理证明依赖链（覆盖数分 6 链 + 高代 2 链）
# ============================================================================
THEOREM_CHAINS = [
    {
        "id": "ma_completeness",
        "subject": "math_analysis",
        "title": "实数完备性七大等价链",
        "subtitle": "华师大 Ch.1 · Ch.2 · Ch.7 · 附录Ⅰ（含谢/程紧致性拓广）",
        "summary": "整个数学分析的逻辑地基：确界原理、单调有界、区间套、有限覆盖、聚点、致密性（Bolzano-Weierstrass）与 Cauchy 收敛准则在有序域 + Archimedes 性下构成完全等价的闭环。",
        "nodes": [
            {"id": "n_sup", "label": "确界原理", "sub": "Ch.1 §2", "col": 0, "row": 1, "chapters": [1, 7], "keywords": ["确界", "上确界", "下确界", "sup"]},
            {"id": "n_monotone", "label": "单调有界定理", "sub": "Ch.2 §3", "col": 1, "row": 0, "chapters": [2, 7], "keywords": ["单调有界", "单调递增", "单调递减"]},
            {"id": "n_nested", "label": "闭区间套定理", "sub": "Ch.7 §1", "col": 1, "row": 2, "chapters": [7], "keywords": ["区间套", "闭区间套"]},
            {"id": "n_heine_borel", "label": "有限覆盖定理", "sub": "Heine-Borel · Ch.7", "col": 2, "row": 0, "chapters": [7, 0], "keywords": ["有限覆盖", "Heine-Borel", "开覆盖", "紧致"]},
            {"id": "n_acc", "label": "聚点定理", "sub": "Weierstrass · Ch.7", "col": 2, "row": 1, "chapters": [7], "keywords": ["聚点", "极限点"]},
            {"id": "n_bw", "label": "致密性定理", "sub": "Bolzano-Weierstrass", "col": 2, "row": 2, "chapters": [2, 7], "keywords": ["致密性", "Bolzano", "有界数列", "收敛子列"]},
            {"id": "n_cauchy", "label": "Cauchy 收敛准则", "sub": "Ch.2 §3 · Ch.7", "col": 3, "row": 1, "chapters": [2, 3, 7], "keywords": ["Cauchy", "柯西", "基本列", "上下极限"]},
        ],
        "edges": [
            {"from": "n_sup", "to": "n_monotone", "type": "equiv", "label": "⇔"},
            {"from": "n_monotone", "to": "n_nested", "type": "dep", "label": "端点单调"},
            {"from": "n_nested", "to": "n_heine_borel", "type": "dep", "label": "二分反证"},
            {"from": "n_nested", "to": "n_bw", "type": "dep", "label": "二分构造子列"},
            {"from": "n_heine_borel", "to": "n_acc", "type": "dep", "label": "开邻域覆盖"},
            {"from": "n_acc", "to": "n_bw", "type": "equiv", "label": "⇔"},
            {"from": "n_bw", "to": "n_cauchy", "type": "dep", "label": "子列收敛+基本列"},
            {"from": "n_cauchy", "to": "n_sup", "type": "dep", "label": "+Archimedes性"},
        ],
    },
    {
        "id": "ma_limit_continuity",
        "subject": "math_analysis",
        "title": "极限归结与闭区间连续性四定理链",
        "subtitle": "华师大 Ch.2 · Ch.3 · Ch.4（由点态性质跃迁至整体紧性性质）",
        "summary": "Heine 归结原理打通数列极限与函数极限；在实数完备性支撑下，闭区间上连续函数获得有界性、最值性、介值性与 Cantor 一致连续性四大整体支柱。",
        "nodes": [
            {"id": "n_heine", "label": "Heine 归结原理", "sub": "Ch.3 §3", "col": 0, "row": 0, "chapters": [3], "keywords": ["归结原理", "Heine"]},
            {"id": "n_stolz", "label": "Stolz / Toeplitz 定理", "sub": "Ch.2 拓展", "col": 0, "row": 2, "chapters": [2], "keywords": ["Stolz", "Toeplitz", "Cesàro", "迫敛"]},
            {"id": "n_local", "label": "局部保号与迫敛性", "sub": "Ch.3 §2 · Ch.4 §2", "col": 1, "row": 1, "chapters": [3, 4], "keywords": ["局部保号", "局部有界", "迫敛", "连续性"]},
            {"id": "n_bounded", "label": "有界与最值定理", "sub": "Weierstrass · Ch.4 §2", "col": 2, "row": 0, "chapters": [4, 7], "keywords": ["最值", "最大", "有界性", "闭区间"]},
            {"id": "n_ivt", "label": "零点与介值定理", "sub": "Bolzano · Ch.4 §2", "col": 2, "row": 1, "chapters": [4, 7], "keywords": ["介值", "零点", "根的存在", "Darboux"]},
            {"id": "n_cantor", "label": "Cantor 一致连续定理", "sub": "Ch.4 §2 · Ch.7", "col": 2, "row": 2, "chapters": [4, 7], "keywords": ["一致连续", "Cantor", "振幅"]},
            {"id": "n_inv_cont", "label": "单调连续与反函数定理", "sub": "Ch.4 §2-3", "col": 3, "row": 1, "chapters": [4], "keywords": ["反函数", "初等函数", "单调", "间断点"]},
        ],
        "edges": [
            {"from": "n_heine", "to": "n_local", "type": "dep", "label": "数列化"},
            {"from": "n_stolz", "to": "n_heine", "type": "dep", "label": "离散桥梁"},
            {"from": "n_local", "to": "n_bounded", "type": "dep", "label": "+有限覆盖/致密性"},
            {"from": "n_local", "to": "n_ivt", "type": "dep", "label": "+确界/区间套"},
            {"from": "n_local", "to": "n_cantor", "type": "dep", "label": "+有限覆盖/致密性"},
            {"from": "n_ivt", "to": "n_inv_cont", "type": "dep", "label": "满射+单调"},
            {"from": "n_bounded", "to": "n_inv_cont", "type": "dep", "label": "值域闭区间"},
        ],
    },
    {
        "id": "ma_diff_mvt",
        "subject": "math_analysis",
        "title": "一元微分学中值定理与 Taylor / 凹凸链",
        "subtitle": "华师大 Ch.5 · Ch.6（从局部线性逼近到高阶展开与不等式）",
        "summary": "以 Fermat 引理为起点，沿 Rolle → Lagrange → Cauchy 中值阶梯逐级递进，向下派生 Darboux 介值性与 L'Hôpital 法则，向上升华出带 Peano/Lagrange/积分余项的 Taylor 公式与凸函数 Jensen 体系。",
        "nodes": [
            {"id": "n_fermat", "label": "Fermat 引理", "sub": "Ch.6 §1", "col": 0, "row": 1, "chapters": [5, 6], "keywords": ["Fermat", "费马", "极值", "导数定义"]},
            {"id": "n_rolle", "label": "Rolle 中值定理", "sub": "Ch.6 §1", "col": 1, "row": 1, "chapters": [6], "keywords": ["Rolle", "罗尔"]},
            {"id": "n_darboux", "label": "Darboux 导数介值定理", "sub": "Ch.6 §1", "col": 1, "row": 2, "chapters": [6], "keywords": ["Darboux", "达布", "导函数介值"]},
            {"id": "n_lagrange", "label": "Lagrange 中值定理", "sub": "Ch.6 §1", "col": 2, "row": 0, "chapters": [6], "keywords": ["Lagrange", "拉格朗日", "单调性"]},
            {"id": "n_cauchy_mvt", "label": "Cauchy 中值定理", "sub": "Ch.6 §2", "col": 2, "row": 2, "chapters": [6], "keywords": ["Cauchy中值", "柯西中值"]},
            {"id": "n_lhopital", "label": "L'Hôpital 法则", "sub": "Ch.6 §2", "col": 3, "row": 2, "chapters": [6], "keywords": ["洛必达", "L'Hôpital", "不定式"]},
            {"id": "n_taylor", "label": "Taylor 公式（三余项）", "sub": "Ch.6 §3", "col": 3, "row": 0, "chapters": [6], "keywords": ["Taylor", "泰勒", "Peano", "Maclaurin"]},
            {"id": "n_convex", "label": "凸函数与 Jensen 不等式", "sub": "Ch.6 §4-5", "col": 3, "row": 1, "chapters": [6], "keywords": ["凸函数", "凹凸", "Jensen", "Young", "Hölder"]},
        ],
        "edges": [
            {"from": "n_fermat", "to": "n_rolle", "type": "dep", "label": "+闭区间最值"},
            {"from": "n_fermat", "to": "n_darboux", "type": "dep", "label": "辅助函数最值"},
            {"from": "n_rolle", "to": "n_lagrange", "type": "dep", "label": "作割线辅助函数"},
            {"from": "n_rolle", "to": "n_cauchy_mvt", "type": "dep", "label": "行列式辅助函数"},
            {"from": "n_cauchy_mvt", "to": "n_lhopital", "type": "dep", "label": "0/0 与 ∞/∞"},
            {"from": "n_cauchy_mvt", "to": "n_taylor", "type": "dep", "label": "反复应用"},
            {"from": "n_lagrange", "to": "n_convex", "type": "dep", "label": "一/二阶导数判别"},
            {"from": "n_taylor", "to": "n_convex", "type": "dep", "label": "二阶余项判极值"},
        ],
    },
    {
        "id": "ma_riemann_int",
        "subject": "math_analysis",
        "title": "Riemann 可积性与微积分基本定理链",
        "subtitle": "华师大 Ch.8 · Ch.9 · Ch.10 · Ch.11（从 Darboux 和到反常积分）",
        "summary": "Darboux 上下和刻画 Riemann 可积的三组充要条件（振幅和 → 零测不连续点 Lebesgue 判别法）；变上限积分将微分与积分熔铸为 Newton-Leibniz 公式，并延伸至积分中值定理与反常积分收敛理论。",
        "nodes": [
            {"id": "n_darboux_sum", "label": "Darboux 和与可积准则", "sub": "Ch.9 §2-3", "col": 0, "row": 1, "chapters": [9], "keywords": ["Darboux", "可积", "振幅", "上下和"]},
            {"id": "n_lebesgue", "label": "可积函数类与 Lebesgue 刻画", "sub": "Ch.9 §3 深化", "col": 1, "row": 0, "chapters": [9], "keywords": ["连续可积", "单调可积", "零测", "Lebesgue", "复合可积"]},
            {"id": "n_var_upper", "label": "变上限积分与原函数", "sub": "Ch.8 · Ch.9 §4", "col": 1, "row": 2, "chapters": [8, 9], "keywords": ["变上限", "原函数", "不定积分"]},
            {"id": "n_nl", "label": "Newton-Leibniz 公式", "sub": "Ch.9 §4", "col": 2, "row": 1, "chapters": [9], "keywords": ["Newton-Leibniz", "牛顿-莱布尼茨", "微积分基本定理"]},
            {"id": "n_int_mvt", "label": "第一/第二积分中值定理", "sub": "Ch.9 §5", "col": 3, "row": 0, "chapters": [9], "keywords": ["积分中值", "第二中值", "Bonnet", "Weierstrass"]},
            {"id": "n_int_tech", "label": "换元、分部与积分不等式", "sub": "Ch.9 §5 · Ch.10", "col": 3, "row": 1, "chapters": [9, 10], "keywords": ["分部积分", "换元", "Cauchy-Schwarz", "Minkowski", "面积", "弧长"]},
            {"id": "n_improper", "label": "反常积分收敛与 Dirichlet/Abel", "sub": "Ch.11", "col": 3, "row": 2, "chapters": [11], "keywords": ["反常积分", "无穷限", "瑕积分", "Dirichlet", "Abel"]},
        ],
        "edges": [
            {"from": "n_darboux_sum", "to": "n_lebesgue", "type": "dep", "label": "振幅测度化"},
            {"from": "n_darboux_sum", "to": "n_var_upper", "type": "dep", "label": "区间可加性"},
            {"from": "n_var_upper", "to": "n_nl", "type": "dep", "label": "导数=f(x)"},
            {"from": "n_lebesgue", "to": "n_nl", "type": "dep", "label": "确保可积"},
            {"from": "n_nl", "to": "n_int_tech", "type": "dep", "label": "链式/乘积求导逆用"},
            {"from": "n_lebesgue", "to": "n_int_mvt", "type": "dep", "label": "+介值/Abel分部"},
            {"from": "n_int_mvt", "to": "n_improper", "type": "dep", "label": "第二中值导出Dirichlet"},
        ],
    },
    {
        "id": "ma_uniform_conv",
        "subject": "math_analysis",
        "title": "一致收敛与极限交换四大同构链",
        "subtitle": "华师大 Ch.12 · Ch.13 · Ch.14 · Ch.15 · Ch.19（分析学核心中枢）",
        "summary": "数项级数、函数项级数、幂级数/Fourier 级数与含参变量积分共享完全同构的收敛判别体系（Cauchy、Weierstrass M、Dirichlet、Abel），共同服务于「极限与连续、积分、微分、次序的交换」。",
        "nodes": [
            {"id": "n_num_series", "label": "数项级数审敛与重排", "sub": "Ch.12", "col": 0, "row": 1, "chapters": [12], "keywords": ["数项级数", "正项级数", "Riemann重排", "绝对收敛", "条件收敛", "Raabe"]},
            {"id": "n_unif_crit", "label": "一致收敛判别体系", "sub": "Cauchy / M / Dini / D-A", "col": 1, "row": 1, "chapters": [13, 19], "keywords": ["一致收敛", "Weierstrass", "优级数", "Dini", "Dirichlet", "Abel"]},
            {"id": "n_swap", "label": "分析性质与极限交换", "sub": "连续 · 逐项积分 · 逐项求导", "col": 2, "row": 0, "chapters": [13, 19], "keywords": ["逐项积分", "逐项求导", "极限交换", "Arzelà", "内闭一致"]},
            {"id": "n_power", "label": "幂级数与 Abel 第二定理", "sub": "Ch.14", "col": 2, "row": 1, "chapters": [14], "keywords": ["幂级数", "收敛半径", "Taylor级数", "Abel第二", "Weierstrass逼近"]},
            {"id": "n_fourier", "label": "Fourier 级数与 Parseval", "sub": "Ch.15", "col": 2, "row": 2, "chapters": [15], "keywords": ["Fourier", "傅里叶", "Riemann-Lebesgue", "Parseval", "Bessel", "Fejér"]},
            {"id": "n_param_int", "label": "含参变量积分与 Euler 积分", "sub": "Ch.19 (B/Γ函数)", "col": 3, "row": 1, "chapters": [19], "keywords": ["含参", "Euler", "Gamma", "Beta", "余元公式", "Stirling", "积分号下"]},
        ],
        "edges": [
            {"from": "n_num_series", "to": "n_unif_crit", "type": "dep", "label": "一致化推广"},
            {"from": "n_unif_crit", "to": "n_swap", "type": "dep", "label": "ε/3 法则"},
            {"from": "n_swap", "to": "n_power", "type": "dep", "label": "内闭一致收敛"},
            {"from": "n_unif_crit", "to": "n_power", "type": "dep", "label": "Abel判别→端点"},
            {"from": "n_swap", "to": "n_fourier", "type": "dep", "label": "三角多项式逼近"},
            {"from": "n_unif_crit", "to": "n_param_int", "type": "dep", "label": "离散→连续同构"},
            {"from": "n_swap", "to": "n_param_int", "type": "dep", "label": "积分号下求导/换序"},
        ],
    },
    {
        "id": "ma_multivar_stokes",
        "subject": "math_analysis",
        "title": "多元微分、隐函数与 Stokes 大一统链",
        "subtitle": "华师大 Ch.16–Ch.23（从欧氏空间拓扑到流形上的外微分统一）",
        "summary": "从 R^n 紧致性与可微性出发，借压缩映像/Banach 不动点建立隐函数与反函数定理；经 Fubini 累次积分与 Jacobi 变量替换，最终汇入 Green → Gauss → Stokes 广义微积分基本定理大一统。",
        "nodes": [
            {"id": "n_rn_diff", "label": "全微分与 Schwarz 混合偏导", "sub": "Ch.16–17", "col": 0, "row": 1, "chapters": [16, 17], "keywords": ["全微分", "可微", "偏导", "混合偏导", "Schwarz", "方向导数", "多元Taylor", "极值"]},
            {"id": "n_implicit", "label": "隐函数与反函数定理", "sub": "Ch.18", "col": 1, "row": 0, "chapters": [18], "keywords": ["隐函数", "反函数", "Jacobi", "雅可比", "条件极值", "Lagrange乘数"]},
            {"id": "n_fubini", "label": "重积分 Fubini 与变量替换", "sub": "Ch.21", "col": 1, "row": 2, "chapters": [21], "keywords": ["重积分", "Fubini", "累次积分", "变量替换", "极坐标", "球坐标", "反常重积分"]},
            {"id": "n_line_surf", "label": "第一/二型曲线与曲面积分", "sub": "Ch.20 · Ch.22", "col": 2, "row": 1, "chapters": [20, 22], "keywords": ["曲线积分", "曲面积分", "路径无关", "有向曲面"]},
            {"id": "n_green", "label": "Green 公式", "sub": "Ch.21 §3", "col": 3, "row": 0, "chapters": [21], "keywords": ["Green", "格林"]},
            {"id": "n_gauss", "label": "Gauss 散度定理", "sub": "Ch.22 §3", "col": 3, "row": 1, "chapters": [22], "keywords": ["Gauss", "高斯", "散度", "Ostrogradsky"]},
            {"id": "n_stokes", "label": "Stokes 旋度与外微分统一", "sub": "Ch.22 §3 · Ch.23", "col": 3, "row": 2, "chapters": [22, 23], "keywords": ["Stokes", "斯托克斯", "旋度", "向量函数", "外微分"]},
        ],
        "edges": [
            {"from": "n_rn_diff", "to": "n_implicit", "type": "dep", "label": "Jacobi 非退化"},
            {"from": "n_implicit", "to": "n_fubini", "type": "dep", "label": "微分同胚换元"},
            {"from": "n_rn_diff", "to": "n_line_surf", "type": "dep", "label": "切向量与法向量"},
            {"from": "n_fubini", "to": "n_green", "type": "dep", "label": "2D 边界降维"},
            {"from": "n_line_surf", "to": "n_green", "type": "dep", "label": "闭合曲线"},
            {"from": "n_fubini", "to": "n_gauss", "type": "dep", "label": "3D 散度降维"},
            {"from": "n_line_surf", "to": "n_gauss", "type": "dep", "label": "闭合曲面"},
            {"from": "n_green", "to": "n_stokes", "type": "dep", "label": "曲面参数化提升"},
            {"from": "n_line_surf", "to": "n_stokes", "type": "dep", "label": "三维旋度环量"},
        ],
    },
    {
        "id": "aa_foundation",
        "subject": "advanced_algebra",
        "title": "高代基石链：多项式、行列式与矩阵秩",
        "subtitle": "王高代 Ch.1 · Ch.2 · Ch.3 · Ch.4（代数运算与线性方程组骨架）",
        "summary": "多项式带余除法与 Bézout 等式为后续最小多项式与不变因子埋下伏笔；行列式、初等变换与矩阵秩不等式共同刻画线性方程组解空间结构与矩阵等价标准形。",
        "nodes": [
            {"id": "a_poly_div", "label": "带余除法与 Bézout 等式", "sub": "Ch.1 §2-4", "col": 0, "row": 0, "chapters": [1], "keywords": ["带余除法", "最大公因式", "Bézout", "互素", "辗转相除"]},
            {"id": "a_poly_irr", "label": "唯一分解与 Eisenstein 不可约", "sub": "Ch.1 §5-9", "col": 1, "row": 0, "chapters": [1], "keywords": ["不可约", "唯一因式分解", "Eisenstein", "重因式", "复系数", "实系数", "有理根", "对称多项式"]},
            {"id": "a_det", "label": "行列式、Laplace 与 Binet-Cauchy", "sub": "Ch.2", "col": 0, "row": 2, "chapters": [2], "keywords": ["行列式", "Laplace", "Vandermonde", "Cramer", "Binet-Cauchy", "代数余子式"]},
            {"id": "a_rank", "label": "向量相关性与矩阵秩不等式", "sub": "Ch.3 · Ch.4 §3", "col": 1, "row": 2, "chapters": [3, 4], "keywords": ["秩", "线性相关", "Frobenius", "Sylvester", "分块矩阵", "初等变换", "逆矩阵", "伴随"]},
            {"id": "a_linsys", "label": "线性方程组解空间结构", "sub": "Ch.3 §5-6", "col": 2, "row": 1, "chapters": [3], "keywords": ["线性方程组", "基础解系", "解空间", "Rouché", "齐次"]},
            {"id": "a_equiv", "label": "矩阵等价标准形与满秩分解", "sub": "Ch.4", "col": 3, "row": 1, "chapters": [4], "keywords": ["等价标准形", "满秩分解", "相抵", "初等矩阵", "分块"]},
        ],
        "edges": [
            {"from": "a_poly_div", "to": "a_poly_irr", "type": "dep", "label": "互素引理"},
            {"from": "a_det", "to": "a_rank", "type": "dep", "label": "最高阶非零子式"},
            {"from": "a_rank", "to": "a_linsys", "type": "dep", "label": "n - r(A) 维数"},
            {"from": "a_det", "to": "a_linsys", "type": "dep", "label": "Cramer 法则"},
            {"from": "a_rank", "to": "a_equiv", "type": "dep", "label": "秩为唯一不变量"},
            {"from": "a_linsys", "to": "a_equiv", "type": "dep", "label": "核与像分解"},
        ],
    },
    {
        "id": "aa_watershed",
        "subject": "advanced_algebra",
        "title": "高代进阶分水岭链：空间 → 标准形 → 欧氏/辛空间",
        "subtitle": "王高代 Ch.5 · Ch.6 · Ch.7 · Ch.8 · Ch.9 · Ch.10（考研压轴核心）",
        "summary": "线性空间维数公式与直和分解开启抽象代数视域；经特征多项式、Cayley-Hamilton 与最小多项式跃迁至 λ-矩阵与 Jordan 标准形；引入内积与双线性度量后，衍生出正交对角化、正规矩阵/SVD、正定惯性定理与辛空间结构。",
        "nodes": [
            {"id": "a_space", "label": "线性空间、直和与同构", "sub": "Ch.6", "col": 0, "row": 1, "chapters": [6], "keywords": ["线性空间", "维数公式", "直和", "基变换", "子空间", "同构", "商空间"]},
            {"id": "a_eigen", "label": "特征值、Cayley-Hamilton 与最小多项式", "sub": "Ch.7 §5-8", "col": 1, "row": 0, "chapters": [7], "keywords": ["特征值", "特征多项式", "Cayley-Hamilton", "最小多项式", "可对角化", "不变子空间", "根子空间", "核分解"]},
            {"id": "a_lambda", "label": "λ-矩阵、不变因子与初等因子", "sub": "Ch.8 §1-5", "col": 2, "row": 0, "chapters": [8], "keywords": ["λ-矩阵", "不变因子", "初等因子", "行列式因子", "Smith"]},
            {"id": "a_jordan", "label": "Jordan 标准形与有理标准形", "sub": "Ch.8 §6-8", "col": 3, "row": 0, "chapters": [8, 7], "keywords": ["Jordan", "若尔当", "有理标准形", "相似不变量", "幂零"]},
            {"id": "a_quad", "label": "二次型合同、惯性定理与正定性", "sub": "Ch.5", "col": 1, "row": 2, "chapters": [5], "keywords": ["二次型", "合同", "惯性定理", "正定", "半正定", "Sylvester", "规范形"]},
            {"id": "a_euclid", "label": "欧氏空间、实对称正交对角化与 SVD", "sub": "Ch.9", "col": 2, "row": 2, "chapters": [9], "keywords": ["欧氏空间", "正交", "实对称", "Gram", "施密特", "正规矩阵", "酉", "奇异值", "极分解", "最小二乘"]},
            {"id": "a_symplectic", "label": "双线性函数、对偶空间与辛空间", "sub": "Ch.10 · 附录", "col": 3, "row": 2, "chapters": [10, 0], "keywords": ["双线性", "对偶空间", "辛空间", "反对称", "度量矩阵", "连加号"]},
        ],
        "edges": [
            {"from": "a_space", "to": "a_eigen", "type": "dep", "label": "核与不变子空间直和"},
            {"from": "a_eigen", "to": "a_lambda", "type": "dep", "label": "λI - A 等价"},
            {"from": "a_lambda", "to": "a_jordan", "type": "equiv", "label": "初等因子唯一决定"},
            {"from": "a_eigen", "to": "a_jordan", "type": "dep", "label": "广义特征子空间"},
            {"from": "a_space", "to": "a_quad", "type": "dep", "label": "对称双线性度量"},
            {"from": "a_quad", "to": "a_euclid", "type": "dep", "label": "正定内积引入"},
            {"from": "a_eigen", "to": "a_euclid", "type": "dep", "label": "实对称特征值全实"},
            {"from": "a_euclid", "to": "a_symplectic", "type": "dep", "label": "对称→一般/反对称双线性"},
            {"from": "a_quad", "to": "a_symplectic", "type": "dep", "label": "合同分类推广"},
        ],
    },
]


# ============================================================================
# 3. 精编 42 大高频反例与易错陷阱速查表（数分 24 + 高代 18）
# ============================================================================
CURATED_COUNTEREXAMPLES = [
    # --- 数学分析 24 条 ---
    {
        "subject": "数学分析", "topic": "实数与数列极限",
        "claim": "若 $\\lim_{n\\to\\infty}(a_{n+1}-a_n)=0$，则数列 $\\{a_n\\}$ 收敛",
        "counterexample": "$a_n = \\sum_{k=1}^n \\frac{1}{k}$（调和级数部分和）或 $a_n = \\ln n$、$a_n = \\sin\\sqrt{n}$",
        "reason": "仅控制相邻项差不能控制任意 $m,n$ 之间的差 $|a_m - a_n|$（违反 Cauchy 准则中 $p$ 必须任意大）。",
    },
    {
        "subject": "数学分析", "topic": "实数与数列极限",
        "claim": "Stolz 定理的逆命题成立：若 $\\lim \\frac{a_n}{b_n} = L$（$b_n \\uparrow +\\infty$），则 $\\lim \\frac{a_n - a_{n-1}}{b_n - b_{n-1}} = L$",
        "counterexample": "$a_n = n + (-1)^n$，$b_n = n$：$\\frac{a_n}{b_n} \\to 1$，但差分比 $1 + 2(-1)^n$ 在 $-1, 3$ 间震荡不收敛",
        "reason": "平均（求和）具有平滑滤波效应，差分则放大高频振荡；由整体均值收敛不能反推局部增量收敛。",
    },
    {
        "subject": "数学分析", "topic": "函数极限与连续",
        "claim": "若对任意严格单调趋于 $x_0$ 的数列 $x_n$ 均有 $f(x_n) \\to A$，则 $\\lim_{x\\to x_0} f(x) = A$；若仅对形如 $x_n = x_0 + \\frac{1}{n}$ 成立呢？",
        "counterexample": "$f(x) = \\sin\\left(\\frac{\\pi}{x}\\right)$ 在 $x_0=0$ 处对 $x_n = 1/n$ 恒为 $0$，但 $\\lim_{x\\to 0} f(x)$ 不存在",
        "reason": "Heine 归结原理要求对**所有**趋于 $x_0$ 的去心数列成立；仅验证特殊子列（哪怕无穷多条等差网格）均不充分。",
    },
    {
        "subject": "数学分析", "topic": "函数极限与连续",
        "claim": "$|f(x)|$ 处处连续 $\\implies f(x)$ 至少在某点连续",
        "counterexample": "$f(x) = \\begin{cases} 1, & x \\in \\mathbb{Q} \\\\ -1, & x \\notin \\mathbb{Q} \\end{cases}$（变号 Dirichlet 函数）",
        "reason": "$|f(x)| \\equiv 1$ 处处连续，但 $f$ 在任何点均不连续（局部保号性只在 $f$ 连续时成立）。",
    },
    {
        "subject": "数学分析", "topic": "函数极限与连续",
        "claim": "连续函数将开区间映为开区间、闭区间映为闭区间，或有界连续函数必一致连续",
        "counterexample": "$f(x)=\\sin(1/x)$ 在 $(0,1)$ 上有界连续但非一致连续；$g(x)=\\arctan x$ 把闭集 $\\mathbb{R}$ 映为开区间 $(-\\frac{\\pi}{2},\\frac{\\pi}{2})$；$h(x)=x^2$ 把 $(-1,1)$ 映为 $[0,1)$",
        "reason": "Cantor 一致连续定理与闭集保闭性依赖**紧致性**（有界闭区间）；仅在开区间有界或无界闭区间上不成立。",
    },
    {
        "subject": "数学分析", "topic": "函数极限与连续",
        "claim": "两个一致连续函数的乘积仍一致连续；或在 $[0,+\\infty)$ 上一致连续必满足 $f(x)/x$ 有界吗？",
        "counterexample": "$f(x)=x$ 与 $g(x)=\\sin x$ 在 $\\mathbb{R}$ 上均一致连续，但 $x\\sin x$ 在 $\\mathbb{R}$ 上非一致连续（注：在 $[0,+\\infty)$ 上一致连续确实有 $|f(x)| \\le A x + B$）",
        "reason": "乘积的增量 $|f(x)g(x)-f(y)g(y)|$ 中会出现无界因子 $|f(x)|$ 放大微小扰动 $|g(x)-g(y)|$。",
    },
    {
        "subject": "数学分析", "topic": "函数极限与连续",
        "claim": "在 $[0,+\\infty)$ 上连续且 $\\lim_{x\\to+\\infty} f(x)$ 不存在，则 $f$ 必非一致连续",
        "counterexample": "$f(x) = \\sin x$ 在 $[0,+\\infty)$ 上无极限，但 $|\\sin x - \\sin y| \\le |x-y|$ 处处一致连续",
        "reason": "一致连续只限制振荡频率/斜率不会无限变陡，并不要求函数在无穷远处趋于定值。",
    },
    {
        "subject": "数学分析", "topic": "导数与微分学",
        "claim": "在 $x_0$ 处 $f'(x_0) > 0 \\implies f$ 在 $x_0$ 的某个邻域内严格单调递增",
        "counterexample": "$f(x) = \\begin{cases} \\frac{x}{2} + x^2 \\sin\\frac{1}{x}, & x\\neq 0 \\\\ 0, & x=0 \\end{cases}$",
        "reason": "$f'(0) = 1/2 > 0$，但 $f'(x) = \\frac{1}{2} + 2x\\sin\\frac{1}{x} - \\cos\\frac{1}{x}$ 在 $0$ 的任意邻域内变号；只有**一点导数正**不能保证邻域内导数保持为正（缺 $f'$ 连续）。",
    },
    {
        "subject": "数学分析", "topic": "导数与微分学",
        "claim": "导函数 $f'(x)$ 只能连续，或者至少只有第一类间断点",
        "counterexample": "$f(x) = x^2 \\sin(1/x)$（$x\\neq 0$），$f(0)=0$ 的导数 $f'(x) = 2x\\sin(1/x) - \\cos(1/x)$ 在 $0$ 处为振荡间断点；Volterra 函数甚至处处可微但 $f'$ 在正测度集上不连续",
        "reason": "由 Darboux 定理，导函数**绝无第一类间断点（跳跃/可去）**，若间断必为第二类（振荡）间断点！",
    },
    {
        "subject": "数学分析", "topic": "导数与微分学",
        "claim": "连续函数至少在某一点可微",
        "counterexample": "Weierstrass 处处连续处处不可微函数 $W(x) = \\sum_{n=0}^{\\infty} a^n \\cos(b^n \\pi x)$（$0<a<1, ab > 1 + \\frac{3\\pi}{2}$），以及 van der Waerden 折线级数",
        "reason": "连续性仅控制振幅趋零，无限叠加的高频小振幅项可使差商在每一点均发散。",
    },
    {
        "subject": "数学分析", "topic": "导数与微分学",
        "claim": "若 $\\lim_{x\\to 0} \\frac{f(x)}{g(x)}$ 存在，则 $\\lim_{x\\to 0} \\frac{f'(x)}{g'(x)}$ 也必存在（L'Hôpital 逆命题）",
        "counterexample": "$f(x) = x^2 \\sin(1/x)$，$g(x) = x$：$\\frac{f(x)}{g(x)} = x\\sin(1/x) \\to 0$，但 $\\frac{f'(x)}{g'(x)} = 2x\\sin(1/x) - \\cos(1/x)$ 极限不存在",
        "reason": "L'Hôpital 法则是充分非必要条件，且在 $\\frac{f}{g} = \\frac{x+\\sin x}{x}$ ($x\\to\\infty$) 中同样失效。",
    },
    {
        "subject": "数学分析", "topic": "导数与微分学",
        "claim": "若 $f \\in C^{\\infty}(\\mathbb{R})$ 且在 $x=0$ 处各阶导数全为 $0$，则 $f \\equiv 0$",
        "counterexample": "Cauchy 光滑非解析函数 $f(x) = e^{-1/x^2}$（$x\\neq 0$），$f(0)=0$",
        "reason": "其 Taylor 级数恒为 $0$，但仅在 $x=0$ 一点收敛于 $f(x)$；无限次可微（$C^{\\infty}$）远弱于实解析（余项 $R_n(x) \\not\\to 0$）。",
    },
    {
        "subject": "数学分析", "topic": "Riemann 积分与反常积分",
        "claim": "有界函数若有无穷多个间断点，则必不可 Riemann 积分；或 $f$ 处处有原函数 $\\implies f$ 必 Riemann 可积",
        "counterexample": "Riemann 函数 $R(x)$ 在所有有理点（稠密可数无穷个）不连续，但因不连续点集为零测集而 Riemann 可积（积分为 $0$）；反过来，Volterra 函数的导数 $V'(x)$ 处处有原函数且有界，却不可 Riemann 积分！",
        "reason": "Riemann 可积的充要条件是**有界且不连续点集 Lebesgue 测度为零**，与原函数存在性互不包含。",
    },
    {
        "subject": "数学分析", "topic": "Riemann 积分与反常积分",
        "claim": "两个 Riemann 可积函数的复合 $f(g(x))$ 仍 Riemann 可积",
        "counterexample": "外函数取 $f(y)=\\begin{cases}0,&y=0\\\\1,&y\\neq 0\\end{cases}$（仅 1 个间断点，可积），内函数取 Riemann 函数 $g(x)=R(x)$（可积），复合 $f(R(x)) = D(x)$ 为 Dirichlet 函数（处处不连续，不可积！）",
        "reason": "内函数的值域可能把大量点压缩到外函数的唯一间断点上；只有外函数**连续**时才保证复合可积。",
    },
    {
        "subject": "数学分析", "topic": "Riemann 积分与反常积分",
        "claim": "若反常积分 $\\int_0^{+\\infty} f(x)\\,dx$ 收敛，则必有 $\\lim_{x\\to+\\infty} f(x) = 0$",
        "counterexample": "尖峰函数（在整数 $n$ 处高为 $1$ 或 $n$、底宽为 $1/2^n$ 或 $1/n^3$ 的三角脉冲之和），或光滑函数 $\\sin(x^2)$（$x\\sin(x^3)$ 甚至无界！）",
        "reason": "积分收敛只限制“面积总和”收敛，脉冲可以无限高只要宽度足够窄；只有附加 $f$ 一致连续或单调时才推出 $f(x)\\to 0$。",
    },
    {
        "subject": "数学分析", "topic": "数项与函数项级数",
        "claim": "正项级数 $\\sum a_n$ 收敛 $\\implies \\lim_{n\\to\\infty} n a_n = 0$",
        "counterexample": "$a_n = \\begin{cases} 1/k^2, & n = k^2 \\\\ 1/2^n, & \\text{其他} \\end{cases}$：级数收敛，但 $n a_n = 1$ 在平方数子列上不趋于 $0$",
        "reason": "Olivier 定理要求 $a_n$ **单调递减**；去掉单调性后，稀疏分布的大项不破坏总和收敛却破坏 $n a_n \\to 0$。",
    },
    {
        "subject": "数学分析", "topic": "数项与函数项级数",
        "claim": "两个收敛级数的 Cauchy 乘积必收敛；或条件收敛级数任意重排和不变",
        "counterexample": "$a_n = b_n = \\frac{(-1)^n}{\\sqrt{n+1}}$ 的 Cauchy 乘积通项不趋于 $0$ 而发散；交错调和级数 $\\sum \\frac{(-1)^{n-1}}{n}$ 按 Riemann 重排定理可重排收敛到任意实数或 $\\pm\\infty$",
        "reason": "Mertens 定理要求至少一个级数**绝对收敛**；条件收敛的正负部均发散至 $\\pm\\infty$，对加括号以外的重排极度敏感。",
    },
    {
        "subject": "数学分析", "topic": "数项与函数项级数",
        "claim": "连续函数列 $f_n \\to f$ 逐点收敛且极限函数 $f$ 也连续 $\\implies$ 必一致收敛",
        "counterexample": "移动鼓包函数 $f_n(x) = \\frac{nx}{1+n^2 x^2}$（$\\sup |f_n| = \\frac{1}{2}$）或 $f_n(x) = n x e^{-n^2 x^2}$（$\\sup |f_n| = \\frac{1}{\\sqrt{2e}}$）在 $[0,1]$ 上逐点收敛于 $0$（连续），但不一致收敛",
        "reason": "Dini 定理额外要求函数列**单调**且在**紧集**上；非单调移动鼓包可逃逸任何固定点而保持最大振幅非零。",
    },
    {
        "subject": "数学分析", "topic": "数项与函数项级数",
        "claim": "连续函数列逐点收敛于 $0$，则 $\\lim_{n\\to\\infty}\\int_0^1 f_n(x)\\,dx = 0$",
        "counterexample": "$f_n(x) = n^2 x (1-x)^n$（$\\int_0^1 f_n\\,dx = \\frac{n^2}{(n+1)(n+2)} \\to 1$）或高为 $n$、底为 $[0, 2/n]$ 的三角脉冲（积分为 $1$）：逐点趋于 $0$，但积分极限为 $1 \\neq 0$",
        "reason": "缺乏一致收敛或有界控制函数（Arzelà 有界收敛定理要求 $|f_n(x)| \\le M$ 一致有界），质量可在 $x\\to 0$ 处逃逸。",
    },
    {
        "subject": "数学分析", "topic": "数项与函数项级数",
        "claim": "$f_n \\rightrightarrows f$ 一致收敛且每项均可微 $\\implies f'_n \\to f'$",
        "counterexample": "$f_n(x) = \\frac{\\sin(nx)}{n} \\rightrightarrows 0$，但 $f'_n(x) = \\cos(nx)$ 不收敛；$g_n(x) = \\sqrt{x^2 + 1/n} \\rightrightarrows |x|$ 甚至极限不可微",
        "reason": "微分是无界算子，一致收敛只控制高度差而不控制斜率；逐项求导必须要求**导数列 $f'_n$ 一致收敛**。",
    },
    {
        "subject": "数学分析", "topic": "多元微分学",
        "claim": "二元函数在原点沿所有直线方向极限均存在且相等 $\\implies$ 重极限存在",
        "counterexample": "$f(x,y) = \\frac{x^2 y}{x^4 + y^2}$（原点为 $0$）：沿任何直线 $y=kx$ 极限为 $0$，但沿抛物线 $y=x^2$ 极限为 $1/2$",
        "reason": "重极限要求 $(x,y)$ 沿**任意曲线路径**趋于原点结果一致，直线族只覆盖了线性切向方向。",
    },
    {
        "subject": "数学分析", "topic": "多元微分学",
        "claim": "二元函数在某点各方向导数均存在 $\\implies$ 在该点连续或可微",
        "counterexample": "$f(x,y) = \\begin{cases} \\frac{x^2 y}{x^4 + y^2}, & (x,y)\\neq (0,0) \\\\ 0, & (0,0) \\end{cases}$ 沿任意单位方向 $(\\cos\\theta,\\sin\\theta)$ 的方向导数均存在（$\\sin\\theta\\neq 0$ 时为 $\\frac{\\cos^2\\theta}{\\sin\\theta}$，否则为 $0$），但原点不连续；$g(x,y) = \\sqrt[3]{x^3 + y^3}$ 连续且各方向导数存在但非线性，故不可微",
        "reason": "全微分不仅要求所有方向导数存在，还要求它们关于方向向量呈**线性组合**且余项满足统一高阶无穷小 $o(\\rho)$。",
    },
    {
        "subject": "数学分析", "topic": "多元微分学",
        "claim": "二阶混合偏导数 $f_{xy}(0,0)$ 与 $f_{yx}(0,0)$ 只要都存在就必然相等",
        "counterexample": "Peano 经典反例 $f(x,y) = xy\\frac{x^2 - y^2}{x^2 + y^2}$（原点为 $0$）：$f_{xy}(0,0) = -1 \\neq 1 = f_{yx}(0,0)$",
        "reason": "Schwarz/Young 定理要求混合偏导数在该点**连续**（或一阶偏导在原点可微），缺连续性时二次求导极限次序不可交换。",
    },
    {
        "subject": "数学分析", "topic": "多元微积分与重积分",
        "claim": "两个累次积分 $\\int_0^1 dx \\int_0^1 f\\,dy$ 与 $\\int_0^1 dy \\int_0^1 f\\,dx$ 都存在则必相等",
        "counterexample": "$f(x,y) = \\frac{x^2 - y^2}{(x^2 + y^2)^2}$ 在 $(0,1]^2$ 上：两种累次积分分别为 $\\frac{\\pi}{4}$ 与 $-\\frac{\\pi}{4}$",
        "reason": "该函数在原点附近不是绝对可积的（$\\iint |f|\\,dxdy = +\\infty$），违反 Fubini 定理的绝对可积前提。",
    },

    # --- 高等代数 18 条 ---
    {
        "subject": "高等代数", "topic": "多项式理论",
        "claim": "多项式在某数域无根 $\\implies$ 在该数域上必不可约",
        "counterexample": "$f(x) = (x^2 + 1)^2 = x^4 + 2x^2 + 1 \\in \\mathbb{R}[x]$（或 $(x^2+1)(x^2+2)$）在 $\\mathbb{R}$ 无实根，却在 $\\mathbb{R}[x]$ 上可约",
        "reason": "“无根 $\\iff$ 不可约”仅对 **2 次或 3 次多项式**成立；4 次及以上可分解为两个无根二次因式之积。",
    },
    {
        "subject": "高等代数", "topic": "多项式理论",
        "claim": "整系数多项式在 $\\mathbb{Q}[x]$ 不可约 $\\implies$ 必能通过 Eisenstein 判别法（或平移）验证",
        "counterexample": "$f(x) = x^4 + 4x^2 + 1$ 或 $x^4 + 1$ 对任何素数 $p$ 自身都不满足 Eisenstein，甚至存在在任意模 $p$ 下都可约却在 $\\mathbb{Q}[x]$ 不可约的多项式（如 $x^4 + 1$）",
        "reason": "Eisenstein 判别法只是**充分条件**而非必要条件。",
    },
    {
        "subject": "高等代数", "topic": "矩阵与行列式",
        "claim": "矩阵乘积 $AB = 0 \\implies A=0$ 或 $B=0$；或 $AB = 0 \\implies BA = 0$",
        "counterexample": "$A = \\begin{pmatrix} 1 & 0 \\\\ 0 & 0 \\end{pmatrix}, B = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}$：$BA = 0$，但 $AB = B \\neq 0$",
        "reason": "矩阵环 $M_n(P)$ 存在大量非零**零因子**且乘法非交换；$AB=0$ 仅等价于 $\\operatorname{Im}(B) \\subseteq \\ker(A)$。",
    },
    {
        "subject": "高等代数", "topic": "矩阵与行列式",
        "claim": "分块矩阵行列式满足 $\\det\\begin{pmatrix} A & B \\\\ C & D \\end{pmatrix} = \\det(AD - BC)$",
        "counterexample": "$A = \\begin{pmatrix} 1 & 0 \\\\ 0 & 0 \\end{pmatrix}, B = \\begin{pmatrix} 0 & 0 \\\\ 1 & 0 \\end{pmatrix}, C = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}, D = \\begin{pmatrix} 0 & 0 \\\\ 0 & 1 \\end{pmatrix}$：原分块矩阵行列式为 $-1$，但 $AD - BC = \\begin{pmatrix} 0 & 0 \\\\ 0 & -1 \\end{pmatrix}$ 行列式为 $0$",
        "reason": "Schur 补公式要求至少有一对子块**可交换**（如 $CD=DC$ 或 $AC=CA$ 且相应子块可逆）。",
    },
    {
        "subject": "高等代数", "topic": "矩阵秩与方程组",
        "claim": "矩阵秩满足 $r(AB) = r(BA)$，或 $r(A^2) = r(A)$",
        "counterexample": "幂零矩阵 $A = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}$ 满足 $r(A)=1$ 但 $r(A^2)=0$；取 $B = \\begin{pmatrix} 0 & 0 \\\\ 0 & 1 \\end{pmatrix}$，有 $r(AB)=1 \\neq 0 = r(BA)$",
        "reason": "$AB$ 与 $BA$ 仅保证非零特征值相同，零特征值的 Jordan 块结构可以不同；只有 $A$ 为**实对称/正规/幂等**等特殊矩阵时才有 $r(A^2)=r(A)$。",
    },
    {
        "subject": "高等代数", "topic": "矩阵秩与方程组",
        "claim": "对任意实矩阵 $A, B$，若 $r(A^T A) = r(A)$，则复矩阵也恒有 $r(A^T A) = r(A)$",
        "counterexample": "复矩阵 $A = \\begin{pmatrix} 1 & i \\end{pmatrix}$：$r(A)=1$，但 $A^T A = \\begin{pmatrix} 1 & i \\\\ i & -1 \\end{pmatrix}$ 仍有 $r=1$；改为列向量 $A = \\begin{pmatrix} 1 \\\\ i \\end{pmatrix}$，则 $r(A)=1$ 而 $A^T A = (1 + i^2) = (0)$，秩降为 $0$！",
        "reason": "实数域上 $x^T x = 0 \\implies x=0$ 依赖正定性；复数域上必须改用**共轭转置 $A^H A$** 才有 $r(A^H A)=r(A)$。",
    },
    {
        "subject": "高等代数", "topic": "线性空间与子空间",
        "claim": "三个子空间 $V_1, V_2, V_3$ 若两两交为零（$V_i \\cap V_j = \\{0\\}$），则 $V_1 + V_2 + V_3$ 必为直和",
        "counterexample": "平面 $\\mathbb{R}^2$ 中三条过原点的不同直线 $L_1, L_2, L_3$：两两交为 $\\{0\\}$，但 $\\dim(L_1+L_2+L_3) = 2 < 1+1+1 = 3$",
        "reason": "多子空间直和要求每个 $V_i$ 与**其余全部子空间之和**交为零（$V_i \\cap \\sum_{j\\neq i} V_j = \\{0\\}$），仅两两交为零远远不够。",
    },
    {
        "subject": "高等代数", "topic": "线性空间与子空间",
        "claim": "有限维空间两个子空间的并 $W_1 \\cup W_2$ 仍是子空间；或若 $U + W_1 = U + W_2$ 且 $U \\cap W_1 = U \\cap W_2$ 则 $W_1 = W_2$",
        "counterexample": "$\\mathbb{R}^2$ 中 $x$ 轴与 $y$ 轴的并集对加法不封闭；补空间不唯一（$x$ 轴的补空间可以是 $y$ 轴，也可以是直线 $y=x$）",
        "reason": "并集为子空间当且仅当 $W_1 \\subseteq W_2$ 或 $W_2 \\subseteq W_1$；子空间加与交运算不满足消去律。",
    },
    {
        "subject": "高等代数", "topic": "线性变换与特征值",
        "claim": "若矩阵 $A, B$ 有相同的特征多项式，则 $A$ 与 $B$ 相似",
        "counterexample": "$A = \\begin{pmatrix} 1 & 0 \\\\ 0 & 1 \\end{pmatrix}$ 与 $B = \\begin{pmatrix} 1 & 1 \\\\ 0 & 1 \\end{pmatrix}$ 特征多项式同为 $(\\lambda-1)^2$，但不相似",
        "reason": "特征多项式不能区分同一特征值对应的 Jordan 块划分；需借助**初等因子组**或**全部不变因子**才能完全判定相似。",
    },
    {
        "subject": "高等代数", "topic": "线性变换与特征值",
        "claim": "若 $A, B$ 同时具有相同的特征多项式与相同的最小多项式，则 $A$ 与 $B$ 必相似",
        "counterexample": "4 阶矩阵 $J_2(0) \\oplus J_2(0)$ 与 $J_2(0) \\oplus J_1(0) \\oplus J_1(0)$：特征多项式均为 $\\lambda^4$，最小多项式均为 $\\lambda^2$，但秩分别为 $2$ 和 $1$，不相似！",
        "reason": "仅当阶数 $n \\le 3$ 时“特征多项式 + 最小多项式”唯一决定相似类；$n \\ge 4$ 时中间阶数的 Jordan 块个数可能不同。",
    },
    {
        "subject": "高等代数", "topic": "线性变换与特征值",
        "claim": "两个均可对角化的矩阵 $A, B$，其和 $A+B$ 与积 $AB$ 也必可对角化",
        "counterexample": "$A = \\begin{pmatrix} 1 & 1 \\\\ 0 & 0 \\end{pmatrix}, B = \\begin{pmatrix} -1 & 0 \\\\ 0 & 0 \\end{pmatrix}$ 均可对角化，但 $A+B = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}$ 不可对角化；取 $A=\\begin{pmatrix}1&0\\\\0&-1\\end{pmatrix}, B=\\begin{pmatrix}1&1\\\\0&-1\\end{pmatrix}$ 则 $AB=\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ 不可对角化",
        "reason": "只有当 $A, B$ **可交换（$AB=BA$）**时，二者才可**同时对角化**，从而 $A+B$ 与 $AB$ 均可对角化。",
    },
    {
        "subject": "高等代数", "topic": "线性变换与特征值",
        "claim": "若 $AB$ 与 $BA$ 具有相同特征多项式，则 $AB$ 与 $BA$ 必相似",
        "counterexample": "$A = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}, B = \\begin{pmatrix} 1 & 0 \\\\ 0 & 0 \\end{pmatrix}$：$BA = \\begin{pmatrix} 0 & 1 \\\\ 0 & 0 \\end{pmatrix}$ 而 $AB = 0$，二者不相似",
        "reason": "仅当 $A$ 或 $B$ 可逆时 $AB \\sim BA$；一般情形下 $AB$ 与 $BA$ 的零特征值 Jordan 块尺寸可相差 1。",
    },
    {
        "subject": "高等代数", "topic": "线性变换与特征值",
        "claim": "若实矩阵 $A$ 与 $B$ 在复数域 $\\mathbb{C}$ 上相似，则未必在实数域 $\\mathbb{R}$ 上相似（常见反向误区！）",
        "counterexample": "**其实这恰是真命题（不随数域扩大改变）**；但对应的**合同**命题为假：$I_2$ 与 $-I_2$ 在 $\\mathbb{C}$ 上合同（取 $C=iI_2$），在 $\\mathbb{R}$ 上因正负惯性指数不同而不合同！",
        "reason": "相似由初等因子/有理标准形唯一决定（线性方程组解的存在性不随扩域改变）；而合同涉及二次方程开根号，强烈依赖数域。",
    },
    {
        "subject": "高等代数", "topic": "二次型与正定性",
        "claim": "实矩阵 $A$ 若所有特征值全为正数，则 $A$ 必为正定矩阵（或 $x^T A x > 0$）",
        "counterexample": "非对称矩阵 $A = \\begin{pmatrix} 1 & 10 \\\\ 0 & 1 \\end{pmatrix}$ 特征值全为 $1 > 0$，但取 $x = (1,-1)^T$ 时 $x^T A x = 1 - 10 + 1 = -8 < 0$",
        "reason": "二次型只取决于对称部分 $\\frac{A+A^T}{2}$，非对称矩阵的特征值与 $\\frac{A+A^T}{2}$ 的特征值无关。",
    },
    {
        "subject": "高等代数", "topic": "二次型与正定性",
        "claim": "实对称矩阵 $A$ 半正定 $\\iff$ 所有顺序主子式非负（$\\Delta_k \\ge 0$）",
        "counterexample": "$A = \\begin{pmatrix} 0 & 0 \\\\ 0 & -1 \\end{pmatrix}$ 的顺序主子式 $\\Delta_1 = 0 \\ge 0, \\Delta_2 = 0 \\ge 0$，但 $A$ 是负半定的！",
        "reason": "Sylvester 顺序主子式判别法仅适用于**严格正定**；半正定必须要求**所有主子式**（不仅是顺序主子式）均非负。",
    },
    {
        "subject": "高等代数", "topic": "二次型与正定性",
        "claim": "两个实正定矩阵 $A, B$ 的乘积 $AB$ 仍是对称正定矩阵",
        "counterexample": "$A = \\begin{pmatrix} 2 & 1 \\\\ 1 & 1 \\end{pmatrix}, B = \\begin{pmatrix} 1 & 0 \\\\ 0 & 2 \\end{pmatrix}$：$AB = \\begin{pmatrix} 2 & 2 \\\\ 1 & 2 \\end{pmatrix}$ 甚至不对称！（注：$AB$ 的特征值确实全为正实数且可对角化）",
        "reason": "$AB$ 对称当且仅当 $AB=BA$；不过因 $AB = A^{1/2}(A^{1/2} B A^{1/2}) A^{-1/2}$，它总相似于一个正定矩阵。",
    },
    {
        "subject": "高等代数", "topic": "欧氏空间与正交变换",
        "claim": "欧氏空间上的正交变换必有实特征值，或实反对称矩阵可实对角化",
        "counterexample": "平面旋转矩阵 $R(\\theta) = \\begin{pmatrix} \\cos\\theta & -\\sin\\theta \\\\ \\sin\\theta & \\cos\\theta \\end{pmatrix}$（$\\theta \\neq k\\pi$）无实特征值；反对称矩阵 $\\begin{pmatrix} 0 & -1 \\\\ 1 & 0 \\end{pmatrix}$ 特征值为 $\\pm i$，在 $\\mathbb{R}$ 上不可对角化",
        "reason": "仅**奇数维**实空间的正交变换必有特征值 $\\pm 1$；正交/反对称矩阵在 $\\mathbb{R}$ 上只能正交相似于 $1\\times 1$ 与 $2\\times 2$ 准对角块，在 $\\mathbb{C}$ 上才可酉对角化。",
    },
    {
        "subject": "高等代数", "topic": "双线性函数与辛空间",
        "claim": "任意非零对称或反对称双线性函数都存在规范正交基，或辛空间可以是奇数维",
        "counterexample": "任何奇数阶反对称矩阵 $\\det(A) = \\det(A^T) = (-1)^n \\det(A) = -\\det(A) \\implies \\det(A)=0$，故非退化反对称双线性函数（辛空间）维度**必为偶数**；且辛空间中任意向量均自正交 $f(\\alpha,\\alpha)=0$",
        "reason": "辛空间不存在长度不为零的“单位向量”，必须成对构造双曲平面（辛基 $\\{e_i, f_i\\}$）来得到标准块 $\\begin{pmatrix} 0 & I_m \\\\ -I_m & 0 \\end{pmatrix}$。",
    },
]


# ============================================================================
# 4. 图谱节点挂载与 Markdown / JS 生成
# ============================================================================
def attach_entries_to_chains(ma_entries: list[dict], aa_entries: list[dict]) -> list[dict]:
    by_subj = {
        "math_analysis": [e for e in ma_entries if e["category"] == "knowledge"],
        "advanced_algebra": [e for e in aa_entries if e["category"] == "knowledge"],
    }
    probs_by_subj = {
        "math_analysis": [e for e in ma_entries if e["category"] == "problem"],
        "advanced_algebra": [e for e in aa_entries if e["category"] == "problem"],
    }
    # 构建 知识条目 ID -> 关联题目列表 反向索引
    probs_by_kid: dict[str, dict[str, list[dict]]] = {"math_analysis": {}, "advanced_algebra": {}}
    for subj, plist in probs_by_subj.items():
        kmap = probs_by_kid[subj]
        for p in plist:
            for kid in p.get("related_knowledge_ids") or []:
                kmap.setdefault(kid, []).append(p)

    enriched_chains = []
    for chain in THEOREM_CHAINS:
        pool = by_subj[chain["subject"]]
        kmap = probs_by_kid[chain["subject"]]
        nodes_out = []
        for node in chain["nodes"]:
            kws = [k.lower() for k in node["keywords"]]
            ch_set = set(node["chapters"])
            scored = []
            for e in pool:
                if e["chapterNumber"] not in ch_set:
                    continue
                hi = (e["title"] + " " + " ".join(e.get("tags", []))).lower()
                mid = (e["primary"] or "").lower()
                score = 0
                for kw in kws:
                    if kw in hi:
                        score += 10
                    elif kw in mid:
                        score += 2
                if score > 0:
                    # 优先排序：主线 core > 拓展 supp_k > 李扬 ly_k > 深化 fusion
                    b_bonus = {"core": 40, "supp_k": 25, "ly_k": 15, "fusion": 10}.get(e["bucket"], 0)
                    scored.append((score + b_bonus, e))
            scored.sort(key=lambda x: -x[0])

            # 精选每个节点挂载的代表性条目（主线全留，拓展与李扬按相关度精选前若干条）
            core_refs = []
            supp_refs = []
            ly_refs = []
            for _, e in scored:
                brief = {
                    "id": e["id"],
                    "bucket": e["bucket"],
                    "source": e["sourceLabel"],
                    "type": e["type"],
                    "title": e["title"],
                    "chapter": e["chapterTitle"],
                }
                if e["bucket"] == "core" and len(core_refs) < 8:
                    core_refs.append(brief)
                elif e["bucket"] in ("supp_k", "fusion") and len(supp_refs) < 8:
                    supp_refs.append(brief)
                elif e["bucket"] == "ly_k" and len(ly_refs) < 10:
                    ly_refs.append(brief)

            # 反查该节点关联定理的代表精刷题（优先 core，兼顾 challenge，最多精选 4 道）
            matched_kids = {e["id"] for _, e in scored[:30]}
            prob_hits: dict[str, tuple[int, dict]] = {}
            for kid in matched_kids:
                for p in kmap.get(kid) or []:
                    pid = p["id"]
                    prev_cnt = prob_hits[pid][0] if pid in prob_hits else 0
                    prob_hits[pid] = (prev_cnt + 1, p)
            ranked_probs = sorted(
                prob_hits.values(),
                key=lambda x: (
                    2 if x[1].get("tier") == "core" else (1 if x[1].get("tier") == "challenge" else 0),
                    1 if x[1].get("chapterNumber") in ch_set else 0,
                    x[0],
                    -int(x[1].get("order") or 0),
                ),
                reverse=True,
            )
            prob_refs = [
                {
                    "id": p["id"],
                    "tier": p.get("tier") or "core",
                    "difficulty": p.get("difficulty") or "",
                    "source": p.get("sourceLabel") or "",
                    "title": p.get("title") or "",
                    "section": p.get("sectionId") or "",
                }
                for _, p in ranked_probs[:4]
            ]

            nodes_out.append({
                "id": node["id"],
                "label": node["label"],
                "sub": node["sub"],
                "col": node["col"],
                "row": node["row"],
                "chapters": node["chapters"],
                "core": core_refs,
                "supp": supp_refs,
                "liyang": ly_refs,
                "problems": prob_refs,
                "totalMatched": len(scored),
            })

        enriched_chains.append({
            "id": chain["id"],
            "subject": chain["subject"],
            "title": chain["title"],
            "subtitle": chain["subtitle"],
            "summary": chain["summary"],
            "nodes": nodes_out,
            "edges": chain["edges"],
        })
    return enriched_chains


def write_graph_markdown_and_js(chains: list[dict], ma_entries: list[dict], aa_entries: list[dict]):
    ma_k = [e for e in ma_entries if e["category"] == "knowledge"]
    aa_k = [e for e in aa_entries if e["category"] == "knowledge"]
    core_total = sum(1 for e in ma_k + aa_k if e["bucket"] == "core")
    supp_total = sum(1 for e in ma_k + aa_k if e["bucket"] == "supp_k")
    ly_total = sum(1 for e in ma_k + aa_k if e["bucket"] == "ly_k")
    fusion_total = sum(1 for e in ma_k + aa_k if e["bucket"] == "fusion")

    lines = [
        "# 考研数学定理证明依赖图谱（数学分析 × 高等代数）",
        "",
        f"> 基于融合知识库 `schema v2.0.0` 全量构建：**{core_total} 条主线定理 + {supp_total} 条原书拓展命题 + {ly_total} 条李扬强化结论**（另含 {fusion_total} 条多书融合理论条目），按逻辑证明依赖关系整理为 **8 条核心主干链（数分 6 链 + 高代 2 链）**。",
        "> 本图谱已同步编译为交互式前端数据 [`fused_math_app/data_graph.js`](../fused_math_app/data_graph.js)，可在精装讲义工作台顶栏点击「**图谱**」直接可视化浏览并一键跳转至对应条目证明。",
        "",
        "## 目录总览",
        "",
        "| 编号 | 学科 | 核心逻辑链 | 覆盖主线章节 | 节点数 | 逻辑边数 |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]

    for idx, ch in enumerate(chains, 1):
        subj_name = "数学分析" if ch["subject"] == "math_analysis" else "高等代数"
        lines.append(
            f"| {idx} | {subj_name} | [{ch['title']}](#{idx}-{ch['id']}) | {ch['subtitle']} | {len(ch['nodes'])} | {len(ch['edges'])} |"
        )
    lines.append("")

    for idx, ch in enumerate(chains, 1):
        subj_name = "数学分析" if ch["subject"] == "math_analysis" else "高等代数"
        lines.extend([
            "---",
            "",
            f'<a id="{idx}-{ch["id"]}"></a>',
            f"## {idx}. 【{subj_name}】{ch['title']}",
            "",
            f"**覆盖主线**：{ch['subtitle']}  ",
            f"**逻辑主线**：{ch['summary']}",
            "",
            "```mermaid",
            "flowchart LR",
        ])
        for n in ch["nodes"]:
            safe_lbl = f"{n['label']}\\n({n['sub']})".replace('"', "'")
            lines.append(f'  {n["id"]}["{safe_lbl}"]')
        for e in ch["edges"]:
            lbl = e["label"].replace('"', "'")
            if e["type"] == "equiv":
                lines.append(f'  {e["from"]} <-->|"{lbl}"| {e["to"]}')
            else:
                lines.append(f'  {e["from"]} -->|"{lbl}"| {e["to"]}')
        lines.extend(["```", ""])

        lines.append("### 节点对应融合库条目清单")
        lines.append("")
        for n in ch["nodes"]:
            lines.append(f"#### {n['label']}（{n['sub']} · 关联 {n['totalMatched']} 条知识）")
            if n["core"]:
                lines.append("- **主线核心定理**：" + "；".join(f"`{x['id']}` {x['title']}" for x in n["core"][:5]))
            if n["supp"]:
                lines.append("- **原书拓展命题（谢/程/王/深化）**：" + "；".join(f"`{x['id']}` [{x['source']}] {x['title']}" for x in n["supp"][:5]))
            if n["liyang"]:
                lines.append("- **李扬强化结论**：" + "；".join(f"`{x['id']}` {x['title']}" for x in n["liyang"][:6]))
            if n.get("problems"):
                lines.append("- **代表精刷题**：" + "；".join(f"`{x['id']}` [{x['tier']}] {x['title']}" for x in n["problems"][:4]))
            lines.append("")

    md_path = OUT_DIR / "定理证明依赖图谱.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")

    js_path = APP_DIR / "data_graph.js"
    js_payload = json.dumps(chains, ensure_ascii=False, separators=(",", ":"))
    js_path.write_text(
        "// Auto-generated by study_derivatives/build_derivatives.py\n"
        f"window.__FUSED_GRAPH_DATA__ = {js_payload};\n",
        encoding="utf-8",
    )
    return md_path, js_path


# ============================================================================
# 5. 高频反例与易错陷阱速查手册生成
# ============================================================================
def extract_kb_counterexamples(ma_entries: list[dict], aa_entries: list[dict]) -> list[dict]:
    found = []
    specific_ce_kw = ("Dirichlet 函数", "Riemann 函数", "Weierstrass 处处连续", "Weierstrass 病态", "Peano 反例", "Volterra")
    for e in ma_entries + aa_entries:
        eid = e.get("id", "")
        is_split = bool(re.search(r"-Q(?:\d+|REM)$", eid))
        title = e.get("title", "") or ""
        etype = e.get("type", "") or ""
        # 拆出的单题卡不再仅凭继承自父题组的 tags 误匹配，须在标题或题干/解答中显式含反例/辨析信号
        if is_split:
            hay = f"{etype} {title} {(e.get('primary') or '')[:220]}"
        else:
            hay = f"{etype} {title} {' '.join(e.get('tags', []))}"
        if any(k in hay for k in ("反例", "误区", "辨析", "陷阱")) or any(k in title for k in specific_ce_kw):
            found.append(e)
    return found


def _md_cell(text: str) -> str:
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def write_counterexamples_manual(kb_ces: list[dict]) -> Path:
    ma_curated = [c for c in CURATED_COUNTEREXAMPLES if c["subject"] == "数学分析"]
    aa_curated = [c for c in CURATED_COUNTEREXAMPLES if c["subject"] == "高等代数"]

    lines = [
        "# 考研数学高频反例与易错陷阱速查手册",
        "",
        f"> 双科全覆盖：**{len(ma_curated)} 大数学分析高频反例 + {len(aa_curated)} 大高等代数高频反例**（精编速查表），外加融合知识库中自动抽提的 **{len(kb_ces)} 条原书反例与概念辨析索引**。",
        "> 考前冲刺用法：遮住“经典反例构造”列，逐条判断“常见误判”真伪并尝试手写构造反例，凡卡壳处即补齐背后缺失的定理前提。",
        "",
        "---",
        "",
        f"## 一、数学分析 24 大高频反例速查表",
        "",
        "| # | 专题 | 常见误判（伪命题 / 易错点） | 经典反例构造 | 失效本质（缺失前提） |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ]
    for i, c in enumerate(ma_curated, 1):
        lines.append(f"| {i} | {_md_cell(c['topic'])} | {_md_cell(c['claim'])} | {_md_cell(c['counterexample'])} | {_md_cell(c['reason'])} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 二、高等代数 18 大高频反例与辨析速查表",
        "",
        "| # | 专题 | 常见误判（伪命题 / 易错点） | 经典反例构造 | 失效本质（缺失前提） |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ])
    for i, c in enumerate(aa_curated, 1):
        lines.append(f"| {i} | {_md_cell(c['topic'])} | {_md_cell(c['claim'])} | {_md_cell(c['counterexample'])} | {_md_cell(c['reason'])} |")

    lines.extend([
        "",
        "---",
        "",
        f"## 三、融合知识库显式反例与辨析完整索引（共 {len(kb_ces)} 条）",
        "",
        "以下条目直接来自 `fused_knowledge_base/`（华师大主线 + 谢惠民 + 程艺 + 王高代 + 李扬），可在精装讲义工作台搜索框直接输入条目 ID 或标题秒定位完整证明与解答：",
        "",
        "| 条目 ID | 学科与章节 | 来源 | 类型 | 标题 |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])
    for e in kb_ces:
        subj = "数分" if e["subject"] == "math_analysis" else "高代"
        safe_title = e["title"].replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{e['id']}` | {subj} · {e['chapterTitle']} | {e['sourceLabel']} | {e['type']} | {safe_title} |"
        )

    out_path = OUT_DIR / "高频反例与易错陷阱速查手册.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


# ============================================================================
# 6. Anki MathJax 转换与原生 .apkg + 标准 .txt 导出器（零第三方依赖）
# ============================================================================
def to_anki_mathjax_html(raw: str, inline: bool = False) -> str:
    """将 Markdown + $...$ / $$...$$ 转换为 Anki 2.1.54+ 原生 MathJax HTML（\\(...\\) 与 \\[...\\]）"""
    if not raw:
        return ""
    store = []

    def save_escaped_dollar(_m):
        idx = len(store)
        store.append("$")
        return f"\x00AM{idx}\x00"

    def save_block(m):
        idx = len(store)
        # MathJax 内必须转义 < > & 防止浏览器当成 HTML 标签吃掉
        tex = html.escape(m.group(1).strip(), quote=False)
        store.append(f"\\[{tex}\\]")
        return f"\x00AM{idx}\x00"

    def save_inline(m):
        idx = len(store)
        tex = html.escape(m.group(1).strip(), quote=False)
        store.append(f"\\({tex}\\)")
        return f"\x00AM{idx}\x00"

    text = re.sub(r"\\\$", save_escaped_dollar, str(raw))
    text = re.sub(r"\$\$([\s\S]*?)\$\$", save_block, text)
    text = re.sub(r"\$([^\n$]+?)\$", save_inline, text)

    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(^|[^*])\*([^\s*][^*]*?[^\s*]|[^\s*])\*(?!\*)", r"\1<em>\2</em>", text)
    text = re.sub(r"`([^`]+?)`", r"<code>\1</code>", text)
    text = re.sub(r"^#{1,4}\s+(.+)$", r"<strong>\1</strong>", text, flags=re.M)

    if inline:
        out = "<br>".join(ln.strip() for ln in text.strip().splitlines() if ln.strip())
    else:
        paras = []
        for blk in re.split(r"\n{2,}", text):
            b = blk.strip()
            if not b:
                continue
            if re.match(r"^(?:-{3,}|\*{3,})$", b):
                paras.append('<hr class="answer-sep">')
                continue
            lines = b.split("\n")
            if all(re.match(r"^[-*•]\s+", ln.strip()) for ln in lines):
                items_html = "".join("<li>" + re.sub(r"^[-*•]\s+", "", ln.strip()) + "</li>" for ln in lines)
                paras.append(f"<ul>{items_html}</ul>")
            elif len(lines) >= 2 and all(re.match(r"^\d+\.\s+", ln.strip()) for ln in lines):
                items_html = "".join("<li>" + re.sub(r"^\d+\.\s+", "", ln.strip()) + "</li>" for ln in lines)
                paras.append(f"<ol>{items_html}</ol>")
            else:
                paras.append("<p>" + "<br>".join(lines) + "</p>")
        out = "".join(paras)

    def restore(m):
        return store[int(m.group(1))]

    return re.sub(r"\x00AM(\d+)\x00", restore, out)


def stable_int_id(seed: str) -> int:
    h = hashlib.sha256(seed.encode("utf-8")).digest()
    return int.from_bytes(h[:6], "big") | (1 << 40)


def stable_guid(seed: str) -> str:
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:10]


ANKI_CARD_CSS = """
.card {
  font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", Georgia, serif;
  font-size: 16px;
  line-height: 1.85;
  color: #1a1a19;
  background-color: #faf9f6;
  text-align: left;
  max-width: 720px;
  margin: 0 auto;
  padding: 18px 20px;
}
.nightMode .card {
  color: #e8e7e3;
  background-color: #141413;
}
.meta {
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
  font-size: 12px;
  color: #8c8a83;
  margin-bottom: 8px;
}
.title {
  font-size: 17px;
  font-weight: 700;
  margin-bottom: 12px;
}
.body p { margin: 0 0 10px 0; }
.answer-sep {
  border: none;
  border-top: 1px solid #d4d1c8;
  margin: 18px 0 14px;
}
.proof {
  border-left: 1.5px solid #cfcdc4;
  padding-left: 16px;
}
.qed {
  text-align: right;
  color: #8c8a83;
  margin-top: 6px;
}
""".strip()


def write_anki_tsv(cards: list[dict], out_txt: Path):
    """生成 Anki 2.1.54+ 标准 UTF-8 Tab 分隔文件（可直接文件->导入，保留子牌组与标签）"""
    header = [
        "#separator:tab",
        "#html:true",
        "#deck column:1",
        "#tags column:4",
    ]
    rows = []
    for c in cards:
        deck = c["deck"].replace("\t", " ").replace("\n", " ")
        front = c["front"].replace("\t", " ").replace("\n", " ")
        back = c["back"].replace("\t", " ").replace("\n", " ")
        tags = " ".join(c["tags"]).replace("\t", " ").replace("\n", " ")
        rows.append(f"{deck}\t{front}\t{back}\t{tags}")
    out_txt.write_text("\n".join(header + rows) + "\n", encoding="utf-8")


def write_anki_apkg(cards: list[dict], root_deck_name: str, out_apkg: Path):
    """使用 Python 标准库 sqlite3 + zipfile 构建标准 Anki 2.1 .apkg 牌组包"""
    now_sec = int(time.time())
    now_ms = int(time.time() * 1000)
    model_id = stable_int_id("fused_math_anki_model_v1")

    # 收集全部子牌组
    deck_names = sorted({c["deck"] for c in cards})
    decks_dict = {
        "1": {
            "id": 1, "mod": now_sec, "name": "Default", "usn": 0,
            "lrnToday": [0, 0], "revToday": [0, 0], "newToday": [0, 0],
            "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": "", "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        }
    }
    deck_id_map = {}
    for dname in deck_names:
        did = stable_int_id("deck:" + dname)
        deck_id_map[dname] = did
        decks_dict[str(did)] = {
            "id": did, "mod": now_sec, "name": dname, "usn": -1,
            "lrnToday": [0, 0], "revToday": [0, 0], "newToday": [0, 0],
            "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": f"{root_deck_name}（由考研数学融合知识库自动生成）",
            "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        }

    models_dict = {
        str(model_id): {
            "id": model_id,
            "name": "考研数学精装讲义卡",
            "type": 0,
            "mod": now_sec,
            "usn": -1,
            "sortf": 0,
            "did": deck_id_map[deck_names[0]] if deck_names else 1,
            "tmpls": [
                {
                    "name": "定理与证明卡",
                    "ord": 0,
                    "qfmt": "{{Front}}",
                    "afmt": '{{FrontSide}}<hr class="answer-sep">{{Back}}',
                    "bqfmt": "",
                    "bafmt": "",
                    "did": None,
                    "bfont": "",
                    "bsize": 0,
                }
            ],
            "flds": [
                {"name": "Front", "ord": 0, "sticky": False, "rtl": False, "font": "Arial", "size": 16, "media": []},
                {"name": "Back", "ord": 1, "sticky": False, "rtl": False, "font": "Arial", "size": 16, "media": []},
            ],
            "css": ANKI_CARD_CSS,
            "latexPre": "\\documentclass[12pt]{article}\n\\special{papersize=3in,5in}\n\\usepackage{amssymb,amsmath}\n\\pagestyle{empty}\n\\setlength{\\parindent}{0in}\n\\begin{document}\n",
            "latexPost": "\\end{document}",
            "latexsvg": False,
            "req": [[0, "all", [0]]],
        }
    }

    dconf_dict = {
        "1": {
            "id": 1, "mod": 0, "name": "Default", "usn": 0, "maxTaken": 60,
            "autoplay": True, "timer": 0, "replayq": True,
            "new": {"bury": False, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 0], "order": 1, "perDay": 20},
            "rev": {"bury": False, "ease4": 1.3, "ivlFct": 1, "maxIvl": 36500, "perDay": 200, "hardFactor": 1.2},
            "lapse": {"delays": [10], "leechAction": 1, "leechFails": 8, "minInt": 1, "mult": 0},
        }
    }

    conf_dict = {
        "activeDecks": [1], "curDeck": 1, "newSpread": 0, "collapseTime": 1200,
        "timeLim": 0, "estTimes": True, "dueCounts": True, "curModel": model_id,
        "nextPos": len(cards) + 1, "sortType": "noteFld", "sortBackwards": False,
        "addToCur": True, "dayLearnFirst": False,
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "collection.anki2"
        conn = sqlite3.connect(str(db_path))
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE col (
                id integer primary key, crt integer not null, mod integer not null,
                scm integer not null, ver integer not null, dty integer not null,
                usn integer not null, ls integer not null, conf text not null,
                models text not null, decks text not null, dconf text not null, tags text not null
            );
            CREATE TABLE notes (
                id integer primary key, guid text not null, mid integer not null,
                mod integer not null, usn integer not null, tags text not null,
                flds text not null, sfld integer not null, csum integer not null,
                flags integer not null, data text not null
            );
            CREATE TABLE cards (
                id integer primary key, nid integer not null, did integer not null,
                ord integer not null, mod integer not null, usn integer not null,
                type integer not null, queue integer not null, due integer not null,
                ivl integer not null, factor integer not null, reps integer not null,
                lapses integer not null, left integer not null, odue integer not null,
                odid integer not null, flags integer not null, data text not null
            );
            CREATE TABLE revlog (
                id integer primary key, cid integer not null, usn integer not null,
                ease integer not null, ivl integer not null, lastIvl integer not null,
                factor integer not null, time integer not null, type integer not null
            );
            CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
            CREATE INDEX ix_notes_usn on notes (usn);
            CREATE INDEX ix_cards_usn on cards (usn);
            CREATE INDEX ix_revlog_usn on revlog (usn);
            CREATE INDEX ix_cards_nid on cards (nid);
            CREATE INDEX ix_cards_sched on cards (did, queue, due);
            CREATE INDEX ix_revlog_cid on revlog (cid);
            CREATE INDEX ix_notes_csum on notes (csum);
        """)

        cur.execute(
            "INSERT INTO col VALUES (1,?,?,?,?,0,0,0,?,?,?,?,?)",
            (
                now_sec, now_ms, now_ms, 11,
                json.dumps(conf_dict, ensure_ascii=False),
                json.dumps(models_dict, ensure_ascii=False),
                json.dumps(decks_dict, ensure_ascii=False),
                json.dumps(dconf_dict, ensure_ascii=False),
                "{}",
            ),
        )

        for idx, c in enumerate(cards, 1):
            nid = stable_int_id(f"note:{c['uid']}")
            cid = stable_int_id(f"card:{c['uid']}")
            guid = stable_guid(c["uid"])
            tags_str = " " + " ".join(c["tags"]) + " " if c["tags"] else ""
            flds = f"{c['front']}\x1f{c['back']}"
            sfld = re.sub(r"<[^>]+>", "", c["front"])[:120]
            csum = int(hashlib.sha1(sfld.encode("utf-8")).hexdigest()[:8], 16)
            did = deck_id_map[c["deck"]]

            cur.execute(
                "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,0,'')",
                (nid, guid, model_id, now_sec, -1, tags_str, flds, sfld, csum),
            )
            cur.execute(
                "INSERT INTO cards VALUES (?,?,?,?,?,?,0,0,?,0,0,0,0,0,0,0,0,'')",
                (cid, nid, did, 0, now_sec, -1, idx),
            )

        conn.commit()
        conn.close()

        with zipfile.ZipFile(out_apkg, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_path, arcname="collection.anki2")
            zf.writestr("media", "{}")


def entry_to_anki_card(e: dict, root_deck: str) -> dict:
    subj_zh = "数学分析" if e["subject"] == "math_analysis" else "高等代数"
    ch_clean = e["chapterTitle"].replace("::", "·")
    deck = f"{root_deck}::{subj_zh}::{ch_clean}"
    meta_parts = [e["sourceLabel"], e["type"], f"{e['chapterTitle']} {e['sectionTitle']}"]
    if e.get("origin"):
        meta_parts.append(e["origin"])
    meta_html = f'<div class="meta">{" · ".join(html.escape(p) for p in meta_parts if p)}</div>'
    title_html = f'<div class="title">{to_anki_mathjax_html(e["title"], inline=True)}</div>'
    body_html = f'<div class="body">{to_anki_mathjax_html(e["primary"])}</div>'
    proof_raw = e["secondary"] if (e["secondary"] and e["secondary"].strip()) else "（基本定义或直接结论）"
    back_html = f'<div class="proof">{to_anki_mathjax_html(proof_raw)}<div class="qed">□</div></div>'

    clean_tags = []
    for t in [subj_zh, e["sourceLabel"], e["type"]] + list(e.get("tags", [])):
        t_clean = re.sub(r"\s+", "_", str(t).strip())
        if t_clean and t_clean not in clean_tags:
            clean_tags.append(t_clean)

    return {
        "uid": e["id"],
        "deck": deck,
        "front": meta_html + title_html + body_html,
        "back": back_html,
        "tags": clean_tags,
    }


def build_all_anki_packages(ma_entries: list[dict], aa_entries: list[dict], kb_ces: list[dict]) -> list[dict]:
    ANKI_DIR.mkdir(parents=True, exist_ok=True)
    for stale in list(ANKI_DIR.glob("*.apkg")) + list(ANKI_DIR.glob("*.txt")):
        stale.unlink()

    # 核心定理/拓展命题/李扬结论（不含 fusion 与习题）
    ma_theorems = [e for e in ma_entries if e["bucket"] in ("core", "supp_k", "ly_k")]
    aa_theorems = [e for e in aa_entries if e["bucket"] in ("core", "supp_k", "ly_k")]

    ma_cards = [entry_to_anki_card(e, "考研数学融合定理库") for e in ma_theorems]
    aa_cards = [entry_to_anki_card(e, "考研数学融合定理库") for e in aa_theorems]
    all_cards = ma_cards + aa_cards

    # 反例专项闪卡（42 条精编 + 全库显式反例去重）
    ce_cards = []
    for idx, c in enumerate(CURATED_COUNTEREXAMPLES, 1):
        front = (
            f'<div class="meta">{html.escape(c["subject"])} · 高频反例辨析 · {html.escape(c["topic"])}</div>'
            f'<div class="title">判断真伪并构造反例</div>'
            f'<div class="body">{to_anki_mathjax_html(c["claim"])}</div>'
        )
        back = (
            f'<div class="proof">'
            f'<p><strong>经典反例：</strong>{to_anki_mathjax_html(c["counterexample"], inline=True)}</p>'
            f'<p><strong>失效本质：</strong>{to_anki_mathjax_html(c["reason"], inline=True)}</p>'
            f'<div class="qed">□</div></div>'
        )
        ce_cards.append({
            "uid": f"CURATED-CE-{idx:03d}",
            "deck": f"考研数学高频反例速记::{c['subject']}::{c['topic']}",
            "front": front,
            "back": back,
            "tags": [c["subject"], "高频反例", re.sub(r"\s+", "_", c["topic"])],
        })
    for e in kb_ces:
        ce_cards.append(entry_to_anki_card(e, "考研数学高频反例速记"))

    specs = [
        (f"考研数学_数学分析_{len(ma_cards)}核心定理与命题", "数学分析核心定理", ma_cards),
        (f"考研数学_高等代数_{len(aa_cards)}核心定理与命题", "高等代数核心定理", aa_cards),
        (f"考研数学_双科融合_{len(all_cards)}核心定理全集", "考研数学双科融合定理全集", all_cards),
        ("考研数学_高频反例与辨析速记包", "考研数学高频反例速记", ce_cards),
    ]

    summary = []
    for base_name, title, cards in specs:
        apkg_path = ANKI_DIR / f"{base_name}.apkg"
        txt_path = ANKI_DIR / f"{base_name}.txt"
        write_anki_apkg(cards, title, apkg_path)
        write_anki_tsv(cards, txt_path)
        summary.append({
            "name": base_name,
            "cards": len(cards),
            "apkg_kb": round(apkg_path.stat().st_size / 1024, 1),
            "txt_kb": round(txt_path.stat().st_size / 1024, 1),
        })
    return summary


def write_llms_txt(
    ma_raw: dict,
    ma_entries: list[dict],
    aa_raw: dict,
    aa_entries: list[dict],
    chains: list[dict],
) -> tuple[Path, Path]:
    """生成符合 llmstxt.org 规范与 Math 2.0 Agent-Native 理念的离线知识图谱索引 llms.txt。"""
    all_entries = ma_entries + aa_entries
    k_entries = [e for e in all_entries if e.get("category") == "knowledge"]
    p_entries = [e for e in all_entries if e.get("category") == "problem"]
    uses_edges = sum(len(e.get("uses_ids") or []) for e in k_entries)
    refutes_edges = sum(len(e.get("refutes") or []) for e in k_entries)
    multi_proofs = sum(1 for e in all_entries if e.get("proofs"))
    total_redirects = len(ma_raw.get("idRedirects") or {}) + len(aa_raw.get("idRedirects") or {})

    lines: list[str] = [
        "# Column math · 考研数学原子化融合知识图谱与形式化规范库",
        "",
        f"> 100% 离线考研数学（数学分析 + 高等代数）单一数据源（SSOT）知识图谱与刷题工作台。融合华东师大《数学分析》第5版、谢惠民《习题课讲义》、程艺《数学分析讲义》、王萼芳《高等代数》第5版与李扬双科《强化讲义》，共 {len(all_entries)} 个带永久 ID 的原子节点（{len(k_entries)} 条理论知识节点 + {len(p_entries)} 道例题/习题节点，{uses_edges} 条严格无环依赖边 `uses_ids`、{refutes_edges} 条反例精确证伪边 `refutes`、{multi_proofs} 条多证法结构化解耦条目、`idRedirects` 永久重定向 {total_redirects} 条）。",
        "",
        "## Agent 检索与机器可读接口 (Math 2.0 Protocol)",
        "",
        "- **离线文件直读（无需启动服务）**：",
        "  - 数学分析 SSOT JSON: `fused_knowledge_base/math_analysis/fused_math_analysis.json`",
        "  - 高等代数 SSOT JSON: `fused_knowledge_base/advanced_algebra/fused_advanced_algebra.json`",
        "  - JSON Schema 规范: `fused_knowledge_base/schema.json`",
        "  - 三级考点分类树: `fused_knowledge_base/spec_v3/taxonomy_v3.json`",
        "  - 多书统一符号注册表: `fused_knowledge_base/spec_v3/notation_registry.json`",
        "- **本地桌面端只读 HTTP API（运行 `python fused_math_app/launcher.py` 时，默认 `http://127.0.0.1:18765`）**：",
        "  - 全局索引地图: `GET /llms.txt`",
        "  - 全库轻量节点目录: `GET /api/kb/nodes.json`（支持 `?subject=math_analysis|advanced_algebra&category=knowledge|problem`）",
        "  - 单节点结构化 JSON: `GET /api/kb/entry/<id>.json`（自动解析历史 `idRedirects`，含入边/出边与证伪反例）",
        "  - 单节点纯净 Markdown: `GET /api/kb/entry/<id>.md`",
        "  - 局部因果子图 (1-2 跳 DAG): `GET /api/kb/subgraph/<id>?hops=2`",
        "  - BM25 数学全文检索: `GET /api/kb/search?q=<关键词>&subject=<可选>&category=<可选>&limit=15`",
        "  - 多书统一符号注册表: `GET /api/kb/notations.json`",
        "",
        "## 八大宏观定理证明依赖链",
        "",
    ]
    for ch in chains:
        subj_lbl = "数学分析" if ch["subject"] == "math_analysis" else "高等代数"
        node_names = " → ".join(n["label"] for n in ch["nodes"])
        lines.append(f"- **[{subj_lbl}] {ch['title']}** (`{ch['id']}`): {node_names}")

    lines.extend(["", "## 数学分析 24 篇章节索引 (`math_analysis`)", ""])
    for ch in ma_raw.get("chapters", []):
        c_entries = [e for s in ch.get("sections", []) for e in s.get("entries", [])]
        ck = sum(1 for e in c_entries if e.get("category") == "knowledge")
        cp = sum(1 for e in c_entries if e.get("category") == "problem")
        lines.append(
            f"- [{ch['title']}](math_analysis/{ch['slug']}.md): 理论 {ck} 条 · 题目 {cp} 道 — {ch.get('summary', '')[:90]}"
        )

    lines.extend(["", "## 高等代数 11 篇章节索引 (`advanced_algebra`)", ""])
    for ch in aa_raw.get("chapters", []):
        c_entries = [e for s in ch.get("sections", []) for e in s.get("entries", [])]
        ck = sum(1 for e in c_entries if e.get("category") == "knowledge")
        cp = sum(1 for e in c_entries if e.get("category") == "problem")
        lines.append(
            f"- [{ch['title']}](advanced_algebra/{ch['slug']}.md): 理论 {ck} 条 · 题目 {cp} 道 — {ch.get('summary', '')[:90]}"
        )

    lines.extend(["", "## 主线核心定理永久 ID 速查 (`CORE` Backbone)", ""])
    for e in k_entries:
        if e["id"].startswith(("MA-CORE-", "AA-CORE-")):
            u_str = f" | uses: {', '.join(e['uses_ids'][:3])}" if e.get("uses_ids") else " | [公理/定义根]"
            lines.append(f"- `{e['id']}` ({e['type']}) {e['title']}{u_str}")

    lines.extend(["", "## 反例精确证伪索引 (`refutes` Edges)", ""])
    for e in k_entries:
        for r in e.get("refutes") or []:
            lines.append(f"- `{e['id']}` 证伪 `{r['target_id']}`: {r['condition']}")

    content = "\n".join(lines) + "\n"
    kb_llms = KB_DIR / "llms.txt"
    app_llms = APP_DIR / "llms.txt"
    kb_llms.write_text(content, encoding="utf-8")
    app_llms.write_text(content, encoding="utf-8")
    return kb_llms, app_llms


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ma_raw, ma_entries = load_canonical_entries(KB_DIR / "math_analysis" / "fused_math_analysis.json")
    aa_raw, aa_entries = load_canonical_entries(KB_DIR / "advanced_algebra" / "fused_advanced_algebra.json")

    chains = attach_entries_to_chains(ma_entries, aa_entries)
    graph_md, graph_js = write_graph_markdown_and_js(chains, ma_entries, aa_entries)

    kb_ces = extract_kb_counterexamples(ma_entries, aa_entries)
    ce_md = write_counterexamples_manual(kb_ces)

    kb_llms, _ = write_llms_txt(ma_raw, ma_entries, aa_raw, aa_entries, chains)

    anki_summary = build_all_anki_packages(ma_entries, aa_entries, kb_ces)

    print("=== BUILD DERIVATIVES SUCCESS ===")
    print(f"Graph MD: {graph_md.name} ({round(graph_md.stat().st_size/1024, 1)} KB)")
    print(f"Graph JS: {graph_js.name} ({round(graph_js.stat().st_size/1024, 1)} KB)")
    print(f"LLMs Map: {kb_llms.name} ({round(kb_llms.stat().st_size/1024, 1)} KB)")
    print(f"Counterexamples MD: {ce_md.name} ({round(ce_md.stat().st_size/1024, 1)} KB) | 42 curated + {len(kb_ces)} KB entries")
    print("Anki Packages:")
    for s in anki_summary:
        print(f"  - {s['name']}: {s['cards']} cards | .apkg {s['apkg_kb']} KB | .txt {s['txt_kb']} KB")


if __name__ == "__main__":
    main()
