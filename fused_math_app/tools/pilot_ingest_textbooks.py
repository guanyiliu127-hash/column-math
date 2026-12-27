# -*- coding: utf-8 -*-
"""Curated textbook exercises visually extracted from ECNU MA 5th ed. Ch02 & Wang AA 5th ed. Ch04.
Produces: study_derivatives/v3_redesign/pilot_new_exercises.json
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"c:\Users\Administor\Desktop\考研数学")
OUT_DIR = ROOT / "study_derivatives" / "v3_redesign"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_ma(
    eid: str, sec_id: str, sec_title: str, code: str, title: str, origin: str,
    primary: str, secondary: str, hint: str
) -> dict:
    return {
        "id": eid,
        "subject": "math_analysis",
        "category": "problem",
        "bucket": "supp_p",
        "sourceGroups": ["ecnu"],
        "sourceLabel": "华东师大第5版 · 上册",
        "code": code,
        "type": "习题",
        "typeGroup": "习题",
        "title": title,
        "difficulty": "基础",
        "origin": origin,
        "tags": [],
        "chapterSlug": "ch02_数列极限",
        "chapterNumber": 2,
        "chapterTitle": "第二章 数列极限",
        "volGroup": "上册",
        "sectionId": sec_id,
        "sectionTitle": sec_title,
        "order": 900,
        "knowledgeTier": "problem",
        "primary": primary,
        "secondary": secondary,
        "hint": hint,
        "solution_provenance": "standard_derived",
    }


def make_aa(
    eid: str, sec_id: str, sec_title: str, code: str, title: str, origin: str,
    primary: str, secondary: str, hint: str
) -> dict:
    return {
        "id": eid,
        "subject": "advanced_algebra",
        "category": "problem",
        "bucket": "supp_p",
        "sourceGroups": ["wang"],
        "sourceLabel": "王高代第5版原书",
        "code": code,
        "type": "习题",
        "typeGroup": "习题",
        "title": title,
        "difficulty": "基础",
        "origin": origin,
        "tags": [],
        "chapterSlug": "ch04_矩阵",
        "chapterNumber": 4,
        "chapterTitle": "第四章 矩阵",
        "volGroup": "第1–5章",
        "sectionId": sec_id,
        "sectionTitle": sec_title,
        "order": 900,
        "knowledgeTier": "problem",
        "primary": primary,
        "secondary": secondary,
        "hint": hint,
        "solution_provenance": "standard_derived",
    }


ECNU_CH02 = [
    # §2.1 习题 2.1 (PDF p.36-37)
    make_ma(
        "ECNU-P-2.1-Q2", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 2",
        "华师大 习题 2.1 · 题 2", "华东师大上册 习题 2.1 题 2（书 p.26，PDF p.37）",
        r"按 $\varepsilon$-$N$ 定义证明：(1) $\lim_{n\to\infty}\frac{n}{n+1}=1$；(2) $\lim_{n\to\infty}\frac{3n^2+n}{2n^2-1}=\frac{3}{2}$；(3) $\lim_{n\to\infty}\frac{n!}{n^n}=0$；(4) $\lim_{n\to\infty}\sin\frac{\pi}{n}=0$；(5) $\lim_{n\to\infty}\frac{n}{a^n}=0\;(a>1)$。",
        r"**标准推导解析.** 对任意 $\varepsilon>0$：" "\n"
        r"(1) $\left|\frac{n}{n+1}-1\right|=\frac{1}{n+1}<\frac{1}{n}$，取 $N=\left[\frac{1}{\varepsilon}\right]$，则 $n>N$ 时成立。" "\n"
        r"(2) $\left|\frac{3n^2+n}{2n^2-1}-\frac{3}{2}\right|=\frac{2n+3}{2(2n^2-1)}\le\frac{5n}{2n^2}=\frac{5}{2n}\;(n\ge 1)$，取 $N=\left[\frac{5}{2\varepsilon}\right]$。" "\n"
        r"(3) $0<\frac{n!}{n^n}=\frac{1}{n}\cdot\frac{2}{n}\cdots\frac{n}{n}\le\frac{1}{n}$，取 $N=\left[\frac{1}{\varepsilon}\right]$。" "\n"
        r"(4) $|\sin\frac{\pi}{n}|\le\frac{\pi}{n}$，取 $N=\left[\frac{\pi}{\varepsilon}\right]$。" "\n"
        r"(5) 令 $a=1+h\;(h>0)$，当 $n\ge 2$ 时由二项式展开 $a^n=(1+h)^n>\frac{n(n-1)}{2}h^2$，故 $0<\frac{n}{a^n}<\frac{2}{(n-1)h^2}$，取 $N=\max\left\{2,\left[\frac{2}{h^2\varepsilon}\right]+1\right\}$ 即可。",
        r"核心是先适度放大 $|a_n-a|\le \frac{C}{n}$ 再反解 $N$；第 (5) 题将 $a=1+h$ 用二项式展开保留二次项。"
    ),
    make_ma(
        "ECNU-P-2.1-Q4", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 4",
        "华师大 习题 2.1 · 题 4", "华东师大上册 习题 2.1 题 4（书 p.26，PDF p.37）",
        r"证明：若 $\lim_{n\to\infty}a_n=a$，则对任一正整数 $k$，有 $\lim_{n\to\infty}a_{n+k}=a$。",
        r"**标准推导解析.** 任给 $\varepsilon>0$，由 $\lim_{n\to\infty}a_n=a$，存在正整数 $N$，当 $m>N$ 时 $|a_m-a|<\varepsilon$。对任意 $n>N$，因 $n+k>n>N$，故 $|a_{n+k}-a|<\varepsilon$，即 $\lim_{n\to\infty}a_{n+k}=a$。",
        r"直接沿用原数列的 $N(\varepsilon)$，因为 $n>N$ 自动保证 $n+k>N$。"
    ),
    make_ma(
        "ECNU-P-2.1-Q5", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 5",
        "华师大 习题 2.1 · 题 5", "华东师大上册 习题 2.1 题 5（书 p.26，PDF p.37）",
        r"试用邻域定义（定义 $1'$）证明：(1) 数列 $\left\{\frac{1}{n}\right\}$ 不以 $1$ 为极限；(2) 数列 $\left\{n^{(-1)^n}\right\}$ 发散。",
        r"**标准推导解析.** (1) 取 $\varepsilon_0=\frac{1}{2}$，则 $U(1;\frac{1}{2})=(\frac{1}{2},\frac{3}{2})$。对一切 $n\ge 2$，$\frac{1}{n}\le\frac{1}{2}\notin U(1;\frac{1}{2})$，即落在邻域外的项有无穷多个，故 $\lim_{n\to\infty}\frac{1}{n}\neq 1$。" "\n"
        r"(2) 对任意 $a\in\mathbb{R}$，取 $\varepsilon_0=1$。对所有满足 $2k>|a|+1$ 的偶数下标 $n=2k$，有 $n^{(-1)^n}=2k>|a|+1$，故有无穷多项落在 $U(a;1)$ 之外，数列发散。",
        r"要证不以 $a$ 为极限，只需找到某个固定 $\varepsilon_0>0$ 使邻域 $U(a;\varepsilon_0)$ 外有无穷多项。"
    ),
    make_ma(
        "ECNU-P-2.1-Q7", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 7",
        "华师大 习题 2.1 · 题 7", "华东师大上册 习题 2.1 题 7（书 p.26，PDF p.37）",
        r"在下列数列中哪些数列是有界数列、无界数列以及无穷大数列：(1) $\{[1+(-1)^n]\sqrt{n}\}$；(2) $\{\sin n\}$；(3) $\left\{\frac{n^2}{n-\sqrt{5}}\right\}$；(4) $\{2^{(-1)^n n}\}$。",
        r"**标准推导解析.** (1) 偶数项为 $2\sqrt{2k}\to+\infty$ 故无界，但奇数项恒为 $0$，因此**无界但非无穷大**。" "\n"
        r"(2) $|\sin n|\le 1$，为**有界数列**。" "\n"
        r"(3) 当 $n\ge 3$ 时 $\frac{n^2}{n-\sqrt{5}}>n$，对任意 $M>0$ 取 $N=\max\{3,[M]\}$ 即得 $|a_n|>M$，故为**无穷大数列（亦无界）**。" "\n"
        r"(4) 偶数项 $2^{2k}\to+\infty$ 而奇数项 $2^{-(2k-1)}\to 0$，故**无界但非无穷大**。",
        r"区分“无界”（只需有子列趋于无穷）与“无穷大”（要求充分大的所有项绝对值皆超过任意 $M$）。"
    ),
    make_ma(
        "ECNU-P-2.1-Q8", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 8",
        "华师大 习题 2.1 · 题 8", "华东师大上册 习题 2.1 题 8（书 p.26，PDF p.37）",
        r"证明：若 $\lim_{n\to\infty}a_n=a$，则 $\lim_{n\to\infty}|a_n|=|a|$。当且仅当 $a$ 为何值时反之也成立？",
        r"**标准推导解析.** 由三角不等式 $||a_n|-|a||\le |a_n-a|$，立得 $a_n\to a \implies |a_n|\to|a|$。反之当且仅当 $a=0$ 时成立：若 $|a_n|\to 0$，则 $|a_n-0|=|a_n|\to 0$，故 $a_n\to 0$；若 $a\neq 0$，取 $a_n=(-1)^n a$，则 $|a_n|=|a|\to|a|$ 但 $\{a_n\}$ 发散。",
        r"利用反向三角不等式 $||a_n|-|a||\le|a_n-a|$；逆命题反例考虑交错符号 $(-1)^n a$。"
    ),
    make_ma(
        "ECNU-P-2.1-Q9", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 9",
        "华师大 习题 2.1 · 题 9", "华东师大上册 习题 2.1 题 9（书 p.26，PDF p.37）",
        r"按 $\varepsilon$-$N$ 定义证明：(1) $\lim_{n\to\infty}(\sqrt{n+1}-\sqrt{n})=0$；(2) $\lim_{n\to\infty}\frac{1+2+\cdots+n}{n^3}=0$；(3) $\lim_{n\to\infty}a_n=1$，其中 $n$ 为偶数时 $a_n=\frac{n-1}{n}$，$n$ 为奇数时 $a_n=\frac{\sqrt{n^2+n}}{n}$。",
        r"**标准推导解析.** 任给 $\varepsilon>0$：" "\n"
        r"(1) $|\sqrt{n+1}-\sqrt{n}|=\frac{1}{\sqrt{n+1}+\sqrt{n}}<\frac{1}{2\sqrt{n}}$，取 $N=\left[\frac{1}{4\varepsilon^2}\right]$。" "\n"
        r"(2) $\frac{1+2+\cdots+n}{n^3}=\frac{n(n+1)}{2n^3}=\frac{1}{2n}+\frac{1}{2n^2}\le\frac{1}{n}$，取 $N=\left[\frac{1}{\varepsilon}\right]$。" "\n"
        r"(3) $n$ 偶时 $|a_n-1|=\frac{1}{n}$；$n$ 奇时 $|a_n-1|=\frac{\sqrt{n^2+n}-n}{n}=\frac{1}{\sqrt{n^2+n}+n}<\frac{1}{2n}<\frac{1}{n}$。故统一有 $|a_n-1|\le\frac{1}{n}$，取 $N=\left[\frac{1}{\varepsilon}\right]$ 即对一切 $n>N$ 成立。",
        r"根式差先分子有理化；分段数列对奇偶两支分别估计后取统一上界。"
    ),
    make_ma(
        "ECNU-P-2.1-Q10", "2.1", "§1 数列极限概念", "华师大 习题 2.1 · 题 10",
        "华师大 习题 2.1 · 题 10", "华东师大上册 习题 2.1 题 10（书 p.26，PDF p.37）",
        r"设 $a_n\neq 0$。证明：$\lim_{n\to\infty}a_n=0$ 的充要条件是 $\lim_{n\to\infty}\frac{1}{a_n}=\infty$。",
        r"**标准推导解析.** （必要性）任给 $M>0$，取 $\varepsilon=\frac{1}{M}>0$，因 $a_n\to 0$，存在 $N$ 使 $n>N$ 时 $0<|a_n|<\frac{1}{M}$，即 $\left|\frac{1}{a_n}\right|>M$，故 $\frac{1}{a_n}\to\infty$。" "\n"
        r"（充分性）任给 $\varepsilon>0$，取 $M=\frac{1}{\varepsilon}>0$，存在 $N$ 使 $n>N$ 时 $\left|\frac{1}{a_n}\right|>\frac{1}{\varepsilon}$，即 $|a_n|<\varepsilon$，故 $a_n\to 0$。",
        r"在定义中令 $\varepsilon$ 与 $1/M$ 互为倒数即可实现双向互推。"
    ),

    # §2.2 习题 2.2 (PDF p.42-43)
    make_ma(
        "ECNU-P-2.2-Q2", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 2",
        "华师大 习题 2.2 · 题 2", "华东师大上册 习题 2.2 题 2（书 p.32，PDF p.43）",
        r"设 $\lim_{n\to\infty}a_n=a,\;\lim_{n\to\infty}b_n=b$，且 $a<b$。证明：存在正数 $N$，使得当 $n>N$ 时，有 $a_n<b_n$。",
        r"**标准推导解析.** 令 $\varepsilon=\frac{b-a}{2}>0$，由极限定义存在 $N_1, N_2$ 使 $n>N_1$ 时 $a_n<a+\varepsilon=\frac{a+b}{2}$，$n>N_2$ 时 $b_n>b-\varepsilon=\frac{a+b}{2}$。取 $N=\max\{N_1,N_2\}$，则 $n>N$ 时 $a_n<\frac{a+b}{2}<b_n$。",
        r"取中间值 $\frac{a+b}{2}$ 作隔离带（令 $\varepsilon=\frac{b-a}{2}$），或直接对 $b_n-a_n\to b-a>0$ 用保号性。"
    ),
    make_ma(
        "ECNU-P-2.2-Q3", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 3",
        "华师大 习题 2.2 · 题 3", "华东师大上册 习题 2.2 题 3（书 p.32，PDF p.43）",
        r"设 $\{a_n\}$ 为无穷小数列，$\{b_n\}$ 为有界数列，证明：$\{a_n b_n\}$ 为无穷小数列。",
        r"**标准推导解析.** 由 $\{b_n\}$ 有界，存在 $M>0$ 使对一切 $n$ 有 $|b_n|\le M$。任给 $\varepsilon>0$，由 $a_n\to 0$，存在 $N$ 使 $n>N$ 时 $|a_n|<\frac{\varepsilon}{M}$，从而 $|a_n b_n|\le M|a_n|<\varepsilon$，故 $\lim_{n\to\infty}a_n b_n=0$。",
        r"用有界常数 $M$ 控住 $|b_n|$，再将无穷小定义中的精度设为 $\varepsilon/M$。"
    ),
    make_ma(
        "ECNU-P-2.2-Q4", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 4",
        "华师大 习题 2.2 · 题 4", "华东师大上册 习题 2.2 题 4（书 p.32，PDF p.43）",
        r"求下列极限：(1) $\lim_{n\to\infty}\left(\frac{1}{1\cdot 2}+\frac{1}{2\cdot 3}+\cdots+\frac{1}{n(n+1)}\right)$；(2) $\lim_{n\to\infty}(\sqrt{2}\sqrt[4]{2}\sqrt[8]{2}\cdots\sqrt[2^n]{2})$；(3) $\lim_{n\to\infty}\left(\frac{1}{2}+\frac{3}{2^2}+\cdots+\frac{2n-1}{2^n}\right)$；(4) $\lim_{n\to\infty}\sqrt[n]{1-\frac{1}{n}}$；(5) $\lim_{n\to\infty}\left(\frac{1}{n^2}+\frac{1}{(n+1)^2}+\cdots+\frac{1}{(2n)^2}\right)$；(6) $\lim_{n\to\infty}\left(\frac{1}{\sqrt{n^2+1}}+\frac{1}{\sqrt{n^2+2}}+\cdots+\frac{1}{\sqrt{n^2+n}}\right)$。",
        r"**标准推导解析.** (1) 裂项得 $1-\frac{1}{n+1}\to 1$。" "\n"
        r"(2) 指数求和为 $\sum_{k=1}^n 2^{-k}=1-2^{-n}\to 1$，故极限为 $2^1=2$。" "\n"
        r"(3) 记 $S_n=\sum_{k=1}^n\frac{2k-1}{2^k}$，错位相减 $\frac{1}{2}S_n=\frac{1}{2}+\sum_{k=2}^n\frac{2}{2^k}-\frac{2n-1}{2^{n+1}}=\frac{3}{2}-\frac{2n+3}{2^{n+1}}$，故 $S_n\to 3$。" "\n"
        r"(4) 当 $n\ge 2$ 时 $\frac{1}{2}\le 1-\frac{1}{n}<1$，开 $n$ 次方夹逼于 $2^{-1/n}\to 1$ 与 $1$ 之间，极限为 $1$。" "\n"
        r"(5) $0<\sum_{k=n}^{2n}\frac{1}{k^2}\le \frac{n+1}{n^2}\to 0$，极限为 $0$。" "\n"
        r"(6) $\frac{n}{\sqrt{n^2+n}}\le a_n\le \frac{n}{\sqrt{n^2+1}}$，两端均趋于 $1$，由迫敛性极限为 $1$。",
        r"(1)–(3) 先封闭求和（裂项、等比、错位相减），(4)–(6) 用迫敛性上下放缩夹逼。"
    ),
    make_ma(
        "ECNU-P-2.2-Q5", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 5",
        "华师大 习题 2.2 · 题 5", "华东师大上册 习题 2.2 题 5（书 p.32，PDF p.43）",
        r"设 $\{a_n\}$ 与 $\{b_n\}$ 中一个是收敛数列，另一个是发散数列。证明 $\{a_n\pm b_n\}$ 是发散数列。又问 $\{a_n b_n\}$ 和 $\left\{\frac{a_n}{b_n}\right\}\;(b_n\neq 0)$ 是否必为发散数列？",
        r"**标准推导解析.** 不妨设 $\{a_n\}$ 收敛、$\{b_n\}$ 发散。若 $c_n=a_n\pm b_n$ 收敛，则 $b_n=\pm(c_n-a_n)$ 作为两收敛数列之差必收敛，矛盾，故 $\{a_n\pm b_n\}$ 发散。" "\n"
        r"乘积与商未必发散：取 $a_n=0, b_n=(-1)^n$（或 $a_n=\frac{1}{n}, b_n=(-1)^n$），则 $a_n b_n\to 0$ 收敛；取 $a_n=\frac{1}{n}, b_n=n$，则 $\frac{a_n}{b_n}=\frac{1}{n^2}\to 0$ 收敛。",
        r"加减用反证法借四则运算闭合性导出矛盾；乘除考虑收敛数列趋于 $0$ 时的“吸收”反例。"
    ),
    make_ma(
        "ECNU-P-2.2-Q7", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 7",
        "华师大 习题 2.2 · 题 7", "华东师大上册 习题 2.2 题 7（书 p.32，PDF p.43）",
        r"判断以下结论是否成立（若成立，说明理由；若不成立，举出反例）：(1) 若 $\{a_{2k-1}\}$ 和 $\{a_{2k}\}$ 都收敛，则 $\{a_n\}$ 收敛；(2) 若 $\{a_{3k-2}\},\{a_{3k-1}\}$ 和 $\{a_{3k}\}$ 都收敛，且有相同极限，则 $\{a_n\}$ 收敛。",
        r"**标准推导解析.** (1) 不成立。反例 $a_n=(-1)^n$，奇偶子列分别收敛于 $-1$ 和 $1$，但原数列发散。" "\n"
        r"(2) 成立。设三子列共同极限为 $a$，任给 $\varepsilon>0$，存在 $K_1,K_2,K_3$ 分别控制三支与 $a$ 之差小于 $\varepsilon$。取 $N=3\max\{K_1,K_2,K_3\}$，则对任意 $n>N$，按 $n\bmod 3$ 落入对应子列且下标 $k>\max\{K_i\}$，必有 $|a_n-a|<\varepsilon$。",
        r"有限个覆盖全部正整数下标的子列若收敛于**同一**极限，取各子列 $N$ 的最大值即可合成原数列收敛。"
    ),
    make_ma(
        "ECNU-P-2.2-Q8", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 8",
        "华师大 习题 2.2 · 题 8", "华东师大上册 习题 2.2 题 8（书 p.32，PDF p.43）",
        r"求下列极限：(1) $\lim_{n\to\infty}\frac{1}{2}\cdot\frac{3}{4}\cdots\frac{2n-1}{2n}$；(2) $\lim_{n\to\infty}\frac{\sum_{p=1}^n p!}{n!}$；(3) $\lim_{n\to\infty}[(n+1)^\alpha-n^\alpha]\;(0<\alpha<1)$；(4) $\lim_{n\to\infty}(1+\alpha)(1+\alpha^2)\cdots(1+\alpha^{2^n})\;(|\alpha|<1)$。",
        r"**标准推导解析.** (1) 记 $x_n=\frac{1\cdot 3\cdots(2n-1)}{2\cdot 4\cdots 2n}$，由 $\frac{2k-1}{2k}<\frac{2k}{2k+1}$ 得 $x_n^2<\frac{1}{2n+1}$，故 $0<x_n<\frac{1}{\sqrt{2n+1}}\to 0$。" "\n"
        r"(2) $1<\frac{\sum_{p=1}^n p!}{n!}=1+\frac{1}{n}+\frac{\sum_{p=1}^{n-2}p!}{n!}\le 1+\frac{1}{n}+\frac{(n-2)(n-2)!}{n!}<1+\frac{2}{n}\to 1$。" "\n"
        r"(3) $0<(n+1)^\alpha-n^\alpha=n^\alpha\left[(1+\frac{1}{n})^\alpha-1\right]<n^\alpha\cdot\frac{\alpha}{n}=\alpha n^{\alpha-1}\to 0$（用了 Bernoulli 不等式 $(1+x)^\alpha<1+\alpha x$）。" "\n"
        r"(4) 分子分母同乘 $(1-\alpha)$ 连锁平方差化简为 $\frac{1-\alpha^{2^{n+1}}}{1-\alpha}\to\frac{1}{1-\alpha}$。",
        r"(1) 平方交错放缩；(2) 分离出最大项 $n!$ 与次大项 $(n-1)!$；(3) 提 $n^\alpha$ 后用 Bernoulli 放缩；(4) 乘 $(1-\alpha)$ 连锁相消。"
    ),
    make_ma(
        "ECNU-P-2.2-Q9", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 9",
        "华师大 习题 2.2 · 题 9", "华东师大上册 习题 2.2 题 9（书 p.32，PDF p.43）",
        r"设 $a_1,a_2,\dots,a_m$ 为 $m$ 个正数，证明：$\lim_{n\to\infty}\sqrt[n]{a_1^n+a_2^n+\cdots+a_m^n}=\max\{a_1,a_2,\dots,a_m\}$。",
        r"**标准推导解析.** 记 $M=\max\{a_1,\dots,a_m\}>0$，则 $M^n\le a_1^n+\cdots+a_m^n\le m M^n$。两端开 $n$ 次方得 $M\le\sqrt[n]{\sum_{k=1}^m a_k^n}\le M\sqrt[n]{m}$。因 $\lim_{n\to\infty}\sqrt[n]{m}=1$，由迫敛性得极限为 $M$。",
        r"抓住最大项 $M$，将和式夹在 $M^n$ 与 $m M^n$ 之间开 $n$ 次方。"
    ),
    make_ma(
        "ECNU-P-2.2-Q10", "2.2", "§2 收敛数列的性质", "华师大 习题 2.2 · 题 10",
        "华师大 习题 2.2 · 题 10", "华东师大上册 习题 2.2 题 10（书 p.32，PDF p.43）",
        r"设 $\lim_{n\to\infty}a_n=a$。证明：(1) $\lim_{n\to\infty}\frac{[n a_n]}{n}=a$；(2) 若 $a>0, a_n>0$，则 $\lim_{n\to\infty}\sqrt[n]{a_n}=1$。",
        r"**标准推导解析.** (1) 由取整不等式 $na_n-1<[na_n]\le na_n$，同除以 $n$ 得 $a_n-\frac{1}{n}<\frac{[na_n]}{n}\le a_n$，两端均趋于 $a$，由迫敛性得证。" "\n"
        r"(2) 由保号性，存在 $N$ 使 $n>N$ 时 $\frac{a}{2}<a_n<\frac{3a}{2}$，开 $n$ 次方得 $\sqrt[n]{\frac{a}{2}}<\sqrt[n]{a_n}<\sqrt[n]{\frac{3a}{2}}$，两端均趋于 $1$，由迫敛性得 $\sqrt[n]{a_n}\to 1$。",
        r"(1) 利用 $x-1<[x]\le x$ 夹逼；(2) 先用保号性将 $a_n$ 夹在两正常数之间再开 $n$ 次方。"
    ),

    # §2.3 习题 2.3 (PDF p.48-49)
    make_ma(
        "ECNU-P-2.3-Q3", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 3",
        "华师大 习题 2.3 · 题 3", "华东师大上册 习题 2.3 题 3（书 p.38，PDF p.49）",
        r"证明下列数列极限存在并求其值：(1) $a_1=\sqrt{2},\;a_{n+1}=\sqrt{2a_n}$；(2) $a_1=\sqrt{c}\;(c>0),\;a_{n+1}=\sqrt{c+a_n}$；(3) $a_n=\frac{c^n}{n!}\;(c>0)$。",
        r"**标准推导解析.** (1) 归纳易证 $0<a_n<2$ 且 $\frac{a_{n+1}}{a_n}=\sqrt{\frac{2}{a_n}}>1$，故单增有上界，极限 $a>0$ 满足 $a=\sqrt{2a}\Rightarrow a=2$。" "\n"
        r"(2) $a_2=\sqrt{c+\sqrt{c}}>a_1$，归纳得单增；取 $M=1+\sqrt{c}$，易验 $a_1<M$ 且若 $a_n<M$ 则 $a_{n+1}<\sqrt{c+1+\sqrt{c}}<1+\sqrt{c}=M$，故有上界，极限 $a>0$ 满足 $a^2-a-c=0\Rightarrow a=\frac{1+\sqrt{1+4c}}{2}$。" "\n"
        r"(3) 当 $n>[c]$ 时 $\frac{a_{n+1}}{a_n}=\frac{c}{n+1}<1$，故 $\{a_n\}$ 最终单减且有下界 $0$，极限 $a\ge 0$。对 $a_{n+1}=\frac{c}{n+1}a_n$ 两边取极限得 $a=0\cdot a=0$。",
        r"均用单调有界原理先证收敛，再对递推关系两边取极限解方程。"
    ),
    make_ma(
        "ECNU-P-2.3-Q5", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 5",
        "华师大 习题 2.3 · 题 5", "华东师大上册 习题 2.3 题 5（书 p.38，PDF p.49）",
        r"应用柯西收敛准则，证明以下数列 $\{a_n\}$ 收敛：(1) $a_n=\frac{\sin 1}{2}+\frac{\sin 2}{2^2}+\cdots+\frac{\sin n}{2^n}$；(2) $a_n=1+\frac{1}{2^2}+\frac{1}{3^2}+\cdots+\frac{1}{n^2}$。",
        r"**标准推导解析.** 对任意 $m>n\ge 1$：" "\n"
        r"(1) $|a_m-a_n|=\left|\sum_{k=n+1}^m\frac{\sin k}{2^k}\right|\le\sum_{k=n+1}^m\frac{1}{2^k}<\frac{1}{2^n}$。任给 $\varepsilon>0$，取 $N$ 使 $2^{-N}<\varepsilon$，即满足柯西条件。" "\n"
        r"(2) $|a_m-a_n|=\sum_{k=n+1}^m\frac{1}{k^2}<\sum_{k=n+1}^m\frac{1}{(k-1)k}=\frac{1}{n}-\frac{1}{m}<\frac{1}{n}$。取 $N=\left[\frac{1}{\varepsilon}\right]$ 即满足柯西条件。",
        r"估计 $|a_m-a_n|$：(1) 用 $|\sin k|\le 1$ 化成等比级数余项；(2) 用 $\frac{1}{k^2}<\frac{1}{(k-1)k}$ 裂项消去。"
    ),
    make_ma(
        "ECNU-P-2.3-Q6", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 6",
        "华师大 习题 2.3 · 题 6", "华东师大上册 习题 2.3 题 6（书 p.38，PDF p.49）",
        r"证明：若单调数列 $\{a_n\}$ 含有一个收敛子列，则 $\{a_n\}$ 收敛。",
        r"**标准推导解析.** 不妨设 $\{a_n\}$ 单调递增，其子列 $\{a_{n_k}\}$ 收敛于 $a$。对任意 $n\in\mathbb{N}_+$，因 $n_k\to\infty$，存在 $k$ 使 $n_k\ge n$，由单调性 $a_n\le a_{n_k}\le a$（递增数列不超过其子列极限），故 $\{a_n\}$ 有上界；由单调有界原理 $\{a_n\}$ 收敛（且极限必为 $a$）。",
        r"利用单调性把任意项 $a_n$ 夹在某子列项 $a_{n_k}$ 之前，由收敛子列有界推出原数列有界。"
    ),
    make_ma(
        "ECNU-P-2.3-Q7", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 7",
        "华师大 习题 2.3 · 题 7", "华东师大上册 习题 2.3 题 7（书 p.38，PDF p.49）",
        r"证明：若 $a_n>0$，且 $\lim_{n\to\infty}\frac{a_n}{a_{n+1}}=l>1$，则 $\lim_{n\to\infty}a_n=0$。",
        r"**标准推导解析.** 取 $r\in(1,l)$（如 $r=\frac{1+l}{2}$），由极限保号性存在 $N$ 使 $n\ge N$ 时 $\frac{a_n}{a_{n+1}}>r$，即 $a_{n+1}<\frac{1}{r}a_n$。递推得 $0<a_n<\frac{a_N}{r^{n-N}}\;(n>N)$。因 $r>1$ 故 $r^{-(n-N)}\to 0$，由迫敛性得 $a_n\to 0$。",
        r"在 $1$ 与 $l$ 之间插入常数 $r$，用极限保号性建立几何衰减不等式 $a_{n+1}<a_n/r$。"
    ),
    make_ma(
        "ECNU-P-2.3-Q8", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 8",
        "华师大 习题 2.3 · 题 8", "华东师大上册 习题 2.3 题 8（书 p.38，PDF p.49）",
        r"证明：若 $\{a_n\}$ 为递增（递减）有界数列，则 $\lim_{n\to\infty}a_n=\sup\{a_n\}$（$\inf\{a_n\}$）。又问逆命题成立否？",
        r"**标准推导解析.** 设 $\{a_n\}$ 递增有界，记 $S=\sup\{a_n\}$。任给 $\varepsilon>0$，由上确界定义存在 $N$ 使 $a_N>S-\varepsilon$。由递增性，对一切 $n>N$ 有 $S-\varepsilon<a_N\le a_n\le S<S+\varepsilon$，即 $|a_n-S|<\varepsilon$，故 $\lim a_n=S$（递减同理）。" "\n"
        r"逆命题不成立：取 $a_1=1, a_n=1-\frac{1}{n}\;(n\ge 2)$，则 $\lim a_n=1=\sup\{a_n\}$，但 $a_1=1>a_2=\frac{1}{2}$，数列不递增。",
        r"正向直接用确界的 $\varepsilon$-刻画与单调性；逆命题只需在收敛递增数列首项放一个等于极限的值即可破环单调性。"
    ),
    make_ma(
        "ECNU-P-2.3-Q10", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 10",
        "华师大 习题 2.3 · 题 10", "华东师大上册 习题 2.3 题 10（书 p.38，PDF p.49）",
        r"证明：$\left|e-\left(1+\frac{1}{n}\right)^n\right|<\frac{3}{n}$。（提示：可结合 $\left\{\left(1+\frac{1}{n}\right)^{n+1}\right\}$ 递减且收敛于 $e$。）",
        r"**标准推导解析.** 已知 $\left(1+\frac{1}{n}\right)^n$ 严格递增趋于 $e$，$\left(1+\frac{1}{n}\right)^{n+1}$ 严格递减趋于 $e$，故 $\left(1+\frac{1}{n}\right)^n<e<\left(1+\frac{1}{n}\right)^{n+1}$。于是" "\n"
        r"$$0<e-\left(1+\frac{1}{n}\right)^n<\left(1+\frac{1}{n}\right)^{n+1}-\left(1+\frac{1}{n}\right)^n=\frac{1}{n}\left(1+\frac{1}{n}\right)^n<\frac{e}{n}<\frac{3}{n}.$$",
        r"把 $e$ 夹在 $(1+\frac{1}{n})^n$ 与 $(1+\frac{1}{n})^{n+1}$ 之间，两者之差恰为 $\frac{1}{n}(1+\frac{1}{n})^n$。"
    ),
    make_ma(
        "ECNU-P-2.3-Q11", "2.3", "§3 数列极限存在的条件", "华师大 习题 2.3 · 题 11",
        "华师大 习题 2.3 · 题 11", "华东师大上册 习题 2.3 题 11（书 p.38，PDF p.49）",
        r"给定两正数 $a_1>b_1>0$，递推定义 $a_{n+1}=\frac{a_n+b_n}{2},\;b_{n+1}=\sqrt{a_n b_n}\;(n=1,2,\dots)$。证明：$\lim_{n\to\infty}a_n$ 与 $\lim_{n\to\infty}b_n$ 皆存在且相等。",
        r"**标准推导解析.** 由算术-几何平均不等式，归纳可知 $b_n<b_{n+1}<a_{n+1}<a_n$（因 $a_{n+1}-b_{n+1}=\frac{(\sqrt{a_n}-\sqrt{b_n})^2}{2}>0$，且 $b_{n+1}=\sqrt{a_n b_n}>b_n,\;a_{n+1}=\frac{a_n+b_n}{2}<a_n$）。故 $\{a_n\}$ 单减有下界 $b_1$，$\{b_n\}$ 单增有上界 $a_1$，设极限分别为 $A, B$。对 $a_{n+1}=\frac{a_n+b_n}{2}$ 两边取极限得 $A=\frac{A+B}{2}\Rightarrow A=B$。",
        r"用 AM-GM 建立嵌套单调链 $b_1<b_n<b_{n+1}<a_{n+1}<a_n<a_1$，再对算术平均递推式取极限。"
    ),

    # 第二章总练习题 (PDF p.50-51)
    make_ma(
        "ECNU-P-2.T-Q5", "2.3", "§3 数列极限存在的条件", "华师大 Ch02 总练习题 · 题 5",
        "华师大 Ch02 总练习题 · 题 5", "华东师大上册 第二章总练习题 题 5（书 p.39，PDF p.50）",
        r"证明：若 $\{a_n\}$ 为递增数列，$\{b_n\}$ 为递减数列，且 $\lim_{n\to\infty}(a_n-b_n)=0$，则 $\lim_{n\to\infty}a_n$ 与 $\lim_{n\to\infty}b_n$ 都存在且相等。",
        r"**标准推导解析.** 易知 $b_n-a_n$ 递减且趋于 $0$，故对一切 $n$ 有 $b_n-a_n\ge 0$，即 $a_1\le a_n\le b_n\le b_1$。由此 $\{a_n\}$ 递增有上界 $b_1$，$\{b_n\}$ 递减有下界 $a_1$，两者均收敛；再由 $a_n-b_n\to 0$ 得 $\lim a_n=\lim b_n$。",
        r"先观察 $b_n-a_n$ 的单调性与极限 $0$ 推出 $a_n\le b_n$，从而互为上下界。"
    ),
    make_ma(
        "ECNU-P-2.T-Q6", "2.3", "§3 数列极限存在的条件", "华师大 Ch02 总练习题 · 题 6",
        "华师大 Ch02 总练习题 · 题 6", "华东师大上册 第二章总练习题 题 6（书 p.39，PDF p.50）",
        r"设数列 $\{a_n\}$ 满足：存在正数 $M$，对一切 $n$ 有 $A_n=|a_2-a_1|+|a_3-a_2|+\cdots+|a_n-a_{n-1}|\le M$。证明：数列 $\{a_n\}$ 与 $\{A_n\}$ 都收敛。",
        r"**标准推导解析.** $\{A_n\}$ 非负递增且有上界 $M$，由单调有界原理 $\{A_n\}$ 收敛，故 $\{A_n\}$ 为 Cauchy 列。对任意 $m>n\ge 1$，由三角不等式 $|a_m-a_n|\le\sum_{k=n+1}^m|a_k-a_{k-1}|=A_m-A_n$。故 $\{a_n\}$ 也满足 Cauchy 条件，从而收敛。",
        r"先证 $\{A_n\}$ 单调有界收敛（从而为 Cauchy 列），再用三角不等式 $|a_m-a_n|\le A_m-A_n$ 推出 $\{a_n\}$ 为 Cauchy 列。"
    ),
    make_ma(
        "ECNU-P-2.T-Q7", "2.3", "§3 数列极限存在的条件", "华师大 Ch02 总练习题 · 题 7",
        "华师大 Ch02 总练习题 · 题 7", "华东师大上册 第二章总练习题 题 7（书 p.39，PDF p.50）",
        r"设 $a>0,\;\sigma>0,\;a_1=\frac{1}{2}\left(a+\frac{\sigma}{a}\right),\;a_{n+1}=\frac{1}{2}\left(a_n+\frac{\sigma}{a_n}\right)\;(n=1,2,\dots)$。证明：数列 $\{a_n\}$ 收敛，且其极限为 $\sqrt{\sigma}$。",
        r"**标准推导解析.** 由 AM-GM 不等式，对一切 $n\ge 1$ 有 $a_n\ge\sqrt{\sigma}>0$。进而 $a_{n+1}-a_n=\frac{\sigma-a_n^2}{2a_n}\le 0$，故 $\{a_n\}$ 单调递减且有下界 $\sqrt{\sigma}$，极限 $L\ge\sqrt{\sigma}$ 存在。递推式取极限得 $L=\frac{1}{2}(L+\frac{\sigma}{L})\Rightarrow L^2=\sigma\Rightarrow L=\sqrt{\sigma}$。",
        r"用 AM-GM 一步锁定下界 $a_n\ge\sqrt{\sigma}$，随即推出 $a_{n+1}-a_n\le 0$ 单减。"
    ),
    make_ma(
        "ECNU-P-2.T-Q8", "2.3", "§3 数列极限存在的条件", "华师大 Ch02 总练习题 · 题 8",
        "华师大 Ch02 总练习题 · 题 8", "华东师大上册 第二章总练习题 题 8（书 p.39，PDF p.50）",
        r"设 $a_1>b_1>0$，记 $a_n=\frac{a_{n-1}+b_{n-1}}{2},\;b_n=\frac{2a_{n-1}b_{n-1}}{a_{n-1}+b_{n-1}}\;(n=2,3,\dots)$。证明：数列 $\{a_n\}$ 与 $\{b_n\}$ 的极限都存在且等于 $\sqrt{a_1 b_1}$。",
        r"**标准推导解析.** 直接相乘得不变量 $a_n b_n = a_{n-1}b_{n-1} = \cdots = a_1 b_1$。由算术-调和平均不等式及归纳法易知 $b_1<b_{n-1}<b_n<a_n<a_{n-1}<a_1$，故 $\{a_n\}$ 单减有下界、$\{b_n\}$ 单增有上界，设极限为 $A, B>0$。由 $A=\frac{A+B}{2}$ 得 $A=B$，再由 $AB=a_1 b_1$ 得 $A=B=\sqrt{a_1 b_1}$。",
        r"先发现守恒不变量 $a_n b_n \equiv a_1 b_1$，再结合算术-调和平均的单调嵌套关系定极限。"
    ),
    make_ma(
        "ECNU-P-2.T-Q9", "2.3", "§3 数列极限存在的条件", "华师大 Ch02 总练习题 · 题 9",
        "华师大 Ch02 总练习题 · 题 9", "华东师大上册 第二章总练习题 题 9（书 p.40，PDF p.51）",
        r"按柯西收敛准则叙述数列 $\{a_n\}$ 发散的充要条件，并用它证明下列数列发散：(1) $a_n=(-1)^n n$；(2) $a_n=\sin\frac{n\pi}{2}$；(3) $a_n=1+\frac{1}{2}+\cdots+\frac{1}{n}$。",
        r"**标准推导解析.** 发散充要条件：存在 $\varepsilon_0>0$，对任意正整数 $N$，均存在 $m>n>N$ 使 $|a_m-a_n|\ge\varepsilon_0$。" "\n"
        r"(1) 取 $\varepsilon_0=1$，$n=N+1, m=N+2$ 时 $|a_m-a_n|=2N+3\ge 1$。" "\n"
        r"(2) 取 $\varepsilon_0=1$，$n=2N, m=2N+1$ 时 $|a_m-a_n|=|\pm 1 - 0|=1\ge\varepsilon_0$。" "\n"
        r"(3) 取 $\varepsilon_0=\frac{1}{2}$，对任意 $N$ 取 $n=N+1, m=2n$，有 $|a_{2n}-a_n|=\frac{1}{n+1}+\cdots+\frac{1}{2n}\ge n\cdot\frac{1}{2n}=\frac{1}{2}=\varepsilon_0$，故发散。",
        r"构造 $m, n>N$ 使 $|a_m-a_n|$ 有正下界；调和部分和经典取法为 $m=2n$。"
    ),
]

WANG_CH04 = [
    # 王高代 Ch04 常规习题 (PDF p.144-148)
    make_aa(
        "WANG-P-4.E-02", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 2(4)(7)(8)",
        "王高代 Ch4 习题 · 题 2(4)(7)(8)", "王高代第五版 Ch4 习题 2(4)(7)(8)（书 p.133，PDF p.145）",
        r"计算下列矩阵的 $n$ 次幂：(1) $\begin{pmatrix}\cos\varphi & -\sin\varphi \\ \sin\varphi & \cos\varphi\end{pmatrix}^n$；(2) $\begin{pmatrix}1 & -1 & -1 & -1 \\ -1 & 1 & -1 & -1 \\ -1 & -1 & 1 & -1 \\ -1 & -1 & -1 & 1\end{pmatrix}^n$；(3) $\begin{pmatrix}\lambda & 1 & 0 \\ 0 & \lambda & 1 \\ 0 & 0 & \lambda\end{pmatrix}^n$。",
        r"**标准推导解析.** (1) 数学归纳法结合和角公式得 $\begin{pmatrix}\cos n\varphi & -\sin n\varphi \\ \sin n\varphi & \cos n\varphi\end{pmatrix}$。" "\n"
        r"(2) 记 $A=2E-J$（$J$ 为全 $1$ 矩阵，$J^2=4J$），易算 $A^2=4E$，故 $n=2k$ 时 $A^{2k}=2^{2k}E$；$n=2k+1$ 时 $A^{2k+1}=2^{2k}A$。" "\n"
        r"(3) 拆为 $\lambda E + N$（$N$ 为三阶幂零块，$N^3=O$），二项式展开得 $\begin{pmatrix}\lambda^n & n\lambda^{n-1} & \binom{n}{2}\lambda^{n-2} \\ 0 & \lambda^n & n\lambda^{n-1} \\ 0 & 0 & \lambda^n\end{pmatrix}$。",
        r"(1) 归纳与三角和角公式；(2) 拆成 $2E-J$ 或直接先算 $A^2$；(3) 拆成 $\lambda E + N$ 用二项式定理。"
    ),
    make_aa(
        "WANG-P-4.E-04", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 4",
        "王高代 Ch4 习题 · 题 4", "王高代第五版 Ch4 习题 4（书 p.133，PDF p.145）",
        r"分别求与下列矩阵 $A$ 可交换的矩阵 $B$（即 $AB=BA$）：(1) $A=\begin{pmatrix}1 & 1 \\ 0 & 1\end{pmatrix}$；(2) $A=\begin{pmatrix}0 & 1 & 0 \\ 0 & 0 & 1 \\ 0 & 0 & 0\end{pmatrix}$。",
        r"**标准推导解析.** (1) 设 $B=\begin{pmatrix}a & b \\ c & d\end{pmatrix}$，由 $AB=BA$ 得 $\begin{pmatrix}a+c & b+d \\ c & d\end{pmatrix}=\begin{pmatrix}a & a+b \\ c & c+d\end{pmatrix}$，解得 $c=0, a=d$，即 $B=\begin{pmatrix}a & b \\ 0 & a\end{pmatrix}$。" "\n"
        r"(2) 设 $B=(b_{ij})_{3\times 3}$，比较 $AB$ 与 $BA$ 各元素得 $b_{21}=b_{31}=b_{32}=0$，$b_{11}=b_{22}=b_{33}$，$b_{12}=b_{23}$，即上三角 Toeplitz 阵 $B=\begin{pmatrix}a & b & c \\ 0 & a & b \\ 0 & 0 & a\end{pmatrix}=aE+bA+cA^2$。",
        r"直接设未知矩阵按元素比较 $AB=BA$，注意 Jordan 块的可交换矩阵恰好是其多项式。"
    ),
    make_aa(
        "WANG-P-4.E-05", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 5",
        "王高代 Ch4 习题 · 题 5", "王高代第五版 Ch4 习题 5（书 p.133，PDF p.145）",
        r"设 $A=\operatorname{diag}(a_1,a_2,\dots,a_n)$，其中 $a_i\neq a_j\;(i\neq j)$。证明：与 $A$ 可交换的矩阵只能是对角矩阵。",
        r"**标准推导解析.** 设 $B=(b_{ij})$ 满足 $AB=BA$，比较 $(i,j)$ 元得 $a_i b_{ij} = b_{ij} a_j$，即 $(a_i-a_j)b_{ij}=0$。当 $i\neq j$ 时因 $a_i\neq a_j$，必有 $b_{ij}=0$，故 $B$ 为对角矩阵。",
        r"写出 $AB=BA$ 的 $(i,j)$ 分量等式 $(a_i-a_j)b_{ij}=0$ 即可。"
    ),
    make_aa(
        "WANG-P-4.E-06", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 6",
        "王高代 Ch4 习题 · 题 6", "王高代第五版 Ch4 习题 6（书 p.133–134，PDF p.145–146）",
        r"设 $A=\operatorname{diag}(a_1 E_{n_1},a_2 E_{n_2},\dots,a_r E_{n_r})$，其中 $a_i\neq a_j\;(i\neq j)$，$\sum_{i=1}^r n_i=n$。证明：与 $A$ 可交换的矩阵只能是同分块的准对角矩阵 $\operatorname{diag}(A_1,A_2,\dots,A_r)$。",
        r"**标准推导解析.** 将 $B$ 按相同划分分块为 $(B_{ij})_{r\times r}$。由分块乘法，$AB=BA$ 等价于对所有 $i,j$ 有 $a_i B_{ij} = B_{ij} a_j$，即 $(a_i-a_j)B_{ij}=O$。当 $i\neq j$ 时 $a_i\neq a_j$，故 $B_{ij}=O$，即 $B=\operatorname{diag}(B_{11},\dots,B_{rr})$。",
        r"将 $B$ 按 $A$ 的块大小作同构分块，直接把标量情形推广到分块方程 $(a_i-a_j)B_{ij}=O$。"
    ),
    make_aa(
        "WANG-P-4.E-07", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 7",
        "王高代 Ch4 习题 · 题 7", "王高代第五版 Ch4 习题 7（书 p.134，PDF p.146）",
        r"用 $E_{ij}$ 表示第 $i$ 行第 $j$ 列元素为 $1$、其余为 $0$ 的 $n\times n$ 矩阵，而 $A=(a_{ij})_{n\times n}$。证明：(1) 若 $AE_{ij}=E_{ij}A$，则 $k\neq i$ 时 $a_{ki}=0$，$k\neq j$ 时 $a_{jk}=0$，且 $a_{ii}=a_{jj}$；(2) 若 $A$ 与所有 $n$ 阶矩阵可交换，则 $A$ 必为数量矩阵 $aE$。",
        r"**标准推导解析.** (1) $AE_{ij}$ 仅第 $j$ 列非零且为 $A$ 的第 $i$ 列 $(a_{1i},\dots,a_{ni})^T$；$E_{ij}A$ 仅第 $i$ 行非零且为 $A$ 的第 $j$ 行 $(a_{j1},\dots,a_{jn})$。两矩阵相等当且仅当非交点处全为 $0$（$a_{ki}=0\;(k\neq i),\; a_{jk}=0\;(k\neq j)$）且交点 $(i,j)$ 处相等（$a_{ii}=a_{jj}$）。" "\n"
        r"(2) 令 $i,j$ 遍历 $1,\dots,n$ 即得非对角元全为 $0$ 且所有主对角元相等，故 $A=aE$。",
        r"用矩阵单位 $E_{ij}$ 测试交换性：左乘 $E_{ij}$ 提取行，右乘 $E_{ij}$ 提取列。"
    ),
    make_aa(
        "WANG-P-4.E-09", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 9",
        "王高代 Ch4 习题 · 题 9", "王高代第五版 Ch4 习题 9（书 p.134，PDF p.146）",
        r"如果 $A=\frac{1}{2}(B+E)$，证明：$A^2=A$ 当且仅当 $B^2=E$。",
        r"**标准推导解析.** 直接展开 $A^2-A=\frac{1}{4}(B^2+2B+E)-\frac{1}{2}(B+E)=\frac{1}{4}(B^2-E)$。故 $A^2=A \iff A^2-A=O \iff B^2=E$。",
        r"计算 $A^2-A$ 并用 $B$ 表示，常数与一次项自动抵消。"
    ),
    make_aa(
        "WANG-P-4.E-10", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 10",
        "王高代 Ch4 习题 · 题 10", "王高代第五版 Ch4 习题 10（书 p.134，PDF p.146）",
        r"证明：如果 $A$ 是实对称矩阵且 $A^2=O$，那么 $A=O$。",
        r"**标准推导解析.** 因 $A^T=A$，故 $A^T A=A^2=O$。比较主对角元得对每个 $j$ 有 $\sum_{i=1}^n a_{ij}^2=0$（或 $\operatorname{tr}(A^T A)=\sum_{i,j}a_{ij}^2=0$）。因 $a_{ij}\in\mathbb{R}$，故所有 $a_{ij}=0$，即 $A=O$。",
        r"将 $A^2=O$ 写成 $A^TA=O$ 并考察主对角元（或迹 $\operatorname{tr}(A^TA)=\sum a_{ij}^2$）。"
    ),
    make_aa(
        "WANG-P-4.E-11", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 11",
        "王高代 Ch4 习题 · 题 11", "王高代第五版 Ch4 习题 11（书 p.134，PDF p.146）",
        r"设 $A, B$ 都是 $n\times n$ 对称矩阵，证明：$AB$ 也对称当且仅当 $A, B$ 可交换。",
        r"**标准推导解析.** 由对称性 $A^T=A, B^T=B$，有 $(AB)^T=B^T A^T=BA$。因此 $AB$ 对称 $\iff (AB)^T=AB \iff BA=AB$。",
        r"直接对乘积取转置 $(AB)^T=B^TA^T$。"
    ),
    make_aa(
        "WANG-P-4.E-12", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 12",
        "王高代 Ch4 习题 · 题 12", "王高代第五版 Ch4 习题 12（书 p.134，PDF p.146）",
        r"矩阵 $A$ 称为反称的，如果 $A^T=-A$。证明：任一 $n\times n$ 矩阵都可（唯一地）表为一个对称矩阵与一个反称矩阵之和。",
        r"**标准推导解析.** （存在性）令 $S=\frac{1}{2}(A+A^T),\;K=\frac{1}{2}(A-A^T)$，易验 $S^T=S,\;K^T=-K$ 且 $A=S+K$。" "\n"
        r"（唯一性）若 $A=S+K$，取转置得 $A^T=S-K$，联立唯一解出 $S=\frac{1}{2}(A+A^T),\;K=\frac{1}{2}(A-A^T)$。",
        r"对称与反称分解只需对 $A=S+K$ 两边取转置联立求解。"
    ),
    make_aa(
        "WANG-P-4.E-13", "4.2", "§3 矩阵乘积的行列式与秩", "王高代 Ch4 习题 · 题 13",
        "王高代 Ch4 习题 · 题 13", "王高代第五版 Ch4 习题 13（书 p.134，PDF p.146）",
        r"设 $s_k=x_1^k+x_2^k+\cdots+x_n^k\;(k=0,1,2,\dots)$，$a_{ij}=s_{i+j-2}\;(i,j=1,2,\dots,n)$，证明行列式 $|a_{ij}|=\prod_{1\le i<j\le n}(x_j-x_i)^2$。",
        r"**标准推导解析.** 令 Vandermonde 矩阵 $V=(x_j^{i-1})_{n\times n}$，则 $(V V^T)_{ij}=\sum_{k=1}^n x_k^{i-1} x_k^{j-1}=s_{i+j-2}=a_{ij}$，即 $A=V V^T$。由乘积行列式定理 $|A|=|V|\cdot|V^T|=|V|^2=\prod_{1\le i<j\le n}(x_j-x_i)^2$。",
        r"将幂和矩阵 $(s_{i+j-2})$ 识别为 Vandermonde 矩阵与其转置的乘积 $VV^T$。"
    ),
    make_aa(
        "WANG-P-4.E-14", "4.2", "§3 矩阵乘积的行列式与秩", "王高代 Ch4 习题 · 题 14",
        "王高代 Ch4 习题 · 题 14", "王高代第五版 Ch4 习题 14（书 p.134，PDF p.146）",
        r"设 $A$ 是 $n\times n$ 矩阵，证明：存在一个 $n\times n$ 非零矩阵 $B$，使 $AB=O$ 的充分必要条件是 $|A|=0$。",
        r"**标准推导解析.** （必要性）若 $|A|\neq 0$，则 $A$ 可逆，由 $AB=O$ 左乘 $A^{-1}$ 得 $B=O$，矛盾，故 $|A|=0$。" "\n"
        r"（充分性）若 $|A|=0$，齐次线性方程组 $AX=0$ 有非零解 $\xi$，取 $B=(\xi, 0,\dots,0)\neq O$ 即有 $AB=O$。",
        r"必要性用反证+可逆性；充分性取 $AX=0$ 的非零解作为 $B$ 的列向量。"
    ),
    make_aa(
        "WANG-P-4.E-15", "4.1", "§1-§2 矩阵概念与运算（含特殊矩阵、迹与换位子）", "王高代 Ch4 习题 · 题 15",
        "王高代 Ch4 习题 · 题 15", "王高代第五版 Ch4 习题 15（书 p.134，PDF p.146）",
        r"设 $A$ 是 $n\times n$ 矩阵，如果对任一 $n$ 维列向量 $X$ 都有 $AX=0$，那么 $A=O$。",
        r"**标准推导解析.** 依次取 $X=e_j$（第 $j$ 个标准单位列向量，$j=1,\dots,n$），则 $Ae_j$ 恰为 $A$ 的第 $j$ 列。由 $Ae_j=0$ 知 $A$ 的每一列全为零，故 $A=O$。",
        r"代入标准单位基向量 $e_1,\dots,e_n$ 逐列提取 $A$。"
    ),
    make_aa(
        "WANG-P-4.E-16", "4.2", "§3 矩阵乘积的行列式与秩", "王高代 Ch4 习题 · 题 16",
        "王高代 Ch4 习题 · 题 16", "王高代第五版 Ch4 习题 16（书 p.134，PDF p.146）",
        r"设 $B$ 为 $r\times r$ 矩阵，$C$ 为 $r\times n$ 矩阵，且 $\operatorname{rank}(C)=r$。证明：(1) 如果 $BC=O$，那么 $B=O$；(2) 如果 $BC=C$，那么 $B=E$。",
        r"**标准推导解析.** (1) 因 $C$ 行满秩，其 $r$ 个行向量线性无关；$BC=O$ 等价于 $C^T B^T=O$，即 $B$ 的每一行与 $C$ 的行向量做线性组合为零，由行线性无关必有 $B=O$（亦可由 $C$ 存在右逆 $C_R$ 使 $CC_R=E_r$，右乘即得 $B=O$）。" "\n"
        r"(2) 由 $BC=C$ 得 $(B-E)C=O$，由 (1) 立得 $B-E=O$，即 $B=E$。",
        r"行满秩矩阵可右消去（利用行向量线性无关或构造右逆矩阵）。"
    ),
    make_aa(
        "WANG-P-4.E-17", "4.2", "§3 矩阵乘积的行列式与秩", "王高代 Ch4 习题 · 题 17",
        "王高代 Ch4 习题 · 题 17", "王高代第五版 Ch4 习题 17（书 p.134，PDF p.146）",
        r"证明矩阵和的秩不等式：$\operatorname{rank}(A+B)\le\operatorname{rank}(A)+\operatorname{rank}(B)$。",
        r"**标准推导解析.** 记 $A,B$ 的列向量分别为 $\alpha_1,\dots,\alpha_n$ 与 $\beta_1,\dots,\beta_n$，则 $A+B$ 的列向量 $\alpha_j+\beta_j$ 均可由合并向量组 $\{\alpha_1,\dots,\alpha_n,\beta_1,\dots,\beta_n\}$ 线性表出。故 $\operatorname{rank}(A+B)\le \operatorname{rank}(A, B)\le\operatorname{rank}(A)+\operatorname{rank}(B)$。",
        r"从列向量组线性表出关系出发，经由分块增广矩阵 $(A, B)$ 的秩作桥梁。"
    ),
    make_aa(
        "WANG-P-4.E-18", "4.2", "§3 矩阵乘积的行列式与秩", "王高代 Ch4 习题 · 题 18",
        "王高代 Ch4 习题 · 题 18", "王高代第五版 Ch4 习题 18（书 p.134，PDF p.146）",
        r"设 $A, B$ 为 $n\times n$ 矩阵，证明：如果 $AB=O$，那么 $\operatorname{rank}(A)+\operatorname{rank}(B)\le n$。",
        r"**标准推导解析.** $AB=O$ 表明 $B$ 的每个列向量均为齐次线性方程组 $AX=0$ 的解。设 $AX=0$ 解空间维数为 $n-\operatorname{rank}(A)$，而 $B$ 的列空间是该解空间的子空间，故 $\operatorname{rank}(B)\le n-\operatorname{rank}(A)$，即 $\operatorname{rank}(A)+\operatorname{rank}(B)\le n$。",
        r"将 $AB=O$ 理解为 $B$ 的列向量全落入 $AX=0$ 的解空间中，比较维数即可。"
    ),
    make_aa(
        "WANG-P-4.E-19", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 19",
        "王高代 Ch4 习题 · 题 19", "王高代第五版 Ch4 习题 19（书 p.134，PDF p.146）",
        r"证明：如果 $A^k=O$，那么 $E-A$ 可逆，且 $(E-A)^{-1}=E+A+A^2+\cdots+A^{k-1}$。",
        r"**标准推导解析.** 直接相乘得 $(E-A)(E+A+A^2+\cdots+A^{k-1})=E-A^k=E$，由可逆矩阵定义即知 $E-A$ 可逆且逆矩阵为 $E+A+\cdots+A^{k-1}$。",
        r"类比等比求和公式 $1-x^k=(1-x)(1+x+\cdots+x^{k-1})$ 直接作乘积验证。"
    ),
    make_aa(
        "WANG-P-4.E-21", "4.4", "§5 矩阵的分块、§6 初等矩阵 & §7 分块初等变换", "王高代 Ch4 习题 · 题 21",
        "王高代 Ch4 习题 · 题 21", "王高代第五版 Ch4 习题 21（书 p.135，PDF p.147）",
        r"设分块矩阵 $X=\begin{pmatrix}O & A \\ C & O\end{pmatrix}$，已知 $A^{-1}, C^{-1}$ 存在，求 $X^{-1}$。",
        r"**标准推导解析.** 设 $X^{-1}=\begin{pmatrix}Y_1 & Y_2 \\ Y_3 & Y_4\end{pmatrix}$ 并与 $X$ 相乘，易解得 $X^{-1}=\begin{pmatrix}O & C^{-1} \\ A^{-1} & O\end{pmatrix}$（注意 $A^{-1}$ 与 $C^{-1}$ 位置互换）。验证：$\begin{pmatrix}O & A \\ C & O\end{pmatrix}\begin{pmatrix}O & C^{-1} \\ A^{-1} & O\end{pmatrix}=\begin{pmatrix}E & O \\ O & E\end{pmatrix}$。",
        r"副对角分块阵求逆时，两块不仅分别取逆且须互换位置。"
    ),
    make_aa(
        "WANG-P-4.E-22", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 22",
        "王高代 Ch4 习题 · 题 22", "王高代第五版 Ch4 习题 22（书 p.135，PDF p.147）",
        r"设 $n$ 阶矩阵 $X$ 的第 $i$ 行第 $i+1$ 列元素为 $a_i\;(i=1,\dots,n-1)$，第 $n$ 行第 $1$ 列元素为 $a_n$，其余全为 $0$，其中 $a_i\neq 0\;(i=1,\dots,n)$，求 $X^{-1}$。",
        r"**标准推导解析.** 可把 $X$ 写成循环置换阵与对角阵之积，或直接用分块 $X=\begin{pmatrix}O & D \\ a_n & O\end{pmatrix}$（$D=\operatorname{diag}(a_1,\dots,a_{n-1})$），利用副对角分块求逆公式立得 $X^{-1}=\begin{pmatrix}O & a_n^{-1} \\ D^{-1} & O\end{pmatrix}$，即第 $1$ 行第 $n$ 列为 $a_n^{-1}$，第 $i+1$ 行第 $i$ 列为 $a_i^{-1}\;(i=1,\dots,n-1)$，其余全为 $0$。",
        r"把 $X$ 按 $(n-1)+1$ 写成副对角分块阵 $\begin{pmatrix}O & D \\ a_n & O\end{pmatrix}$ 即可套用分块求逆。"
    ),
    make_aa(
        "WANG-P-4.E-23", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 23(3)",
        "王高代 Ch4 习题 · 题 23(3)", "王高代第五版 Ch4 习题 23(3)（书 p.135，PDF p.147）",
        r"求满足矩阵方程 $AX=B$ 的 $n$ 阶矩阵 $X$，其中 $A$ 为主对角及上方全为 $1$ 的上三角阵，$B$ 为主对角全为 $2$、次上/下对角全为 $1$ 的三对角阵。",
        r"**标准推导解析.** 对 $(A\mid B)$ 做行初等变换：从第 $1$ 行起依次用第 $i$ 行减去第 $i+1$ 行（$i=1,\dots,n-1$），左块 $A$ 一步化为单位阵 $E$，右块即 $X=A^{-1}B$：第 $1$ 行为 $(1,-1,-1,0,\dots,0)$；第 $i\;(2\le i\le n-1)$ 行为 $(0,\dots,0,1,1,-1,-1,0,\dots,0)$（其中 $1$ 在第 $i-1, i$ 列，$-1$ 在第 $i+1, i+2$ 列；第 $n-1$ 行无 $i+2$ 列）；第 $n$ 行为 $(0,\dots,0,1,2)$。",
        r"全 $1$ 上三角阵的逆就是相邻两行相减的差分矩阵，直接对 $B$ 逐行用第 $i$ 行减第 $i+1$ 行。"
    ),
    make_aa(
        "WANG-P-4.E-24", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 24",
        "王高代 Ch4 习题 · 题 24", "王高代第五版 Ch4 习题 24（书 p.135，PDF p.147）",
        r"证明：(1) 如果 $A$ 可逆对称（反称），那么 $A^{-1}$ 也对称（反称）；(2) 不存在奇数阶的可逆反称矩阵。",
        r"**标准推导解析.** (1) 若 $A^T=\pm A$，则 $(A^{-1})^T=(A^T)^{-1}=(\pm A)^{-1}=\pm A^{-1}$，即保持对称/反称性。" "\n"
        r"(2) 若 $A$ 为奇数 $n$ 阶反称阵，则 $|A|=|A^T|=|-A|=(-1)^n|A|=-|A|$，故 $|A|=0$，不可逆。",
        r"(1) 利用转置与求逆可交换；(2) 对 $A^T=-A$ 两边取行列式利用 $(-1)^n=-1$。"
    ),
    make_aa(
        "WANG-P-4.E-25", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 25",
        "王高代 Ch4 习题 · 题 25", "王高代第五版 Ch4 习题 25（书 p.136，PDF p.148）",
        r"证明：(1) 两个上（下）三角形矩阵的乘积仍是上（下）三角形矩阵；(2) 可逆的上（下）三角形矩阵的逆仍是上（下）三角形矩阵。",
        r"**标准推导解析.** (1) 设 $A,B$ 上三角（$i>j\Rightarrow a_{ij}=b_{ij}=0$）。当 $i>j$ 时 $(AB)_{ij}=\sum_{k=1}^n a_{ik}b_{kj}$，对任意 $k$，若 $k<i$ 则 $a_{ik}=0$，若 $k\ge i>j$ 则 $b_{kj}=0$，故 $(AB)_{ij}=0$。" "\n"
        r"(2) 设 $A$ 可逆上三角，对 $n$ 归纳：将 $A$ 分块为 $\begin{pmatrix}A_1 & \beta \\ 0 & a_{nn}\end{pmatrix}$，其中 $A_1$ 可逆上三角且 $a_{nn}\neq 0$，直接验证 $A^{-1}=\begin{pmatrix}A_1^{-1} & -a_{nn}^{-1}A_1^{-1}\beta \\ 0 & a_{nn}^{-1}\end{pmatrix}$，由归纳假设 $A_1^{-1}$ 上三角，故 $A^{-1}$ 上三角。（下三角取转置即得。）",
        r"(1) 按乘法求和下标分 $k<i$ 与 $k\ge i$ 讨论；(2) 按 $(n-1)+1$ 分块做数学归纳（或直接检查伴随矩阵代数余子式）。"
    ),
    make_aa(
        "WANG-P-4.E-26", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 26",
        "王高代 Ch4 习题 · 题 26", "王高代第五版 Ch4 习题 26（书 p.136，PDF p.148）",
        r"证明：$|A^*|=|A|^{n-1}$，其中 $A$ 是 $n\times n$ 矩阵（$n\ge 2$）。",
        r"**标准推导解析.** 由 $AA^*=|A|E$ 取行列式得 $|A|\cdot|A^*|=|A|^n$。若 $|A|\neq 0$，消去 $|A|$ 即得 $|A^*|=|A|^{n-1}$。若 $|A|=0$，假若 $|A^*|\neq 0$ 则 $A^*$ 可逆，由 $AA^*=O$ 右乘 $(A^*)^{-1}$ 得 $A=O$，从而 $A^*=O$ 与 $|A^*|\neq 0$ 矛盾；故 $|A^*|=0=|A|^{n-1}$。",
        r"分 $|A|\neq 0$ 与 $|A|=0$ 两类讨论（也可用摄动法 $A+\varepsilon E$ 连续性一步统一证）。"
    ),
    make_aa(
        "WANG-P-4.E-27", "4.3", "§4 矩阵的逆（含伴随矩阵）", "王高代 Ch4 习题 · 题 27",
        "王高代 Ch4 习题 · 题 27", "王高代第五版 Ch4 习题 27（书 p.136，PDF p.148）",
        r"证明：如果 $A$ 是 $n\times n$ 矩阵（$n\ge 2$），那么 $\operatorname{rank}(A^*)=\begin{cases}n, & \operatorname{rank}(A)=n,\\ 1, & \operatorname{rank}(A)=n-1,\\ 0, & \operatorname{rank}(A)<n-1.\end{cases}$",
        r"**标准推导解析.** ① $\operatorname{rank}(A)=n$ 时 $|A^*|=|A|^{n-1}\neq 0$，故 $\operatorname{rank}(A^*)=n$。" "\n"
        r"② $\operatorname{rank}(A)<n-1$ 时 $A$ 的一切 $n-1$ 阶子式全为 $0$，故 $A^*=O$，$\operatorname{rank}(A^*)=0$。" "\n"
        r"③ $\operatorname{rank}(A)=n-1$ 时至少有一个 $n-1$ 阶子式非零，故 $A^*\neq O\Rightarrow\operatorname{rank}(A^*)\ge 1$；又 $AA^*=|A|E=O$，由 $\operatorname{rank}(A)+\operatorname{rank}(A^*)\le n$ 得 $\operatorname{rank}(A^*)\le 1$，综上 $\operatorname{rank}(A^*)=1$。",
        r"关键在 $\operatorname{rank}(A)=n-1$ 情形：一方面非零子式保证秩 $\ge 1$，另一方面 $AA^*=O$ 保证秩 $\le n-(n-1)=1$。"
    ),
    make_aa(
        "WANG-P-4.E-29to30", "4.4", "§5 矩阵的分块、§6 初等矩阵 & §7 分块初等变换", "王高代 Ch4 习题 · 题 29–30",
        "王高代 Ch4 习题 · 题 29–30", "王高代第五版 Ch4 习题 29–30（书 p.136，PDF p.148）",
        r"设 $A, B$ 分别是 $n\times m$ 和 $m\times n$ 矩阵，证明：(1) $\begin{vmatrix}E_m & B \\ A & E_n\end{vmatrix}=|E_n-AB|=|E_m-BA|$；(2) 当 $\lambda\neq 0$ 时，$|\lambda E_n-AB|=\lambda^{n-m}|\lambda E_m-BA|$（进而知 $AB$ 与 $BA$ 特征多项式仅差 $\lambda^{n-m}$ 因子）。",
        r"**标准推导解析.** (1) 利用分块初等变换打洞：" "\n"
        r"$$\begin{pmatrix}E_m & O \\ -A & E_n\end{pmatrix}\begin{pmatrix}E_m & B \\ A & E_n\end{pmatrix}=\begin{pmatrix}E_m & B \\ O & E_n-AB\end{pmatrix},\quad \begin{pmatrix}E_m & -B \\ O & E_n\end{pmatrix}\begin{pmatrix}E_m & B \\ A & E_n\end{pmatrix}=\begin{pmatrix}E_m-BA & O \\ A & E_n\end{pmatrix},$$" "\n"
        r"两端分别取行列式即得 $|E_n-AB|=|E_m-BA|$。" "\n"
        r"(2) 在 (1) 中将 $A$ 换为 $\lambda^{-1}A$ 得 $|E_n-\lambda^{-1}AB|=|E_m-\lambda^{-1}BA|$，两端同乘 $\lambda^n$ 即得 $|\lambda E_n-AB|=\lambda^{n-m}|\lambda E_m-BA|$。",
        r"构造分块矩阵 $\begin{pmatrix}E_m & B \\ A & E_n\end{pmatrix}$，分别消去左下块 $A$ 与右上块 $B$ 比较行列式。"
    ),
]


def main():
    data = {
        "math_analysis": ECNU_CH02,
        "advanced_algebra": WANG_CH04,
    }
    # Quick LaTeX delimiter sanity check
    for subj, items in data.items():
        ids = set()
        for it in items:
            assert it["id"] not in ids, f"dup id {it['id']}"
            ids.add(it["id"])
            for fld in ("primary", "secondary", "hint"):
                s = it[fld].replace("$$", "")
                assert s.count("$") % 2 == 0, f"Unbalanced $ in {it['id']}.{fld}"
    out_path = OUT_DIR / "pilot_new_exercises.json"
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: MA={len(ECNU_CH02)}, AA={len(WANG_CH04)}, total={len(ECNU_CH02)+len(WANG_CH04)}")


if __name__ == "__main__":
    main()
