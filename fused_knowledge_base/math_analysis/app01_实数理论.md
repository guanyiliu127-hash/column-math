---
subject: math_analysis
schema_version: 2.0.0
chapter_number: 0
title: "附录Ⅰ 实数理论（Dedekind 分割与 Cantor 构造融合）"
main_textbook: "华东师范大学《数学分析》第五版"
book_pages: "263-274"
pdf_pages: "274-285"
knowledge_count: 4
problem_count: 9
total_count: 13
---

# 附录Ⅰ 实数理论（Dedekind 分割与 Cantor 构造融合）

> **主线教材**：华东师范大学《数学分析》第五版 · 书本 p.263-274 · [原 PDF 第 274-285 页](../../%E5%8D%8E%E4%B8%9C%E5%B8%88%E8%8C%83%E5%A4%A7%E5%AD%A6%E6%95%B0%E5%AD%A6%E5%88%86%E6%9E%90%2B%E7%AC%AC5%E7%89%88%2B%E4%B8%8A%2B%E5%8D%8E%E4%B8%9C%E5%B8%88%E8%8C%83%E5%A4%A7%E5%AD%A6%E6%95%B0%E5%AD%A6%E7%B3%BB.pdf)  
> **本章统计**：1 个小节 · 理论条目 4（定理 4） · 题目条目 9（习题 9）  
> **返回导航**：[本学科总纲](INDEX.md) | [融合知识库总览](../README.md)

## 本章导览与跨书对照

从有理数域出发通过 Dedekind 分割严格构造实数域 $\mathbb{R}$ 并证明其序完备性，融合程艺第三册第 14 章的 Cauchy 基本列等价类构造法。

| 参考教材 / 讲义 | 对应章节与主题 | PDF 页码 | 答案页码 |
| :--- | :--- | :--- | :--- |
| 程艺《数学分析讲义》第三册 | 第14章 14.2 实数的定义；14.5 实数系的其它等价形式（无限十进小数、Dedekind 分割） | 16-28, 54-58 | — |

---

## Dedekind 分割与实数域的完备构造（书 p.263-274 / PDF p.274-285）

*小节统计：理论 4 · 题目 9*

### 一、理论条目（共 4 条）

#### 定理 A1.1 · Dedekind 分割基本定理（完备性定理）（`MA-CORE-A1.1-01` · 定理 · 华师大第5版主线）
*出处：书 p.263-274 / PDF p.274-285*

将 $\mathbb{Q}$ 分为非空两类 $A, A'$ 使 $\forall a \in A, a' \in A'$ 有 $a < a'$，并规定 $A$ 无最大数，称 $(A|A')$ 为一个 Dedekind 分割（实数）。在全体分割上定义序、加、乘法后构成有序域 $\mathbb{R}$，且对 $\mathbb{R}$ 本身做任何分割必存在唯一分界实数（从而确界原理成立）。

<details>
<summary>展开证明 / 推导</summary>

对 $\mathbb{R}$ 的分割 $(X|Y)$，取 $A = \bigcup_{x \in X} A_x$，直接验证 $(A|\mathbb{Q}\setminus A)$ 即为唯一分界点。

</details>

#### 三种实数构造的等价性（`MA-FUSION-A1.1-01` · 定理 · 多书深化 · 程艺第三册 14.2 & 14.5）
*出处：程艺第三册 14.2 & 14.5*

无限十进小数（华师大正文）、Dedekind 分割（华师大附录Ⅰ）与有理数 Cauchy 列商空间（程艺第三册）互相同构；在现代数学中，Cauchy 列完备化可直接推广到任意度量空间（如 $L^p$ 空间与 $p$-进数域 $\mathbb{Q}_p$）。

#### 14.2 实数的定义（定义 14.2.1–14.2.12，引理 14.2.4–14.2.13，定理 14.2.8–14.2.14） · Cantor-Cauchy 有理基本列完备化构造实数系 $\mathbb{R}=\mathfrak{R}/\sim$ 全流程（`CHENG3-14.2.1-14` · 定理 · 程艺 · 第三册）
*出处：程艺第三册 14.2（PDF p.17–23）*

在仅已知有理数域 $\mathbb{Q}$ 的基础上严格构造 $\mathbb{R}$：
1) **有理 Cauchy 列（定义 14.2.1 & 性质 14.2.2）**：$\{x_k\}\subset\mathbb{Q}$ 满足 $\forall n\in\mathbb{N}_+,\; \exists N,\; \forall k,l\ge N,\; |x_k-x_l|<1/n$（用 $1/n$ 避免循环引用实数 $\varepsilon$）。有理 Cauchy 列必有有理数界 $|x_k|\le M$。
2) **等价类商集（定义 14.2.3–14.2.5 & 引理 14.2.4）**：在全体有理 Cauchy 列集合 $\mathfrak{R}$ 上定义 $\{x_k\}\sim\{y_k\} \iff \forall n,\exists N,\forall k\ge N,\; |x_k-y_k|<1/n$，构成等价关系；定义**实数集** $\mathbb{R}=\mathfrak{R}/\sim$，有理数 $r$ 嵌入为常列 $\{r,r,\dots\}$ 之等价类。
3) **域结构（引理 14.2.6, 14.2.9 & 定理 14.2.8）**：逐项定义 $x+y\sim\{x_n+y_n\},\; xy\sim\{x_n y_n\}$ 良定义；关键**引理 14.2.9（非零元远离零）**：若 $x\neq 0$，则 $\exists n_0\in\mathbb{N}_+$ 使对 $x$ 的**任意**代表列 $\{x_k\}$ 均有 $k\ge N$ 时 $|x_k|\ge 1/n_0$，从而改有限个零项为 $1$ 后 $\{1/x_k\}$ 仍为有理 Cauchy 列且代表 $x^{-1}$，故 $\mathbb{R}$ 为域。
4) **序与稠密性（定义 14.2.10–14.2.12 & 定理 14.2.11, 14.2.14 & 例 14.2.3）**：定义 $x>0 \iff \exists m,N,\forall j\ge N,\; x_j\ge 1/m$，满足三歧性与正性封闭，使 $\mathbb{R}$ 成为有序域；对任意 $x\in\mathbb{R}, n\in\mathbb{N}_+$ 存在 $r\in\mathbb{Q}$ 使 $|x-r|\le 1/n$（有理数稠密性）；更对无理数 $\lambda$，加法子群 $A=\{m+n\lambda\mid m,n\in\mathbb{Z}\}$ 在 $\mathbb{R}$ 中稠密。

