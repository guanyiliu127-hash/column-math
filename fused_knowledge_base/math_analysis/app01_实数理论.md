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

### 二、例题与习题（共 9 条）

#### 程三 习题 14.2 · 题 2–3（`CHENG3-P-14.2-Q1` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

(2) 证任意实数可用全非整数的有理 Cauchy 列表示；(3) 能被整数 Cauchy 列表示的实数是什么？

<details>
<summary>展开解答</summary>

(2) 取原代表列 $\{r_k\}$，若 $r_k\in\mathbb{Z}$ 则改为 $r_k+\frac{1}{k+1}\notin\mathbb{Z}$，差 $\to 0$ 故等价；(3) **恰为整数集 $\mathbb{Z}$**。（整数 Cauchy 列取 $n=2$ 知从某项起 $|x_k-x_l|<1/2 \Rightarrow$ 恒为常整数）。

</details>

#### 程三 习题 14.2 · 题 4（`CHENG3-P-14.2-Q2` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

证两有理 Cauchy 列的交错混合列 $x_1,y_1,x_2,y_2,\dots$ 为 Cauchy 列 $\iff \{x_n\}\sim\{y_n\}$。

<details>
<summary>展开解答</summary>

若混合列为 Cauchy 列，则 $|x_k-y_k|<1/n\;(k\ge N)$ 即等价；反之由三角不等式 $|x_k-y_l|\le |x_k-x_l|+|x_l-y_l|<1/n$ 证混合列为 Cauchy 列。

</details>

#### 程三 习题 14.2 · 题 6–7, 9（`CHENG3-P-14.2-Q3` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

(6) 正有理 Cauchy 列能否与负有理 Cauchy 列等价？(7) 证代表同一实数的有理 Cauchy 列集合不可数；(9) 证代表不同实数 $x,y$ 的等价类 $A,B$ 等势。

<details>
<summary>展开解答</summary>

(6) **可以**正数 $1/n$ 与负数 $-1/n$ 均代表实数 $0$（注意：这不矛盾于定理 14.2.11，因为“正实数”要求 $x_j\ge 1/m$ 远离零，而非仅仅 $x_j>0$）；(7) 若 $\{x_n\}$ 代表 $x$，则对任意 $\{\varepsilon_n\}\in\{0,1\}^{\mathbb{N}}$，列 $\{x_n+\frac{\varepsilon_n}{n}\}$ 皆代表 $x$ 且两两不同，基数 $\ge 2^{\aleph_0}$ 不可数；(9) 映射 $\{x_n\}\mapsto\{x_n+(y_n-x_n^0)\}$（平移加上 $y-x$ 的固定代表列）即为 $A\to B$ 的双射。

</details>

#### 程三 习题 14.2 · 题 10–13（`CHENG3-P-14.2-Q4` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

对任意 $x\in\mathbb{R}$，证存在代表 $x$ 的有理 Cauchy 列满足 (10) $x_n<x$；(11) 严格递增 $x_n<x_{n+1}$；(13) 当 $x>0$ 时各项形如 $p^2/q^2\;(p,q\in\mathbb{Z})$。

<details>
<summary>展开解答</summary>

(10) 取 $x_n\in(x-\frac{1}{n}, x)\cap\mathbb{Q}$；(11) 归纳取 $x_1<x$，设已得 $x_n<x$，取 $x_{n+1}\in(\max\{x_n, x-\frac{1}{n+1}\}, x)\cap\mathbb{Q}$；(13) 取代表 $\sqrt{x}>0$ 的有理 Cauchy 列 $\{r_n\}$，则 $\{r_n^2\}$ 代表 $x$ 且每项形如 $p^2/q^2$。

</details>

#### 程三 习题 14.2 · 题 17–18（离散 Hardy-Landau 不等式）（`CHENG3-P-14.2-Q5` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.2（PDF p.27–28）*

设 $a_j>0,\; A_n=\frac{a_1+\cdots+a_n}{n},\; p>1$，先证 $\sum_{n=1}^m A_n^p \le \frac{p}{p-1}\sum_{n=1}^m A_n^{p-1}a_n$，再证 $\sum_{n=1}^m \left(\frac{a_1+\cdots+a_n}{n}\right)^p \le \left(\frac{p}{p-1}\right)^p \sum_{n=1}^m a_n^p$。

<details>
<summary>展开解答</summary>

- **题 17**：由 $a_n = n A_n - (n-1)A_{n-1}\;(A_0=0)$，变形：
    $$A_n^p - \frac{p}{p-1}A_n^{p-1}a_n = A_n^p\left(1-\frac{np}{p-1}\right) + \frac{p(n-1)}{p-1}A_n^{p-1}A_{n-1}.$$
    对最后一项用 Young 不等式 $u^{p-1}v \le \frac{p-1}{p}u^p + \frac{1}{p}v^p$，得
    $$\frac{p(n-1)}{p-1}A_n^{p-1}A_{n-1} \le (n-1)A_n^p + \frac{n-1}{p-1}A_{n-1}^p.$$
    代入化简得 $A_n^p - \frac{p}{p-1}A_n^{p-1}a_n \le \frac{1}{p-1}\left[(n-1)A_{n-1}^p - n A_n^p\right]$。从 $n=1$ 到 $m$ 累加裂项相消得 $\le -\frac{m}{p-1}A_m^p \le 0$，即证题 17。
  - **题 18**：对题 17 右端用 Hölder 不等式（共轭指数 $q=\frac{p}{p-1}, p$）：$\sum A_n^p \le \frac{p}{p-1}(\sum A_n^p)^{(p-1)/p}(\sum a_n^p)^{1/p}$，两边同除 $(\sum A_n^p)^{(p-1)/p}$ 再 $p$ 次方即得 Hardy-Landau 不等式。