<details>
<summary>展开证明 / 推导</summary>

- **引理 14.2.9（非零元远离零）证**：$\{x_k\}\not\sim\{0\}$ 否定即 $\exists n_1,\forall N,\exists j\ge N,\; |x_j|\ge 1/n_1$。再对误差 $1/(2n_1)$ 用 Cauchy 性得 $N$ 使 $j,k\ge N$ 时 $|x_j-x_k|<1/(2n_1)$，选定一个 $j\ge N$ 满足 $|x_j|\ge 1/n_1$，则对一切 $k\ge N$ 有 $|x_k|\ge |x_j|-|x_j-x_k| > \frac{1}{2n_1} > \frac{1}{4n_1}=:\frac{1}{n_0}$。且此下界 $1/n_0$ 与代表元无关。
- **逆元 Cauchy 性**：对 $k,l\ge N$，$|\frac{1}{x_k}-\frac{1}{x_l}| = \frac{|x_k-x_l|}{|x_k x_l|} \le n_0^2 |x_k-x_l| \to 0$。
- **例 14.2.1（单调递增有界有理数列必为 Cauchy 列）**：无需实数完备性。对固定 $n$，正整数上界集 $E=\{m\in\mathbb{N}_+\mid \forall k,\; nx_k\le m\}$ 非空，由良序原理取最小元 $m_0$，则 $\exists N$ 使 $nx_N > m_0-1$，故 $k,l>N$ 时 $m_0-1<nx_k,nx_l\le m_0 \implies |x_k-x_l|<1/n$。

</details>

#### 14.5 实数系的其它等价形式（定理 14.5.1，定义 14.5.2–14.5.8，定理 14.5.10） · 无限十进小数表示定理、Dedekind 分割公理构造与有序域同构定理（`CHENG3-14.5.1-10` · 定理 · 程艺 · 第三册）
*出处：程艺第三册 14.5（PDF p.54–58）*

1) **无限十进小数表示（定理 14.5.1）**：任意 $x\in\mathbb{R}$ 均可表为十进制有理 Cauchy 列 $x_n = \sum_{k=0}^n \frac{a_k}{10^k}$（$a_0\in\mathbb{Z}, a_i\in\{0,\dots,9\}$）的极限；具体取 $x_n = \frac{[10^n x]}{10^n}$（$x>0$）满足 $0\le x-x_n<10^{-n}$ 且不出现全 $9$ 循环尾。
2) **Dedekind 分割（定义 14.5.2）**：$\alpha\subset\mathbb{Q}$ 称为分割（下集形式），当且仅当：
   (i) $\alpha\neq\varnothing$ 且 $\alpha\neq\mathbb{Q}$；
   (ii) 向下封闭：$a\in\alpha, b\in\mathbb{Q}, b<a \implies b\in\alpha$；
   (iii) 无最大有理数：$\forall a\in\alpha,\; \exists b\in\alpha,\; b>a$。
   有理数 $a$ 对应有理分割 $a^*=\{b\in\mathbb{Q}\mid b<a\}$。
3) **分割的序与四则运算（性质 14.5.3–14.5.9）**：
   - **序**：$\alpha\le\beta \iff \alpha\subseteq\beta$（三歧性自动成立）；
   - **加法与负元**：$\alpha+\beta=\{a+b\mid a\in\alpha,b\in\beta\}$；$-\alpha = \{-b\mid \exists c\in\mathbb{Q}\setminus\alpha,\; b>c\}$；
   - **乘法与逆元（对 $\alpha,\beta\ge 0^*$）**：$\alpha\beta = \mathbb{Q}_{<0}\cup\{ab\mid a\in\alpha,b\in\beta,a,b\ge 0\}$；对 $\alpha>0^*$，$\alpha^{-1}=\mathbb{Q}_{\le 0}\cup\{b\in\mathbb{Q}_+\mid \exists c\in\mathbb{Q}\setminus\alpha,\; 1/b>c\}$。
4) **同构定理（定理 14.5.10）**：映射 $\mathcal{R}\ni\alpha\mapsto \sup\alpha\in\mathbb{R}$（逆映射 $x\mapsto \alpha_x=\{a\in\mathbb{Q}\mid a<x\}$）保持序、加法与乘法：$\sup(\alpha+\beta)=\sup\alpha+\sup\beta,\; \sup(\alpha\beta)=\sup\alpha\cdot\sup\beta$，证明 Dedekind 分割实数系与 Cauchy 完备化实数系作为完备有序域**唯一同构**。

<details>
<summary>展开证明 / 推导</summary>

- **加法逆元 $\alpha+(-\alpha)=0^*$ 证（性质 14.5.5）**：任取 $a\in\alpha,\; -b\in -\alpha$（即 $b>c\in\alpha^c$），因 $a<c<b$ 故 $a+(-b)<0$，即 $\alpha+(-\alpha)\subseteq 0^*$。反之任取 $d\in 0^*$（即 $-d>0$），由 Archimedes 性存在 $N$ 使 $a_0-Nd\in\alpha$ 而 $a_0-(N+1)d\in\alpha^c$；记 $a=a_0-Nd\in\alpha$，再取 $a'\in\alpha$ 使 $a'>a$，令 $b=a'-d > a-d\in\alpha^c$，则 $-b\in -\alpha$ 且 $a'+(-b)=d\in\alpha+(-\alpha)$，故 $0^*\subseteq\alpha+(-\alpha)$。
- **同构保加法证（定理 14.5.10）**：显然 $\sup(\alpha+\beta)\le\sup\alpha+\sup\beta$；反之固定任意 $b\in\beta$，有 $\sup(\alpha+\beta)\ge\sup\{a+b\mid a\in\alpha\}=\sup\alpha+b$，由 $b\in\beta$ 任意性立得 $\sup(\alpha+\beta)\ge\sup\alpha+\sup\beta$。

</details>

### 二、题目与解答（共 9 题）

#### 程三 习题 14.2 · 题 2–3（`CHENG3-P-14.2-Q1` · 习题 · 精刷母题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

(2) 证任意实数可用全非整数的有理 Cauchy 列表示；(3) 能被整数 Cauchy 列表示的实数是什么？

<details>
<summary>展开破题提示</summary>

用有理数逼近实数，构造全非整数代表列并讨论整数列等价类。

</details>

<details>
<summary>展开解答</summary>

(2) 取原代表列 $\{r_k\}$，若 $r_k\in\mathbb{Z}$ 则改为 $r_k+\frac{1}{k+1}\notin\mathbb{Z}$，差 $\to 0$ 故等价；(3) **恰为整数集 $\mathbb{Z}$**。（整数 Cauchy 列取 $n=2$ 知从某项起 $|x_k-x_l|<1/2 \Rightarrow$ 恒为常整数）。

</details>

#### 程三 习题 14.2 · 题 4（`CHENG3-P-14.2-Q2` · 习题 · 精刷母题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

证两有理 Cauchy 列的交错混合列 $x_1,y_1,x_2,y_2,\dots$ 为 Cauchy 列 $\iff \{x_n\}\sim\{y_n\}$。

<details>
<summary>展开破题提示</summary>

利用Cauchy列定义双向估计，证明交错混合列收敛当且仅当两列等价。

</details>

<details>
<summary>展开解答</summary>

若混合列为 Cauchy 列，则 $|x_k-y_k|<1/n\;(k\ge N)$ 即等价；反之由三角不等式 $|x_k-y_l|\le |x_k-x_l|+|x_l-y_l|<1/n$ 证混合列为 Cauchy 列。

</details>

#### 程三 习题 14.2 · 题 6–7, 9（`CHENG3-P-14.2-Q3` · 习题 · 进阶拔高 · 压轴 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

(6) 正有理 Cauchy 列能否与负有理 Cauchy 列等价？(7) 证代表同一实数的有理 Cauchy 列集合不可数；(9) 证代表不同实数 $x,y$ 的等价类 $A,B$ 等势。

<details>
<summary>展开破题提示</summary>

正负列等价需借助零列过渡；不可数性用对角线或区间构造。

</details>

<details>
<summary>展开解答</summary>

(6) **可以**正数 $1/n$ 与负数 $-1/n$ 均代表实数 $0$（注意：这不矛盾于定理 14.2.11，因为“正实数”要求 $x_j\ge 1/m$ 远离零，而非仅仅 $x_j>0$）；(7) 若 $\{x_n\}$ 代表 $x$，则对任意 $\{\varepsilon_n\}\in\{0,1\}^{\mathbb{N}}$，列 $\{x_n+\frac{\varepsilon_n}{n}\}$ 皆代表 $x$ 且两两不同，基数 $\ge 2^{\aleph_0}$ 不可数；(9) 映射 $\{x_n\}\mapsto\{x_n+(y_n-x_n^0)\}$（平移加上 $y-x$ 的固定代表列）即为 $A\to B$ 的双射。