</details>

#### 程三 习题 14.5 · 题 1（`CHENG3-P-14.5-Q1` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

证不能表为有限小数的有理数 $a$ 的无限十进小数表示必循环。

<details>
<summary>展开解答</summary>

设 $a=p/q\;(q>0)$，作长除法每步余数必落于有限集 $\{1,2,\dots,q-1\}$，至多 $q$ 步内必出现重复余数，此后商数字严格周期循环。

</details>

#### 程三 习题 14.5 · 题 6（分割集合的并集与确界存在性）（`CHENG3-P-14.5-Q2` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

设 $A\subset\mathbb{R}$，证 $\bigcup_{x\in A}\alpha_x$ 要么是一个 Dedekind 分割，要么是整个 $\mathbb{Q}$。

<details>
<summary>展开解答</summary>

记 $\beta=\bigcup_{x\in A}\alpha_x$。显然 $\beta\neq\varnothing$，向下封闭且无最大元（若 $r\in\beta$ 则 $r\in\alpha_x$，取 $r'>r$ 在 $\alpha_x\subset\beta$ 中）。故若 $\beta\neq\mathbb{Q}$（等价于 $A$ 有上界），则 $\beta$ 恰为 Dedekind 分割，且 $\beta$ 即为 $A$ 的**上确界**。（这正是利用 Dedekind 分割证明确界存在定理的关键步骤。）

</details>

#### 程三 习题 14.5 · 题 9（Liouville 定理与历史上第一个超越数）（`CHENG3-P-14.5-Q3` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

- (a) 设 $x_0$ 是 $n$ 次不可约整系数多项式 $P(x)$ 的无理实根，证存在常数 $A>0$ 使对任意 $p/q\in[x_0-1,x_0+1]\cap\mathbb{Q}$ 成立 **Liouville 不等式** $\left|\frac{p}{q}-x_0\right|\ge\frac{A}{q^n}$；
  - (b) 证 Liouville 常数 $L=\sum_{k=1}^\infty\frac{1}{10^{k!}}$ 是超越数；
  - (c) 证所有代数数构成可数集，从而超越数集不可数。

<details>
<summary>展开解答</summary>

- **题 9(a)（Liouville 不等式）**：因 $P$ 最低次且 $x_0$ 无理，故 $P(p/q)\neq 0$；又 $q^n P(p/q)$ 为非零整数，故 $|P(p/q)|\ge 1/q^n$。另一方面由 Lagrange 中值定理，存在 $\xi\in[x_0-1,x_0+1]$ 使 $|P(p/q)|=|P(p/q)-P(x_0)|=|P'(\xi)|\cdot\left|\frac{p}{q}-x_0\right| \le M\left|\frac{p}{q}-x_0\right|$（$M=\max_{[x_0-1,x_0+1]}|P'| > 0$）。联立得 $\left|\frac{p}{q}-x_0\right| \ge \frac{1/M}{q^n}$。

- **题 9(b)（证 $\sum_{k=1}^\infty 10^{-k!}$ 超越）**：若 $L$ 为 $n$ 次代数数（显然 $L$ 无理因不循环），取部分和 $\frac{p_m}{q_m}=\sum_{k=1}^m 10^{-k!}$，这里 $q_m=10^{m!}$。则
  $$0 < L - \frac{p_m}{q_m} = \sum_{k=m+1}^\infty 10^{-k!} < \frac{2}{10^{(m+1)!}} = \frac{2}{q_m^{m+1}}.$$
  当 $m$ 充分大（$m+1>n$ 且 $q_m^{m+1-n}>2/A$）时有 $|L-p_m/q_m| < A/q_m^n$，与 Liouville 不等式矛盾。故 $L$ 必为超越数。

- **题 9(c)**：按次数 $n$ 与系数绝对值之和 $H=|a_0|+\cdots+|a_n|$ 枚举，每个 $(n,H)$ 仅对应有限个整系数多项式，每个多项式至多 $n$ 个根；可数个有限集之并仍可数，故代数数集可数。因 $\mathbb{R}$ 不可数，故超越数集不可数。

</details>

#### 程三 习题 14.5 · 题 2–5, 7–8（练习）（`CHENG3-P-14.5-QREM` · 习题 · 强化 · 程艺 · 第三册）
*出处：程艺第三册 习题 14.5（PDF p.58）*

- **题 2–5, 7–8**：验证 Dedekind 分割的加法、乘法、逆元、单位元 $\alpha\cdot 1^*=\alpha$ 及序同构 $x\le y\iff \alpha_x\subseteq\alpha_y$。

<details>
<summary>展开解答</summary>

以上小题在原书精选汇编中仅收录题干或已将核心提示融入题目条件，建议结合本节核心定理独立推导，或点击本条目的 PDF 页码直达原书核对。

</details>