</details>

#### 程三 习题 14.2 · 题 10–13（`CHENG3-P-14.2-Q4` · 习题 · 精刷母题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

对任意 $x\in\mathbb{R}$，证存在代表 $x$ 的有理 Cauchy 列满足 (10) $x_n<x$；(11) 严格递增 $x_n<x_{n+1}$；(13) 当 $x>0$ 时各项形如 $p^2/q^2\;(p,q\in\mathbb{Z})$。

<details>
<summary>展开破题提示</summary>

用截断或逐步加细构造严格递增列，平方有理数逼近正实数。

</details>

<details>
<summary>展开解答</summary>

(10) 取 $x_n\in(x-\frac{1}{n}, x)\cap\mathbb{Q}$；(11) 归纳取 $x_1<x$，设已得 $x_n<x$，取 $x_{n+1}\in(\max\{x_n, x-\frac{1}{n+1}\}, x)\cap\mathbb{Q}$；(13) 取代表 $\sqrt{x}>0$ 的有理 Cauchy 列 $\{r_n\}$，则 $\{r_n^2\}$ 代表 $x$ 且每项形如 $p^2/q^2$。

</details>

#### 程三 习题 14.2 · 题 17–18（离散 Hardy-Landau 不等式）（`CHENG3-P-14.2-Q5` · 习题 · 进阶拔高 · 压轴 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

设 $a_j>0,\; A_n=\frac{a_1+\cdots+a_n}{n},\; p>1$，先证 $\sum_{n=1}^m A_n^p \le \frac{p}{p-1}\sum_{n=1}^m A_n^{p-1}a_n$，再证 $\sum_{n=1}^m \left(\frac{a_1+\cdots+a_n}{n}\right)^p \le \left(\frac{p}{p-1}\right)^p \sum_{n=1}^m a_n^p$。

<details>
<summary>展开破题提示</summary>

对A_n^p用分部求和与Young不等式，先证弱形式再迭代放缩。

</details>

<details>
<summary>展开解答</summary>

- **题 17**：由 $a_n = n A_n - (n-1)A_{n-1}\;(A_0=0)$，变形：
    $$A_n^p - \frac{p}{p-1}A_n^{p-1}a_n = A_n^p\left(1-\frac{np}{p-1}\right) + \frac{p(n-1)}{p-1}A_n^{p-1}A_{n-1}.$$
    对最后一项用 Young 不等式 $u^{p-1}v \le \frac{p-1}{p}u^p + \frac{1}{p}v^p$，得
    $$\frac{p(n-1)}{p-1}A_n^{p-1}A_{n-1} \le (n-1)A_n^p + \frac{n-1}{p-1}A_{n-1}^p.$$
    代入化简得 $A_n^p - \frac{p}{p-1}A_n^{p-1}a_n \le \frac{1}{p-1}\left[(n-1)A_{n-1}^p - n A_n^p\right]$。从 $n=1$ 到 $m$ 累加裂项相消得 $\le -\frac{m}{p-1}A_m^p \le 0$，即证题 17。
  - **题 18**：对题 17 右端用 Hölder 不等式（共轭指数 $q=\frac{p}{p-1}, p$）：$\sum A_n^p \le \frac{p}{p-1}(\sum A_n^p)^{(p-1)/p}(\sum a_n^p)^{1/p}$，两边同除 $(\sum A_n^p)^{(p-1)/p}$ 再 $p$ 次方即得 Hardy-Landau 不等式。

</details>

#### 程三 习题 14.5 · 题 1（`CHENG3-P-14.5-Q1` · 习题 · 同构备查 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

证不能表为有限小数的有理数 $a$ 的无限十进小数表示必循环。

<details>
<summary>展开解答</summary>

设 $a=p/q\;(q>0)$，作长除法每步余数必落于有限集 $\{1,2,\dots,q-1\}$，至多 $q$ 步内必出现重复余数，此后商数字严格周期循环。

</details>

#### 程三 习题 14.5 · 题 6（分割集合的并集与确界存在性）（`CHENG3-P-14.5-Q2` · 习题 · 精刷母题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

设 $A\subset\mathbb{R}$，证 $\bigcup_{x\in A}\alpha_x$ 要么是一个 Dedekind 分割，要么是整个 $\mathbb{Q}$。

<details>
<summary>展开破题提示</summary>

验证并集的下闭性与无最大元，确界对应并集分割。

</details>

<details>
<summary>展开解答</summary>

记 $\beta=\bigcup_{x\in A}\alpha_x$。显然 $\beta\neq\varnothing$，向下封闭且无最大元（若 $r\in\beta$ 则 $r\in\alpha_x$，取 $r'>r$ 在 $\alpha_x\subset\beta$ 中）。故若 $\beta\neq\mathbb{Q}$（等价于 $A$ 有上界），则 $\beta$ 恰为 Dedekind 分割，且 $\beta$ 即为 $A$ 的**上确界**。（这正是利用 Dedekind 分割证明确界存在定理的关键步骤。）

</details>

#### 程三 习题 14.5 · 题 9（Liouville 定理与历史上第一个超越数）（`CHENG3-P-14.5-Q3` · 习题 · 进阶拔高 · 压轴 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

- (a) 设 $x_0$ 是 $n$ 次不可约整系数多项式 $P(x)$ 的无理实根，证存在常数 $A>0$ 使对任意 $p/q\in[x_0-1,x_0+1]\cap\mathbb{Q}$ 成立 **Liouville 不等式** $\left|\frac{p}{q}-x_0\right|\ge\frac{A}{q^n}$；
  - (b) 证 Liouville 常数 $L=\sum_{k=1}^\infty\frac{1}{10^{k!}}$ 是超越数；
  - (c) 证所有代数数构成可数集，从而超越数集不可数。

<details>
<summary>展开破题提示</summary>

用多项式在根附近下界估计，构造快速逼近反证超越性。

</details>

<details>
<summary>展开解答</summary>

- **题 9(a)（Liouville 不等式）**：因 $P$ 最低次且 $x_0$ 无理，故 $P(p/q)\neq 0$；又 $q^n P(p/q)$ 为非零整数，故 $|P(p/q)|\ge 1/q^n$。另一方面由 Lagrange 中值定理，存在 $\xi\in[x_0-1,x_0+1]$ 使 $|P(p/q)|=|P(p/q)-P(x_0)|=|P'(\xi)|\cdot\left|\frac{p}{q}-x_0\right| \le M\left|\frac{p}{q}-x_0\right|$（$M=\max_{[x_0-1,x_0+1]}|P'| > 0$）。联立得 $\left|\frac{p}{q}-x_0\right| \ge \frac{1/M}{q^n}$。

- **题 9(b)（证 $\sum_{k=1}^\infty 10^{-k!}$ 超越）**：若 $L$ 为 $n$ 次代数数（显然 $L$ 无理因不循环），取部分和 $\frac{p_m}{q_m}=\sum_{k=1}^m 10^{-k!}$，这里 $q_m=10^{m!}$。则
  $$0 < L - \frac{p_m}{q_m} = \sum_{k=m+1}^\infty 10^{-k!} < \frac{2}{10^{(m+1)!}} = \frac{2}{q_m^{m+1}}.$$
  当 $m$ 充分大（$m+1>n$ 且 $q_m^{m+1-n}>2/A$）时有 $|L-p_m/q_m| < A/q_m^n$，与 Liouville 不等式矛盾。故 $L$ 必为超越数。

- **题 9(c)**：按次数 $n$ 与系数绝对值之和 $H=|a_0|+\cdots+|a_n|$ 枚举，每个 $(n,H)$ 仅对应有限个整系数多项式，每个多项式至多 $n$ 个根；可数个有限集之并仍可数，故代数数集可数。因 $\mathbb{R}$ 不可数，故超越数集不可数。

</details>

#### 程三 习题 14.5 · 题 2–5, 7–8（练习）（`CHENG3-P-14.5-QREM` · 习题 · 同构备查 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58） ｜ 同源精刷母题：`CHENG3-P-14.5-Q2`*

- **题 2–5, 7–8**：验证 Dedekind 分割的加法、乘法、逆元、单位元 $\alpha\cdot 1^*=\alpha$ 及序同构 $x\le y\iff \alpha_x\subseteq\alpha_y$。

<details>
<summary>展开解答</summary>

**证明.** 回顾 Dedekind 分割（下集型）的定义：非空真子集 $\alpha \subsetneq \mathbb{Q}$ 称为一个 Dedekind 分割，若满足：
(I) $\alpha \neq \varnothing$ 且 $\alpha \neq \mathbb{Q}$；
(II) 下闭性：若 $p \in \alpha$，$q \in \mathbb{Q}$ 且 $q < p$，则 $q \in \alpha$；
(III) 无最大元：对任意 $p \in \alpha$，存在 $r \in \alpha$ 使得 $p < r$。
全体 Dedekind 分割构成的集合记为 $\mathbb{R}$，其序关系定义为 $\alpha \leq \beta \iff \alpha \subseteq \beta$（严格序 $\alpha < \beta \iff \alpha \subsetneq \beta$）。对有理数 $x \in \mathbb{Q}$，定义有理分割 $\alpha_x = \{q \in \mathbb{Q} \mid q < x\}$，特别记 $0^* = \alpha_0$，$1^* = \alpha_1$。以下逐项验证各性质。

**(1) 序同构 $x \leq y \iff \alpha_x \subseteq \alpha_y$（$x, y \in \mathbb{Q}$）.**
先验证 $\alpha_x$ 是分割：$x - 1 \in \alpha_x$ 且 $x \notin \alpha_x$，故 (I) 成立；若 $p \in \alpha_x$ 且 $q < p$，则 $q < p < x$，故 $q \in \alpha_x$，(II) 成立；若 $p \in \alpha_x$，取 $r = \frac{p + x}{2} \in \mathbb{Q}$，则 $p < r < x$，故 $r \in \alpha_x$，(III) 成立。
- 若 $x \leq y$，则对任意 $q \in \alpha_x$ 有 $q < x \leq y$，即 $q \in \alpha_y$，故 $\alpha_x \subseteq \alpha_y$。
- 反之，若 $\alpha_x \subseteq \alpha_y$，假设 $x > y$，则 $y \in \alpha_x$，从而 $y \in \alpha_y$，即 $y < y$，矛盾。故必有 $x \leq y$。

**(2) 加法的封闭性、交换律、结合律、零元与加法逆元.**
对 $\alpha, \beta \in \mathbb{R}$，定义 $\alpha + \beta = \{r + s \mid r \in \alpha, \, s \in \beta\}$。
- **封闭性（$\alpha + \beta \in \mathbb{R}$）**：
  (I) 因 $\alpha, \beta$ 非空，故 $\alpha + \beta \neq \varnothing$。任取 $r_0 \in \mathbb{Q} \setminus \alpha$，$s_0 \in \mathbb{Q} \setminus \beta$，由下闭性对任意 $r \in \alpha, s \in \beta$ 均有 $r < r_0$、$s < s_0$，故 $r + s < r_0 + s_0$，从而 $r_0 + s_0 \notin \alpha + \beta$，即 $\alpha + \beta \neq \mathbb{Q}$。
  (II) 若 $p = r + s \in \alpha + \beta$（$r \in \alpha, s \in \beta$）且 $q < p$，则 $q - r < p - r = s$，故 $q - r \in \beta$，从而 $q = r + (q - r) \in \alpha + \beta$。
  (III) 若 $p = r + s \in \alpha + \beta$，由 $\alpha$ 无最大元，存在 $r' \in \alpha$ 使得 $r' > r$，于是 $r' + s \in \alpha + \beta$ 且 $r' + s > p$。
- **交换律与结合律**：直接由有理数加法的交换律与结合律可得
  $$
  \alpha + \beta = \{r + s \mid r \in \alpha, \, s \in \beta\} = \{s + r \mid s \in \beta, \, r \in \alpha\} = \beta + \alpha,
  $$
  $$
  (\alpha + \beta) + \gamma = \{(r + s) + t \mid r \in \alpha, \, s \in \beta, \, t \in \gamma\} = \alpha + (\beta + \gamma).
  $$
- **加法零元 $\alpha + 0^* = \alpha$**：
  若 $r \in \alpha, s \in 0^*$，则 $s < 0$，故 $r + s < r \in \alpha$，由下闭性得 $r + s \in \alpha$，于是 $\alpha + 0^* \subseteq \alpha$。反之，任取 $p \in \alpha$，由 $\alpha$ 无最大元存在 $r \in \alpha$ 使得 $r > p$，令 $s = p - r < 0$，则 $s \in 0^*$ 且 $p = r + s \in \alpha + 0^*$，于是 $\alpha \subseteq \alpha + 0^*$。故 $\alpha + 0^* = \alpha$。
- **加法逆元 $-\alpha$**：
  定义 $-\alpha = \{p \in \mathbb{Q} \mid \text{存在 } r \in \mathbb{Q} \setminus \alpha \text{ 使得 } r < -p\}$。
  先证 $-\alpha \in \mathbb{R}$：(I) 取 $s \notin \alpha$，令 $p = -s - 1$，则 $s < s + 1 = -p$，故 $p \in -\alpha$；取 $q \in \alpha$，对一切 $r < -(-q) = q$ 均有 $r \in \alpha$，故 $-q \notin -\alpha$。(II) 若 $p \in -\alpha$ 且 $q < p$，则存在 $r \notin \alpha$ 满足 $r < -p < -q$，故 $q \in -\alpha$。(III) 若 $p \in -\alpha$，取 $r \notin \alpha$ 使得 $r < -p$，令 $p' = \frac{p - r}{2} \in \mathbb{Q}$，则 $p' > p$ 且 $-p' = \frac{r - p}{2} > r$，故 $p' \in -\alpha$。
  再证 $\alpha + (-\alpha) = 0^*$：若 $r \in \alpha$ 且 $p \in -\alpha$，则存在 $s \notin \alpha$ 使得 $s < -p$，因 $r \in \alpha$ 而 $s \notin \alpha$，必有 $r < s < -p$，故 $r + p < 0$，即 $\alpha + (-\alpha) \subseteq 0^*$。反之，任取 $w \in 0^*$（即 $w < 0$），令 $h = -\frac{w}{2} > 0$。任取 $q_0 \in \alpha$，$u_0 \notin \alpha$，由有理数的阿基米德性质存在正整数 $N$ 使得 $q_0 + Nh > u_0$，故 $q_0 + Nh \notin \alpha$。从而非空有限集 $\{n \in \mathbb{Z}_{\geq 0} \mid q_0 + nh \in \alpha\}$ 有最大元 $m$。记 $r = q_0 + mh \in \alpha$，则 $r + h \notin \alpha$。令 $p = w - r = -r - 2h$，则 $-p = r + 2h > r + h$，故 $p \in -\alpha$，且 $r + p = w \in \alpha + (-\alpha)$，从而 $0^* \subseteq \alpha + (-\alpha)$。故 $\alpha + (-\alpha) = 0^*$。

**(3) 乘法的封闭性、运算律、单位元 $\alpha \cdot 1^* = \alpha$ 与乘法逆元.**
先对正分割 $\alpha > 0^*, \beta > 0^*$ 定义
$$
\alpha \cdot \beta = \{p \in \mathbb{Q} \mid p \leq 0\} \cup \{rs \mid r \in \alpha, \, s \in \beta, \, r > 0, \, s > 0\}.
$$
- **正分割乘法的封闭性**：
  (I) 因 $\alpha, \beta > 0^*$，存在正有理数 $r \in \alpha, s \in \beta$，故 $rs > 0$ 且 $rs \in \alpha \cdot \beta$（进而 $\alpha \cdot \beta > 0^*$）；取 $r_0 \notin \alpha, s_0 \notin \beta$，则 $r_0, s_0 > 0$，对任意正的 $r \in \alpha, s \in \beta$ 均有 $rs < r_0 s_0$，故 $r_0 s_0 \notin \alpha \cdot \beta$。
  (II) 设 $p \in \alpha \cdot \beta$ 且 $q < p$。若 $q \leq 0$，则 $q \in \alpha \cdot \beta$；若 $q > 0$，则 $p > 0$，可写为 $p = rs$（$r \in \alpha, s \in \beta, r, s > 0$），令 $s' = \frac{q}{r} \in \mathbb{Q}$，则 $0 < s' < \frac{p}{r} = s$，故 $s' \in \beta$，于是 $q = rs' \in \alpha \cdot \beta$。
  (III) 设 $p \in \alpha \cdot \beta$。若 $p \leq 0$，则任意正的 $rs \in \alpha \cdot \beta$ 均满足 $rs > p$；若 $p = rs > 0$（$r \in \alpha, s \in \beta, r, s > 0$），取 $r' \in \alpha$ 使得 $r' > r$，则 $r's \in \alpha \cdot \beta$ 且 $r's > p$。
- **一般分割的乘法定义与运算律**：
  记 $|\alpha| = \alpha$（$\alpha \geq 0^*$），$|\alpha| = -\alpha$（$\alpha < 0^*$）。规定：若 $\alpha = 0^*$ 或 $\beta = 0^*$，则 $\alpha \cdot \beta = 0^*$；若 $\alpha, \beta$ 同号，则 $\alpha \cdot \beta = |\alpha| \cdot |\beta|$；若 $\alpha, \beta$ 异号，则 $\alpha \cdot \beta = -(|\alpha| \cdot |\beta|)$。由有理数乘法的交换律与结合律，立得正分割乘法满足交换律与结合律，按符号规则推广即对全体 $\mathbb{R}$ 成立。对正分割 $\alpha, \beta, \gamma > 0^*$，由分配律验证：若 $p = r(s + t) \in \alpha(\beta + \gamma)$（$r \in \alpha, r > 0, s \in \beta, t \in \gamma, s + t > 0$），因 $r > 0$ 且 $\beta, \gamma > 0^*$，总有 $rs \in \alpha\beta$、$rt \in \alpha\gamma$（即使其中之一非正亦属于对应正分割），故 $p = rs + rt \in \alpha\beta + \alpha\gamma$；反之若 $p = u + v \in \alpha\beta + \alpha\gamma$ 且 $p > 0$，若 $u \leq 0$ 则 $v = r_2 t_2 > 0$（$r_2 \in \alpha, t_2 \in \gamma$ 为正），此时 $\frac{u}{r_2} \leq 0 \in \beta$，故 $p = r_2\left(\frac{u}{r_2} + t_2\right) \in \alpha(\beta + \gamma)$；若 $u = r_1 s_1 > 0$ 且 $v = r_2 t_2 > 0$，取 $r = \max(r_1, r_2) \in \alpha$，则 $0 < \frac{r_1}{r}s_1 \leq s_1$（故属于 $\beta$）且 $0 < \frac{r_2}{r}t_2 \leq t_2$（故属于 $\gamma$），于是 $u + v = r\left(\frac{r_1}{r}s_1 + \frac{r_2}{r}t_2\right) \in \alpha(\beta + \gamma)$。结合符号规则即可得一般情形的分配律。
- **乘法单位元 $\alpha \cdot 1^* = \alpha$**：
  当 $\alpha > 0^*$ 时：任取 $p \in \alpha \cdot 1^*$，若 $p \leq 0$，则因 $\alpha > 0^*$ 有 $p \in \alpha$；若 $p > 0$，则 $p = rs$（$r \in \alpha, r > 0, 0 < s < 1$），故 $p < r \in \alpha$，即 $p \in \alpha$，从而 $\alpha \cdot 1^* \subseteq \alpha$。反之，任取 $p \in \alpha$，若 $p \leq 0$，则 $p \in \alpha \cdot 1^*$；若 $p > 0$，取 $r \in \alpha$ 使得 $r > p$，令 $s = \frac{p}{r} \in \mathbb{Q}$，则 $0 < s < 1$（即 $s \in 1^*$），故 $p = rs \in \alpha \cdot 1^*$，从而 $\alpha \subseteq \alpha \cdot 1^*$。于是 $\alpha \cdot 1^* = \alpha$。
  当 $\alpha = 0^*$ 时，由定义 $0^* \cdot 1^* = 0^*$。
  当 $\alpha < 0^*$ 时，$-\alpha > 0^*$，且由加法逆元的唯一性知 $-(-\alpha) = \alpha$，故 $\alpha \cdot 1^* = -((-\alpha) \cdot 1^*) = -(-\alpha) = \alpha$。
  因此对一切 $\alpha \in \mathbb{R}$ 均有 $\alpha \cdot 1^* = \alpha$。
- **乘法逆元 $\alpha^{-1}$（$\alpha \neq 0^*$）**：
  先设 $\alpha > 0^*$，定义
  $$
  \alpha^{-1} = \{p \in \mathbb{Q} \mid p \leq 0\} \cup \left\{p \in \mathbb{Q} \;\middle|\; p > 0 \text{ 且存在 } r \in \mathbb{Q} \setminus \alpha \text{ 使得 } r < \frac{1}{p}\right\}.
  $$
  先证 $\alpha^{-1} \in \mathbb{R}$ 且 $\alpha^{-1} > 0^*$：(I) 取 $r_0 \notin \alpha$（则 $r_0 > 0$），令 $p = \frac{1}{r_0 + 1} > 0$，有 $\frac{1}{p} = r_0 + 1 > r_0$，故 $p \in \alpha^{-1}$（从而 $\alpha^{-1} > 0^*$）；取正有理数 $q \in \alpha$，对一切 $r < \frac{1}{1/q} = q$ 均有 $r \in \alpha$，故 $\frac{1}{q} \notin \alpha^{-1}$。(II) 设 $p \in \alpha^{-1}$ 且 $q < p$，若 $q \leq 0$ 则 $q \in \alpha^{-1}$；若 $q > 0$，则存在 $r \notin \alpha$ 使得 $r < \frac{1}{p} < \frac{1}{q}$，故 $q \in \alpha^{-1}$。(III) 设 $p \in \alpha^{-1}$，若 $p \leq 0$ 则存在正元素大于 $p$；若 $p > 0$，取 $r \notin \alpha$ 使得 $0 < r < \frac{1}{p}$，令 $p' = \frac{2}{r + 1/p} \in \mathbb{Q}$，则 $r < \frac{1}{p'} = \frac{r + 1/p}{2} < \frac{1}{p}$，故 $p' > p$ 且 $p' \in \alpha^{-1}$。
  再证 $\alpha \cdot \alpha^{-1} = 1^*$：
  任取 $w \in \alpha \cdot \alpha^{-1}$，若 $w \leq 0$ 则 $w \in 1^*$；若 $w > 0$，则 $w = sp$（$s \in \alpha, p \in \alpha^{-1}, s, p > 0$），于是存在 $r \notin \alpha$ 使得 $r < \frac{1}{p}$，因 $s \in \alpha$ 而 $r \notin \alpha$，必有 $s < r < \frac{1}{p}$，故 $w = sp < 1$，即 $w \in 1^*$，从而 $\alpha \cdot \alpha^{-1} \subseteq 1^*$。
  反之，任取 $w \in 1^*$，若 $w \leq 0$ 则 $w \in \alpha \cdot \alpha^{-1}$；若 $0 < w < 1$，令 $\lambda = \frac{1 + 1/w}{2} \in \mathbb{Q}$，则 $1 < \lambda < \frac{1}{w}$，即 $\lambda w < 1$。取正有理数 $s_0 \in \alpha$ 及 $u_0 \notin \alpha$，由伯努利不等式 $\lambda^n = (1 + (\lambda - 1))^n \geq 1 + n(\lambda - 1) \to +\infty$，存在正整数 $M$ 使得 $s_0 \lambda^M > u_0$，从而 $s_0 \lambda^M \notin \alpha$。因此非空有限集 $\{n \in \mathbb{Z}_{\geq 0} \mid s_0 \lambda^n \in \alpha\}$ 有最大元 $m$。令 $s = s_0 \lambda^m \in \alpha$（$s > 0$），则 $r = s\lambda \notin \alpha$。再令 $p = \frac{w}{s} > 0$，则
  $$
  \frac{1}{p} = \frac{s}{w} = \frac{r}{\lambda w} > r,
  $$
  故 $p \in \alpha^{-1}$，且 $sp = w \in \alpha \cdot \alpha^{-1}$，从而 $1^* \subseteq \alpha \cdot \alpha^{-1}$。故 $\alpha \cdot \alpha^{-1} = 1^*$。
  最后当 $\alpha < 0^*$ 时，$-\alpha > 0^*$，定义 $\alpha^{-1} = -((-\alpha)^{-1}) < 0^*$，则按符号规则有 $\alpha \cdot \alpha^{-1} = (-\alpha) \cdot (-\alpha)^{-1} = 1^*$。

</details>
