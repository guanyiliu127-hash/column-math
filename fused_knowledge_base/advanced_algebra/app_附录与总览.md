---
subject: advanced_algebra
schema_version: 2.0.0
chapter_number: 0
title: "附录一至附录四（连加号、整数可除性、代数基本定理、λ-矩阵几何理论）"
main_textbook: "王萼芳、石生明《高等代数》第五版"
book_pages: "293-312"
pdf_pages: "305-324"
knowledge_count: 3
problem_count: 37
total_count: 40
---

# 附录一至附录四（连加号、整数可除性、代数基本定理、λ-矩阵几何理论）

> **主线教材**：王萼芳、石生明《高等代数》第五版 · 书本 p.293-312 · [原 PDF 第 305-324 页](../../%E9%AB%98%E7%AD%89%E4%BB%A3%E6%95%B0%2B%E7%AC%AC%E4%BA%94%E7%89%88%2B%E7%8E%8B%E8%90%BC%E8%8A%B3%28%E7%BC%BA206%2C207%E9%A1%B5%29.pdf)  
> **本章统计**：1 个小节 · 理论条目 3（定理 3） · 题目条目 37（习题 37）  
> **返回导航**：[本学科总纲](INDEX.md) | [融合知识库总览](../README.md)

## 本章导览与跨书对照

汇总王萼芳《高等代数》第五版四大附录的理论内容，重点整理附录四《λ-矩阵与矩阵相似标准形的几何理论》（将线性空间视作 $P[\lambda]$-模，给出 Jordan 标准形、有理标准形与根子空间分解的统一几何证明）。

| 参考教材 / 讲义 | 对应章节与主题 | PDF 页码 | 答案页码 |
| :--- | :--- | :--- | :--- |
| 王萼芳《高等代数》第五版 | 总习题 & 附录一至附录四 | 301-324 | — |

---

## 附录一至附录三要点 & 附录四：矩阵相似标准形的几何理论（书 p.293-312 / PDF p.305-324）

*小节统计：理论 3 · 题目 37*

### 一、理论条目（共 3 条）

#### 定理 A4.1 · 循环子空间分解定理（几何推导 Frobenius 与 Jordan 标准形）（`AA-CORE-A.1-01` · 定理 · 王高代第5版主线）
*出处：书 p.293-312 / PDF p.305-324*

设 $\mathscr{A}$ 为数域 $P$ 上 $n$ 维空间 $V$ 的线性变换，则：
1) $V$ 可分解为若干非零 $\mathscr{A}$-**循环不变子空间**的直和 $V = Z(\alpha_1; \mathscr{A}) \oplus \cdots \oplus Z(\alpha_s; \mathscr{A})$，其零化多项式满足整除链 $d_1(\lambda) \mid d_2(\lambda) \mid \cdots \mid d_s(\lambda)$（恰为 $\lambda E - A$ 的非常数不变因子），此即**有理标准形**的几何构造。
2) 若进一步按初等因子分解为不可约循环子空间直和（在 $\mathbb{C}$ 上为 $(\lambda - \lambda_i)^{e_{ij}}$），对每个循环子空间取 Jordan 链基，即得 **Jordan 标准形**的纯几何证明。

<details>
<summary>展开证明 / 推导</summary>

从抽象代数（主理想整环 PID 上有限生成挠模的结构定理）来看：有限维线性空间 $V$ 配合线性变换 $\mathscr{A}$ 就是一个有限生成 $P[\lambda]$-挠模，不变因子分解与初等因子分解正是 PID 模结构定理的直接特例。

</details>

#### 附录四 一–二（定义 1–3、引理 1–3、定理 3–4） · 附录四：$\mathscr{A}$-矩阵、向量最小多项式与循环子空间分解的等价刻画（`WANG-APP4-AMATRIX` · 定理 · 王高代第5版原书）
*出处：王高代第五版 附录四（PDF p.312, 317–320）*

王高代第五版**附录四**用纯线性代数（无需近世代数模论）给出了有理标准形与 Jordan 标准形的**构造性几何证明**：
1) **$\mathscr{A}$-矩阵（定义 1）**：对 $\lambda$-矩阵 $K(\lambda) = (a_{ij}(\lambda))_{m \times l}$，以线性变换 $\mathscr{A}$ 替换 $\lambda$ 得 $K(\mathscr{A}) = (a_{ij}(\mathscr{A}))_{m \times l}$。因 $P[\mathscr{A}]$ 是交换环，$\mathscr{A}$-矩阵完全满足矩阵加减乘及行列式乘法定理。
2) **向量最小多项式与 $\mathscr{A}$-循环子空间（定义 2–3）**：称零化 $\varepsilon$ 的首一最低次多项式 $d(\lambda)$ 为 $\varepsilon$ 关于 $\mathscr{A}$ 的最小多项式；称 $P[\mathscr{A}]\varepsilon = \{f(\mathscr{A})\varepsilon \mid f \in P[\lambda]\}$ 为 $\mathscr{A}$-循环子空间。
3) **友矩阵等价刻画（引理 1 及推论）**：以下等价：(i) $\mathscr{A}$ 在基 $\varepsilon_0,\dots,\varepsilon_{n-1}$ 下矩阵为友矩阵 $M(d(\lambda))$；(ii) $\varepsilon_0, \mathscr{A}\varepsilon_0,\dots,\mathscr{A}^{n-1}\varepsilon_0$ 是基且 $d(\mathscr{A})\varepsilon_0 = 0$；(iii) $V = P[\mathscr{A}]\varepsilon_0$ 且 $d(\lambda)$ 是 $\varepsilon_0$ 的最小多项式。从而 $\dim(P[\mathscr{A}]\varepsilon_0) = \partial(d(\lambda))$。
4) **Jordan 块等价刻画（引理 2）**：$\mathscr{A}$ 在某基下矩阵为 Jordan 块 $J(\lambda_0, n) \iff V = P[\mathscr{A}]\varepsilon_0$ 且 $(\lambda-\lambda_0)^n$ 是 $\varepsilon_0$ 的最小多项式（对应基为 $\varepsilon_0, (\mathscr{A}-\lambda_0\mathscr{E})\varepsilon_0, \dots, (\mathscr{A}-\lambda_0\mathscr{E})^{n-1}\varepsilon_0$）。
5) **定理 3–4（几何判据）**：$\mathscr{A}$ 有理标准形（复数域上 Jordan 标准形）的存在性等价于 $V$ 可分解为若干 $\mathscr{A}$-循环子空间的直和，各生成元最小多项式依次为全部非常数不变因子 $d_1 \mid d_2 \mid \cdots \mid d_s$（或全部初等因子 $(\lambda-\lambda_i)^{k_i}$）。

<details>
<summary>展开证明 / 推导</summary>

引理 3（直和维数判据）：若 $V = \sum_{i=1}^s P[\mathscr{A}]\eta_i$ 且 $\sum_{i=1}^s \partial(p_i(\lambda)) = \dim V$（$p_i$ 为 $\eta_i$ 最小多项式），则由 $\dim(P[\mathscr{A}]\eta_i) = \partial(p_i)$ 知和必为直和。

</details>

#### 附录四 二（定理 5、引理 4、定理 6 与例 2 构造实算） · 附录四：循环分解定理（有理标准形与 Jordan 标准形的完整构造证明及例 2）（`WANG-APP4-CYCLIC` · 定理 · 王高代第5版原书）
*出处：王高代第五版 附录四（PDF p.320–324）*

**定理 5（循环分解定理 / 有理标准形几何证明）**：对任意数域 $P$ 上 $n$ 维空间 $V$ 的线性变换 $\mathscr{A}$，必有直和分解
$$V = P[\mathscr{A}]\eta_1 \oplus P[\mathscr{A}]\eta_2 \oplus \cdots \oplus P[\mathscr{A}]\eta_s,$$
其中 $\eta_i$ 的最小多项式即 $\mathscr{A}$ 的非常数不变因子 $d_1(\lambda) \mid d_2(\lambda) \mid \cdots \mid d_s(\lambda)$。

**引理 4 & 定理 6（主分解与 Jordan 标准形几何证明）**：若复数域上 $W = P[\mathscr{A}]\eta$ 的最小多项式为 $d(\lambda) = \prod_{i=1}^t (\lambda-\mu_i)^{l_i}$，令 $m_i(\lambda) = d(\lambda)/(\lambda-\mu_i)^{l_i}$ 与 $\xi_i = m_i(\mathscr{A})\eta$，则 $W = \bigoplus_{i=1}^t P[\mathscr{A}]\xi_i$ 且 $\xi_i$ 的最小多项式为 $(\lambda-\mu_i)^{l_i}$；代入定理 5 即得全部初等因子对应的 Jordan 循环基。

**构造性计算法（原书例 2 精华）**：求复方阵 $B$ 的可逆变换 $T$ 使 $T^{-1}BT = J$：
1) 令 $A = B^T$，使 $\mathscr{A}(\varepsilon_1,\dots,\varepsilon_n)^T = A(\varepsilon_1,\dots,\varepsilon_n)^T$，即 $(\mathscr{A}E - \mathscr{E}A)\boldsymbol{\varepsilon} = 0$；
2) 将 $\lambda E - A$ 经初等变换化为 Smith 标准形 $P(\lambda)(\lambda E - A)Q(\lambda) = \operatorname{diag}(1,\dots,1, d_1(\lambda),\dots,d_s(\lambda))$，记录列变换阵 $Q(\lambda)$ 并求 $Q(\lambda)^{-1}$；
3) 令 $(\xi_1,\dots,\xi_{n-s},\eta_1,\dots,\eta_s)^T = Q(\mathscr{A})^{-1}(\varepsilon_1,\dots,\varepsilon_n)^T$，则前 $n-s$ 个必为零，后 $s$ 个 $\eta_1,\dots,\eta_s$ 即为循环生成元。
4) 对每个 $\eta_i$ 按引理 4 乘以 $m_j(\mathscr{A})$ 拆成初等因子生成元，再逐次作用 $(\mathscr{A}-\lambda_0\mathscr{E})^k$ 即得完整 Jordan 基及过渡阵 $T$。（例 2 对 $B = \begin{pmatrix} 0 & -1 & 2 \\ 3 & 8 & -14 \\ 3 & 6 & -10 \end{pmatrix}$ 算得唯一非常数不变因子 $\lambda(\lambda+1)^2$，生成元 $\eta_3 = 2\varepsilon_2+\varepsilon_3$，拆分后得 $T = \begin{pmatrix} 2 & 0 & 2 \\ -6 & 2 & -10 \\ -3 & 2 & -6 \end{pmatrix}$ 与 $J = \operatorname{diag}(0, J(-1, 2))$）

<details>
<summary>展开证明 / 推导</summary>

定理 5 证明要点：在 $P(\lambda)(\lambda E - A)Q(\lambda) = \operatorname{diag}(1,\dots,1,d_1,\dots,d_s)$ 中以 $\mathscr{A}$ 代 $\lambda$ 并作用于 $\boldsymbol{\varepsilon}$，利用 $(\mathscr{A}E - \mathscr{E}A)\boldsymbol{\varepsilon} = 0$ 得 $\operatorname{diag}(1,\dots,1,d_1(\mathscr{A}),\dots,d_s(\mathscr{A})) \cdot Q(\mathscr{A})^{-1}\boldsymbol{\varepsilon} = 0$，立即推出 $\xi_1=\cdots=\xi_{n-s}=0$ 且 $d_i(\mathscr{A})\eta_i = 0$；再由 $\boldsymbol{\varepsilon} = Q(\mathscr{A})(0,\dots,0,\eta_1,\dots,\eta_s)^T$ 知 $V = \sum P[\mathscr{A}]\eta_i$；最后由维数链 $\dim V \le \sum \dim P[\mathscr{A}]\eta_i = \sum \partial(p_i) \le \sum \partial(d_i) = \dim V$ 迫使所有不等号取等，同时证得直和分解与 $p_i = d_i$。

</details>

### 二、题目与解答（共 37 题）

#### 全书总习题 · 题 1（`WANG-P-TOT-01to08-Q1` · 习题 · 同构备查 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

解循环线性方程组 $x_1+x_2=c_1,\; x_2+x_3=c_2,\; \dots,\; x_n+x_1=c_n$（分别讨论 $c_i=0$；$c_i=c\neq 0$；一般 $c_i$）。

<details>
<summary>展开解答</summary>

系数行列式 $|A|=1+(-1)^{n-1}$。**$n$ 为奇数时** $|A|=2\neq 0$ 唯一解：(1) 零解；(2) $x_i = c/2$；(3) $x_1 = \frac{1}{2}\sum_{k=1}^n (-1)^{k-1} c_k$ 及其循环轮换。**$n$ 为偶数时** $\operatorname{rank}(A)=n-1$：(1) $k(1,-1,1,-1,\dots,-1)^T$；(2) $x_{2k-1}=t, x_{2k}=c-t$；(3) 有解 $\iff \sum_{k=1}^n (-1)^{k-1}c_k = 0$，通解 $x_1=t,\; x_k = (-1)^{k-1}t + \sum_{j=1}^{k-1}(-1)^{k-1-j}c_j$。

</details>

#### 全书总习题 · 题 2（`WANG-P-TOT-01to08-Q2` · 习题 · 同构备查 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

解 $2n$ 元方程组 $x_1+\cdots+x_n=1,\; x_2+\cdots+x_{n+1}=2,\; \dots,\; x_{n+1}+\cdots+x_{2n}=n+1$。

<details>
<summary>展开解答</summary>

相邻两式作差得 $x_{n+k} - x_k = 1\;(1\le k\le n)$，故由 $n-1$ 个自由未知量 $x_2,\dots,x_n$ 给全解：$x_1 = 1 - \sum_{j=2}^n x_j,\; x_{n+k} = x_k + 1\;(1\le k\le n)$。

</details>

#### 全书总习题 · 题 3（`WANG-P-TOT-01to08-Q3` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

$a_1,\dots,a_n$ 互异，$A = (a_j^{i-1})_{s\times n}\;(s\le n)$，若 $\alpha=(c_1,\dots,c_n)^T$ 是 $AX=0$ 的非零解，证 $\alpha$ 至少有 $s+1$ 个非零分量。

<details>
<summary>展开破题提示</summary>

取 $s$ 个非零分量列成 Vandermonde 子式，反设非零分量不足 $s$ 导出矛盾。

</details>

<details>
<summary>展开解答</summary>

反证：若 $\alpha$ 至多 $s$ 个非零分量（不妨设为前 $s$ 个），则前 $s$ 列构成 $s\times s$ Vandermonde 阵 $V(a_1,\dots,a_s)$，行列式非零，迫使前 $s$ 个分量全为零，与 $\alpha\neq 0$ 矛盾。

</details>

#### 全书总习题 · 题 4（`WANG-P-TOT-01to08-Q4` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

实方阵 $A, B$，其中 $A$ 对称，若 $A^T B + B^T A$ 正定，证 $A$ 可逆。

<details>
<summary>展开破题提示</summary>

若 $Ax=0$ 则 $x^T(A^TB+B^TA)x=0$，与正定性矛盾。

</details>

<details>
<summary>展开解答</summary>

若 $A$ 不可逆，取实向量 $X\neq 0$ 使 $AX=0$（亦即 $X^T A = 0$ 因 $A$ 对称）。则 $X^T(A^T B + B^T A)X = (AX)^T(BX) + (BX)^T(AX) = 0$，与 $A^T B + B^T A$ 正定矛盾。

</details>

#### 全书总习题 · 题 5（`WANG-P-TOT-01to08-Q5` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

求 $n$ 阶上双对角阵 $A$（主对角 $1,2,\dots,n$，超对角 $1,2,\dots,n-1$）的 Jordan 标准形 $J$ 及可逆阵 $C$ 使 $C^{-1}AC=J$。

<details>
<summary>展开破题提示</summary>

特征值互异故可对角化，用差商构造 $C$ 使 $AC=CJ$。

</details>

<details>
<summary>展开解答</summary>

特征值 $1,2,\dots,n$ 互异，故 $J = \operatorname{diag}(1,2,\dots,n)$。解 $(A - kE)v=0$ 得第 $k$ 个特征向量 $v_i = C_{k-1}^{i-1}\;(1\le i\le k)$、$v_i=0\;(i>k)$，即 $C = (C_{j-1}^{i-1})_{n\times n}$ 为上三角 Pascal 矩阵。

</details>

#### 全书总习题 · 题 6（`WANG-P-TOT-01to08-Q6` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

$\beta_1,\dots,\beta_m$ 线性相关但任意 $m-1$ 个皆线性无关，证若 $\sum b_j\beta_j=0$ 则系数全为零或全非零，且后情下与另一组关系 $\sum c_j\beta_j=0$ 成比例。

<details>
<summary>展开破题提示</summary>

由极小相关性得任意两关系向量成比例，再比较系数得全零或全非零。

</details>

<details>
<summary>展开解答</summary>

若有 $b_k=0$ 而非全零，则其余 $m-1$ 个向量线性相关，矛盾。故非全零即全非零。若有另一非零关系 $\sum c_j\beta_j=0$，令 $d_j = c_j - \frac{c_1}{b_1}b_j$，则 $d_1=0$ 且 $\sum d_j\beta_j=0$，由前证必有 $d_j=0\;(\forall j)$，即成比例。

</details>

#### 全书总习题 · 题 7（欧氏空间钝角向量上界 $n+1$）（`WANG-P-TOT-01to08-Q7` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

$\alpha\neq 0$，$(\alpha_i,\alpha_j)\le 0\;(i\neq j)$ 且 $(\alpha_i,\alpha)>0$，证：1) $\alpha_1,\dots,\alpha_p$ 线性无关；2) $n$ 维欧氏空间中两两夹角均 $>\frac{\pi}{2}$ 的向量至多 $n+1$ 个。

<details>
<summary>展开破题提示</summary>

对 $\alpha$ 作内积得线性无关性，再用归纳与超平面分割证上界。

</details>

<details>
<summary>展开解答</summary>

1) 设 $\sum_{i=1}^p c_i\alpha_i = 0$，移项使系数非负：$\sum_{i\in I} a_i\alpha_i = \sum_{j\in J} b_j\alpha_j =: \gamma\;(a_i,b_j\ge 0,\; I\cap J=\varnothing)$。则 $(\gamma,\gamma) = \sum_{i\in I, j\in J} a_i b_j (\alpha_i,\alpha_j) \le 0 \implies \gamma = 0$。再与 $\alpha$ 作内积：$0 = (\gamma,\alpha) = \sum_{i\in I} a_i(\alpha_i,\alpha)$，由 $(\alpha_i,\alpha)>0$ 得所有 $a_i=0$，同理所有 $b_j=0$，线性无关。

  2) 若有 $m$ 个两两钝角向量 $\beta_1,\dots,\beta_m$，取 $\alpha = -\beta_m \neq 0$，则对 $i=1,\dots,m-1$ 有 $(\beta_i,\alpha) = -(\beta_i,\beta_m) > 0$ 且 $(\beta_i,\beta_j) < 0\;(i\neq j)$，由 (1) 知 $\beta_1,\dots,\beta_{m-1}$ 线性无关，故 $m-1 \le n \implies m \le n+1$。

</details>

#### 全书总习题 · 题 8（`WANG-P-TOT-01to08-Q8` · 习题 · 进阶拔高 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 1–8（PDF p.301–302）*

证明向量组替换定理。

<details>
<summary>展开破题提示</summary>

用线性表示与无关性逐步替换，归纳于向量个数。

</details>

<details>
<summary>展开解答</summary>

**证明.** 向量组替换定理的完整表述为：设向量组 $\alpha_{1},\alpha_{2},\dots,\alpha_{r}$ 线性无关，且可由向量组 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 线性表出，则必有 $r\leq s$，并且适当调整 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 的次序后，可用 $\alpha_{1},\alpha_{2},\dots,\alpha_{r}$ 替换 $\beta_{1},\beta_{2},\dots,\beta_{r}$，使得新向量组 $\alpha_{1},\alpha_{2},\dots,\alpha_{r},\beta_{r+1},\dots,\beta_{s}$ 与原向量组 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 等价（当 $r=s$ 时，新向量组即为 $\alpha_{1},\alpha_{2},\dots,\alpha_{s}$）。

下面对 $r$ 施用数学归纳法证明。

**第一步（$r=1$ 的情形）. **
因为 $\alpha_{1}$ 线性无关，故 $\alpha_{1}\neq 0$。又因为 $\alpha_{1}$ 可由 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 线性表出，所以存在数 $c_{1},c_{2},\dots,c_{s}$ 使得
$$\alpha_{1}=c_{1}\beta_{1}+c_{2}\beta_{2}+\cdots+c_{s}\beta_{s}.$$
若 $c_{1}=c_{2}=\cdots=c_{s}=0$，则 $\alpha_{1}=0$，矛盾，故至少有一个系数非零，这也保证了 $s\geq 1$。适当调整 $\beta_{1},\dots,\beta_{s}$ 的次序，不妨设 $c_{1}\neq 0$，于是解出
$$\beta_{1}=\frac{1}{c_{1}}\alpha_{1}-\frac{c_{2}}{c_{1}}\beta_{2}-\cdots-\frac{c_{s}}{c_{1}}\beta_{s}.$$
由此可知，$\beta_{1}$ 及 $\beta_{2},\dots,\beta_{s}$ 均可由 $\alpha_{1},\beta_{2},\dots,\beta_{s}$ 线性表出；反之，$\alpha_{1}$ 及 $\beta_{2},\dots,\beta_{s}$ 均可由 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 线性表出。因此向量组 $\alpha_{1},\beta_{2},\dots,\beta_{s}$ 与 $\beta_{1},\beta_{2},\dots,\beta_{s}$ 等价，结论对 $r=1$ 成立。

**第二步（归纳假设与归纳递推）. **
假设定理对 $r=k-1$（$k\geq 2$）成立，现证对 $r=k$ 也成立。设 $\alpha_{1},\dots,\alpha_{k-1},\alpha_{k}$ 线性无关且可由 $\beta_{1},\dots,\beta_{s}$ 线性表出，则其部分组 $\alpha_{1},\dots,\alpha_{k-1}$ 同样线性无关且可由 $\beta_{1},\dots,\beta_{s}$ 线性表出。由归纳假设，必有 $k-1\leq s$，且适当调整 $\beta_{1},\dots,\beta_{s}$ 的次序后，向量组
$$\alpha_{1},\dots,\alpha_{k-1},\beta_{k},\dots,\beta_{s}$$
与 $\beta_{1},\dots,\beta_{s}$ 等价。

因为 $\alpha_{k}$ 可由 $\beta_{1},\dots,\beta_{s}$ 线性表出，由线性表出关系的传递性，$\alpha_{k}$ 也可由 $\alpha_{1},\dots,\alpha_{k-1},\beta_{k},\dots,\beta_{s}$ 线性表出，即存在数 $a_{1},\dots,a_{k-1}$ 与 $b_{k},\dots,b_{s}$ 使得
$$\alpha_{k}=\sum_{i=1}^{k-1}a_{i}\alpha_{i}+\sum_{j=k}^{s}b_{j}\beta_{j}.$$
此时必有 $k\leq s$ 且 $b_{k},\dots,b_{s}$ 不全为零：否则若 $s=k-1$（后一项求和为空）或 $b_{k}=\cdots=b_{s}=0$，均有 $\alpha_{k}=\sum_{i=1}^{k-1}a_{i}\alpha_{i}$，与 $\alpha_{1},\dots,\alpha_{k-1},\alpha_{k}$ 线性无关矛盾。

因此 $k\leq s$，且 $b_{k},\dots,b_{s}$ 中至少有一个非零。适当调整 $\beta_{k},\dots,\beta_{s}$ 的次序，不妨设 $b_{k}\neq 0$，由上式解出
$$\beta_{k}=\frac{1}{b_{k}}\alpha_{k}-\sum_{i=1}^{k-1}\frac{a_{i}}{b_{k}}\alpha_{i}-\sum_{j=k+1}^{s}\frac{b_{j}}{b_{k}}\beta_{j}$$
（当 $k=s$ 时，最后一项求和为空）。由此可见，$\beta_{k}$ 可由 $\alpha_{1},\dots,\alpha_{k},\beta_{k+1},\dots,\beta_{s}$ 线性表出，从而向量组 $\alpha_{1},\dots,\alpha_{k-1},\beta_{k},\dots,\beta_{s}$ 可由 $\alpha_{1},\dots,\alpha_{k},\beta_{k+1},\dots,\beta_{s}$ 线性表出；反之，$\alpha_{k}$ 可由 $\alpha_{1},\dots,\alpha_{k-1},\beta_{k},\dots,\beta_{s}$ 线性表出，其余向量均属于该组，故 $\alpha_{1},\dots,\alpha_{k},\beta_{k+1},\dots,\beta_{s}$ 也可由 $\alpha_{1},\dots,\alpha_{k-1},\beta_{k},\dots,\beta_{s}$ 线性表出。于是这两个向量组等价。

由向量组等价关系的传递性，新向量组 $\alpha_{1},\dots,\alpha_{k},\beta_{k+1},\dots,\beta_{s}$ 与原向量组 $\beta_{1},\dots,\beta_{s}$ 等价，结论对 $r=k$ 成立。由数学归纳法，向量组替换定理得证。

</details>

#### 全书总习题 · 题 9（`WANG-P-TOT-09to16-Q1` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

$a_1,\dots,a_n$ 为互异整数，证 $f(x) = \prod_{i=1}^n (x-a_i)^2 + 1$ 在 $\mathbb{Q}[x]$ 中不可约。

<details>
<summary>展开破题提示</summary>

反设分解，代入 $x=a_i$ 得因子取值 $\pm1$，用零点个数与次数矛盾。

</details>

<details>
<summary>展开解答</summary>

若 $f(x) = g(x)h(x)$ 在 $\mathbb{Z}[x]$ 可约（$\partial g, \partial h \ge 1$，首一）。因 $f(x) \ge 1 > 0\;(\forall x\in\mathbb{R})$，故 $g, h$ 无实根且首项正，从而 $g(x)>0, h(x)>0\;(\forall x\in\mathbb{R})$。对每个 $a_i$ 有 $g(a_i)h(a_i)=f(a_i)=1$，结合正整数性立得 $g(a_i)=h(a_i)=1$，即 $g(x)-h(x)$ 至少有 $n$ 个互异根 $a_1,\dots,a_n$。但 $g, h$ 均首一，若 $\partial g, \partial h$ 不等则不妨 $\partial g > n > \partial h$（而 $\partial h \le n-1$ 时 $h(x)-1$ 有 $n$ 个根迫使 $h\equiv 1$ 矛盾），故必 $\partial g = \partial h = n$ 且 $\partial(g-h) < n$，因此 $g(x) \equiv h(x)$，即 $f(x) = (g(x))^2$。

令 $x$ 充分大或比较：$(g(x) - \prod(x-a_i))(g(x) + \prod(x-a_i)) = 1$，矛盾。

</details>

#### 全书总习题 · 题 10（`WANG-P-TOT-09to16-Q2` · 习题 · 进阶拔高 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

$D = E + BCA$，若 $C(E-AB)=(E-AB)C=E$，证 $(E-BA)D = D(E-BA) = E$ 并计算 $E+ADB$。

<details>
<summary>展开破题提示</summary>

由 $C(E-AB)=E$ 直接验证 $(E-BA)(E+BCA)=E$，再算 $E+ADB$。

</details>

<details>
<summary>展开解答</summary>

$(E-BA)D = (E-BA)(E+BCA) = E-BA+B(E-AB)CA = E$；同理 $D(E-BA)=E$。由 $(E-AB)C=E$ 知 $CAB=C-E$ 且 $E+ABC=C$，故 $E+ADB = E + A(E+BCA)B = E+AB+AB(C-E) = E+ABC = C$。

</details>

#### 全书总习题 · 题 11（`WANG-P-TOT-09to16-Q3` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

$n$ 阶阵 $F$ 特征多项式 $f(x)$，$g(x) = \prod_{i=1}^m (x-a_i)$。证：1) $|g(F)| = (-1)^{mn}\prod_{i=1}^m f(a_i)$；2) $(G(x), f(x))=1 \iff |G(F)|\neq 0$。

<details>
<summary>展开破题提示</summary>

将 $g$ 分解为一次因子，用 $|\lambda E-F|$ 在 $F$ 处取值与互素判别。

</details>

<details>
<summary>展开解答</summary>

1) $|g(F)| = \prod_{i=1}^m |F - a_i E| = \prod_{i=1}^m (-1)^n |a_i E - F| = (-1)^{mn}\prod_{i=1}^m f(a_i)$。2) 在复数域上分解 $G(x) = c\prod (x-a_i)$，由 (1) 知 $|G(F)| \neq 0 \iff \forall i,\; f(a_i) \neq 0 \iff G, f$ 无公共复根 $\iff (G, f) = 1$。

</details>

#### 全书总习题 · 题 12（`WANG-P-TOT-09to16-Q4` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

证对任意 $n\times n$ 非零阵 $A$，存在 $k\le n$ 使 $\operatorname{rank}(A^k) = \operatorname{rank}(A^{k+1}) = \operatorname{rank}(A^{k+2})$。

<details>
<summary>展开破题提示</summary>

由整数列 $\operatorname{rank}(A^j)$ 单调不增取首次稳定处 $k\le n$ 得 $\operatorname{rank}(A^k)=\operatorname{rank}(A^{k+1})$，再由像空间重合或 Frobenius 秩不等式推得下一项亦相等。

</details>

<details>
<summary>展开解答</summary>

秩列 $\operatorname{rank}(A) \ge \operatorname{rank}(A^2) \ge \cdots \ge 0$ 单调不增，至多降 $n$ 步必有某 $k\le n$ 使 $\operatorname{rank}(A^k) = \operatorname{rank}(A^{k+1})$（即 $\operatorname{Im}A^{k+1} = \operatorname{Im}A^k$）。两边同乘 $A$ 得 $\operatorname{Im}A^{k+2} = \operatorname{Im}A^{k+1}$，故 $\operatorname{rank}(A^{k+1}) = \operatorname{rank}(A^{k+2})$。

</details>

#### 全书总习题 · 题 13（`WANG-P-TOT-09to16-Q5` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

证复阵 $A$ 幂零 $\iff$ 1) 特征值全为 $0$；2) $\operatorname{tr}(A^k)=0\;(k=1,2,\dots,n)$。

<details>
<summary>展开破题提示</summary>

用 Jordan 标准形或 Newton 恒等式由迹推特征值全零。

</details>

<details>
<summary>展开解答</summary>

1) 幂零 $\Rightarrow$ 特征值满足 $\lambda^k=0 \Rightarrow \lambda=0$；反之特征值全为 $0$ 则特征多项式为 $\lambda^n$，由 Cayley-Hamilton 得 $A^n=O$。2) 记 $A$ 的复特征值为 $\lambda_1,\dots,\lambda_n$，则 $\operatorname{tr}(A^k) = \sum_{i=1}^n \lambda_i^k = s_k = 0\;(k=1,\dots,n)$，由 Newton 公式立得所有初等对称多项式 $\sigma_1=\cdots=\sigma_n=0$，即特征多项式为 $\lambda^n$，故特征值全为 $0$，幂零。

</details>

#### 全书总习题 · 题 14（`WANG-P-TOT-09to16-Q6` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

证两可交换实对称矩阵有公共特征向量组成 $\mathbb{R}^n$ 的标准正交基。

<details>
<summary>展开破题提示</summary>

对其中一个的特征子空间用交换性归纳，逐层取公共特征向量。

</details>

<details>
<summary>展开解答</summary>

对 $A$ 的各特征子空间 $V_{\lambda_i}$，因 $AB=BA$ 故 $V_{\lambda_i}$ 是 $B$ 的不变子空间，将对称变换 $B$ 限制在各两两正交的 $V_{\lambda_i}$ 上各自取标准正交特征基，合并即为 $A, B$ 的公共标准正交特征基。

</details>

#### 全书总习题 · 题 15（`WANG-P-TOT-09to16-Q7` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

证实反称矩阵正交相似于准对角阵 $\operatorname{diag}(0,\dots,0, \begin{pmatrix} 0 & b_1 \\ -b_1 & 0 \end{pmatrix}, \dots, \begin{pmatrix} 0 & b_s \\ -b_s & 0 \end{pmatrix})$。

<details>
<summary>展开破题提示</summary>

实反称阵特征值为纯虚数，取二维不变平面归纳构造正交基。

</details>

<details>
<summary>展开解答</summary>

$S^2 = -S^T S$ 实对称半负定，存在实特征值 $-b^2 \le 0$。若 $b=0$，取单位特征向量 $\varepsilon_1$（$S\varepsilon_1=0$），$\varepsilon_1^\perp$ 为 $S$-不变子空间，降维归纳；若 $b>0$，取单位向量 $e_1$ 使 $S^2 e_1 = -b^2 e_1$，令 $e_2 = -b^{-1} S e_1$，验证 $\|e_2\|=1, (e_1,e_2)=0$ 且 $S e_1 = -b e_2, S e_2 = b e_1$，在正交补 $L(e_1,e_2)^\perp$ 上降维归纳即证。

</details>

#### 全书总习题 · 题 16（`WANG-P-TOT-09to16-Q8` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 9–16（PDF p.302–303）*

$S$ 非零实反称，证：1) $|E+S|>1$；2) 若 $A$ 正定，则 $|A+S|>|A|$。

<details>
<summary>展开破题提示</summary>

用 $|E+S|=\prod(1+\lambda_i)$ 与反称阵特征值成对纯虚，再对 $A$ 作合同…

</details>

<details>
<summary>展开解答</summary>

1) 由题 15，$S$ 正交相似于 $\operatorname{diag}(0,\dots,0, \begin{pmatrix} 0 & b_1 \\ -b_1 & 0 \end{pmatrix},\dots)$（至少一个 $b_i\neq 0$），故 $|E+S| = \prod_{i=1}^s (1 + b_i^2) > 1$。2) $A$ 正定 $\implies A = P^T P$（$P$ 实可逆），则 $S_1 := (P^{-1})^T S P^{-1}$ 仍为非零实反称阵，故 $|A+S| = |P^T(E+S_1)P| = |A|\cdot |E+S_1| > |A|$。

</details>

#### 全书总习题 · 题 17（`WANG-P-TOT-17to25-Q1` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

$S = \{u f + v g \mid u,v\in P[x]\}$，证存在 $m\in S$ 使 $S = \{h m \mid h\in P[x]\}$。

<details>
<summary>展开破题提示</summary>

取 $S$ 中次数最低者 $m$，用带余除法证其余元素被 $m$ 整除。

</details>

<details>
<summary>展开解答</summary>

取 $m(x) = (f(x), g(x)) \in S$（由 Bézout 等式 $m\in S$），则每个 $uf+vg$ 均为 $m$ 的倍式，反之 $hm = (hu)f+(hv)g \in S$。

</details>

#### 全书总习题 · 题 18（`WANG-P-TOT-17to25-Q2` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

$A$ 为 $n$ 阶可逆阵，二次型 $f = \begin{vmatrix} 0 & -X^T \\ X & A \end{vmatrix}$。1) 求 $f$ 的矩阵；2) $A$ 正定时证 $f$ 正定；3) $A$ 实对称时讨论 $A$ 与 $f$ 正负惯性指数的关系。

<details>
<summary>展开破题提示</summary>

用 Schur 补 $A-X^TA^{-1}X$ 表出 $f$，再由 $A$ 正定性判惯性指数。

</details>

<details>
<summary>展开解答</summary>

1) 用 Schur 补得 $f = |A| X^T A^{-1} X = X^T \left(\frac{1}{2}(A^* + (A^*)^T)\right) X$，故二次型矩阵为 $M = \frac{1}{2}(A^* + (A^*)^T)$（$A$ 对称时为 $|A|A^{-1} = A^*$）。

2) $A$ 正定 $\Rightarrow |A|>0$ 且 $A^{-1}$ 正定 $\Rightarrow M = |A|A^{-1}$ 正定。

3) 设 $A$ 对称可逆，正负惯性指数为 $(p, q)$（$p+q=n$）。因 $A^{-1}$ 与 $A$ 合同故同惯性指数 $(p,q)$，又 $\operatorname{sgn}|A| = (-1)^q$：当 **$q$ 为偶数**时 $f$ 与 $A$ 同惯性指数 $(p, q)$；当 **$q$ 为奇数**时 $|A|<0$，$f$ 的正负惯性指数互换为 $(q, p)$。

</details>

#### 全书总习题 · 题 19（`WANG-P-TOT-17to25-Q3` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

$p_1,\dots,p_s\in P[x]\;(s\ge 2)$ 次数 $n_1,\dots,n_s$ 满足 $\sum n_i < \frac{s(s-1)}{2}$，证线性相关。

<details>
<summary>展开破题提示</summary>

比较系数得齐次方程组，方程个数少于未知数个数故有非零解。

</details>

<details>
<summary>展开解答</summary>

反证：若线性无关，按降阶消去首项不改变线性无关性，可化为次数严格递增的 $s$ 个多项式，其次数至少为 $0, 1, 2, \dots, s-1$，次数之和 $\ge 0+1+\cdots+(s-1) = \frac{s(s-1)}{2}$；而每次消元只减不增次数和，故原次数和 $\ge \frac{s(s-1)}{2}$，矛盾。

</details>

#### 全书总习题 · 题 20（`WANG-P-TOT-17to25-Q4` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

证实对称阵 $A$ 存在实对称阵 $B$ 使 $B^2=A \iff A$ 半正定。

<details>
<summary>展开破题提示</summary>

正交对角化后对非负特征值开方，必要性由 $B^2=A$ 得半正定。

</details>

<details>
<summary>展开解答</summary>

($\Rightarrow$) $X^T A X = X^T B^T B X = \|BX\|^2 \ge 0$。($\Leftarrow$) 正交对角化 $Q^T A Q = \operatorname{diag}(\lambda_1,\dots,\lambda_n)\;(\lambda_i\ge 0)$，令 $B = Q\operatorname{diag}(\sqrt{\lambda_1},\dots,\sqrt{\lambda_n})Q^T$ 即为实对称阵且 $B^2=A$。

</details>

#### 全书总习题 · 题 22（Cayley 变换）（`WANG-P-TOT-17to25-Q6` · 习题 · 进阶拔高 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

证若 $A$ 为实反称阵，则 $(E-A)(E+A)^{-1}$ 为正交阵。

<details>
<summary>展开破题提示</summary>

验证 $Q^TQ=E$，利用 $A^T=-A$ 与 $(E-A)(E+A)^{-1}$ 的转置关系。

</details>

<details>
<summary>展开解答</summary>

由题 16 知 $|E+A| \ge 1 > 0$ 故 $E+A$ 可逆，且 $(E-A)$ 与 $(E+A)^{-1}$ 可交换。记 $Q=(E-A)(E+A)^{-1}$，由 $A^T=-A$ 得 $Q^T Q = (E-A)^{-1}(E+A)(E-A)(E+A)^{-1} = E$，故正交。

</details>

#### 全书总习题 · 题 23（`WANG-P-TOT-17to25-Q7` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

$a_1,\dots,a_n$ 互异，$f_1,\dots,f_n$ 次数 $\le n-2$，证 $\det(f_i(a_j)) = 0$。

<details>
<summary>展开破题提示</summary>

将 $f_i$ 按次数展开，行列式化为 Vandermonde 与系数阵之积，后者秩不足。

</details>

<details>
<summary>展开解答</summary>

设 $f_i(x) = \sum_{k=0}^{n-2} c_{ik} x^k$，则矩阵 $(f_i(a_j))_{n\times n} = C_{n\times(n-1)} V_{(n-1)\times n}$，秩 $\le n-1 < n$，故行列式为 $0$。

</details>

#### 全书总习题 · 题 24（`WANG-P-TOT-17to25-Q8` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

$f,g,h\in P[x]$ 次数皆 $\ge 1$，证 $f(g(x))=h(g(x)) \iff f(x)=h(x)$。

<details>
<summary>展开破题提示</summary>

比较复合后次数与首项，或对 $g$ 的次数归纳用带余除法。

</details>

<details>
<summary>展开解答</summary>

($\Leftarrow$) 显然。($\Rightarrow$) 令 $F(x) = f(x) - h(x)$，则 $F(g(x)) \equiv 0$。因 $\partial(g) \ge 1$，$g(x)$ 在复数域上取遍所有复数（无穷多值），故 $F(y)=0$ 有无穷多根，必有 $F(x) \equiv 0$，即 $f(x)=h(x)$。

</details>

#### 全书总习题 · 题 25（广义 Eisenstein 判别法）（`WANG-P-TOT-17to25-Q9` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 17–25（PDF p.303）*

整系数多项式 $f(x) = a_n x^n + \cdots + a_0$ 无有理根，素数 $p$ 满足 $p\nmid a_n,\; p\mid a_{n-2},\dots,a_0,\; p^2\nmid a_0$，证 $f(x)$ 在 $\mathbb{Q}[x]$ 不可约。

<details>
<summary>展开破题提示</summary>

反设分解后模 $p$ 化，用无有理根排除一次因子，再比较低次项系数矛盾。

</details>

<details>
<summary>展开解答</summary>

反证设 $f = g h$（本原整系数，$\partial g, \partial h \ge 1$），因 $f$ 无有理根，故必 $\partial g \ge 2$ 且 $\partial h \ge 2$。模素数 $p$ 约化：$\bar{f}(x) = \bar{a}_n x^n + \bar{a}_{n-1} x^{n-1} = x^{n-1}(\bar{a}_n x + \bar{a}_{n-1}) = \bar{g}(x)\bar{h}(x)$（在 $\mathbb{F}_p[x]$ 中唯一分解）。因 $p^2 \nmid a_0$，故 $g(0)$ 与 $h(0)$ 不能同时被 $p$ 整除，不妨 $p \nmid h(0)$，即 $x \nmid \bar{h}(x)$。

于是 $\bar{h}(x)$ 只能整除一次式 $\bar{a}_n x + \bar{a}_{n-1}$，从而 $\partial(\bar{h}) \le 1$；结合 $p \nmid a_n$ 知 $p$ 不整除 $h$ 的首项系数，故 $\partial(h) = \partial(\bar{h}) \le 1$，与 $\partial h \ge 2$ 矛盾。

</details>

#### 全书总习题 · 题 26（`WANG-P-TOT-26to33-Q1` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

1) 证 $G(n) = \sum_{k=0}^{n-1} f(k)\;(\forall n\ge 1) \iff G(x+1)-G(x)=f(x)$ 且 $G(0)=0$；2) 证对任意 $m$ 次 $f\in P[x]$ 存在 $\le m+1$ 次 $G$ 使 $G(n)=\sum_{k=0}^{n-1} f(k)$；3) 求 $\sum_{k=1}^n k^2$ 与 $\sum_{k=1}^n k^3$。

<details>
<summary>展开破题提示</summary>

构造 $G$ 使 $G(x+1)-G(x)=f(x)$，用待定系数与 $G(0)=0$ 定解。

</details>

<details>
<summary>展开解答</summary>

1) ($\Leftarrow$) 裂项累加即得；($\Rightarrow$) 令 $h(x) = G(x+1)-G(x)-f(x)$，对所有 $n\ge 1$ 有 $h(n) = G(n+1)-G(n)-f(n)=0$，无穷多根故 $h\equiv 0$；再代 $n=1$ 得 $G(0)=G(1)-f(0)=0$。2) 差分算子 $\Delta G(x)=G(x+1)-G(x)$ 将无常数项的 $(m+1)$ 维空间 $\{G\in P[x]_{m+2}\mid G(0)=0\}$ 映入 $(m+1)$ 维空间 $P[x]_{m+1}$，核仅为 $0$（常数由 $G(0)=0$ 为零），故是满射。3) $\frac{n(n+1)(2n+1)}{6}$ 与 $\left(\frac{n(n+1)}{2}\right)^2$。

</details>

#### 全书总习题 · 题 27（`WANG-P-TOT-26to33-Q2` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

证 $P[x]$ 的任一理想 $N$ 必为主理想 $N = (d(x))$。

<details>
<summary>展开破题提示</summary>

取 $N$ 中次数最低的多项式 $d$，用带余除法证 $N=(d)$。

</details>

<details>
<summary>展开解答</summary>

若 $N=\{0\}$ 取 $d=0$；否则取 $N$ 中次数最低的非零多项式 $d(x)$，对任一 $f\in N$ 做带余除法 $f = qd+r$，则 $r = f - qd \in N$ 且 $\partial(r)<\partial(d)$，必有 $r=0$，即 $d\mid f$。

</details>

#### 全书总习题 · 题 29（`WANG-P-TOT-26to33-Q4` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

整系数 4 次多项式 $f(x)$ 四根 $r_1,r_2,r_3,r_4$ 满足 $r_1+r_2\in\mathbb{Q}$ 且 $r_1+r_2 \neq r_3+r_4$，证 $f(x)$ 在 $\mathbb{Z}[x]$ 可约。

<details>
<summary>展开破题提示</summary>

令 $u=r_1+r_2$，构造以 $u$ 为根的二次因子，用对称多项式证其在 $\mathbb{Z}[x]$ 中。

</details>

<details>
<summary>展开解答</summary>

记 $u = r_1+r_2 \in \mathbb{Q},\; v = r_3+r_4 = -\frac{b}{a} - u \in \mathbb{Q}$ 且 $u\neq v$。记 $p = r_1 r_2,\; q = r_3 r_4$。由 Vieta 定理：$(x^2-ux+p)(x^2-vx+q) = \frac{1}{a}f(x)$，比较 $x^2, x$ 系数得 $p + q + uv = \frac{c}{a} \in \mathbb{Q}$ 及 $-(vp + uq) = \frac{d}{a} \in \mathbb{Q}$。因 $u \neq v$，此关于 $p, q$ 的线性方程组系数行列式 $u-v\neq 0$，解得 $p, q \in \mathbb{Q}$。故 $f(x) = a(x^2-ux+p)(x^2-vx+q)$ 在 $\mathbb{Q}[x]$（由 Gauss 引理亦在 $\mathbb{Z}[x]$）可约。

</details>

#### 全书总习题 · 题 30（`WANG-P-TOT-26to33-Q5` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

$f_1,\dots,f_n$ 在 $[a,b]$ 上线性无关，证存在 $a_1,\dots,a_n\in[a,b]$ 使 $\det(f_i(a_j)) \neq 0$。

<details>
<summary>展开破题提示</summary>

反设所有取值行列式为零，用插值多项式构造非平凡线性关系矛盾。

</details>

<details>
<summary>展开解答</summary>

对 $n$ 归纳：$n=1$ 显然。设对 $n-1$ 成立，取 $a_1,\dots,a_{n-1}$ 使左上 $(n-1)$ 阶行列式 $D_{n-1} \neq 0$。考察函数 $g(x) = \det(f_i(a_1),\dots,f_i(a_{n-1}), f_i(x))$，按末列展开为 $c_1 f_1(x) + \cdots + c_{n-1} f_{n-1}(x) + D_{n-1} f_n(x)$。因 $D_{n-1}\neq 0$ 且 $f_1,\dots,f_n$ 线性无关，$g(x) \not\equiv 0$，故必存在 $a_n\in[a,b]$ 使 $g(a_n)\neq 0$。

</details>

#### 全书总习题 · 题 31（`WANG-P-TOT-26to33-Q6` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

$S = \operatorname{span}\{XY-YX\}$，$H = \{A\in P^{n\times n} \mid \operatorname{tr} A = 0\}$，证 $S=H$ 且 $\dim S = n^2-1$。

<details>
<summary>展开破题提示</summary>

用矩阵单位 $E_{ij}$ 构造换位子生成迹零空间，再比较维数。

</details>

<details>
<summary>展开解答</summary>

显然 $S\subset H$ 且 $\dim H = n^2-1$。对 $i\neq j$ 有 $E_{ij} = E_{ii}E_{ij} - E_{ij}E_{ii} \in S$，且 $E_{ii} - E_{nn} = E_{in}E_{ni} - E_{ni}E_{in} \in S\;(1\le i\le n-1)$。这 $n^2-1$ 个矩阵恰是 $H$ 的基且全在 $S$ 中，故 $S = H$。

</details>

#### 全书总习题 · 题 32（`WANG-P-TOT-26to33-Q7` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 26–33（PDF p.304）*

证 $\operatorname{tr} A = 0 \implies \exists$ 可逆阵 $T$ 使 $T^{-1}AT$ 主对角元全为 $0$。

<details>
<summary>展开破题提示</summary>

对 $n$ 归纳，先找使对角元为零的基向量，再在商空间上用归纳假设。

</details>

<details>
<summary>展开解答</summary>

对 $n$ 归纳：$n=1$ 显然。设对 $n-1$ 成立。若 $A = cE$，由 $\operatorname{tr}A = nc = 0$ 得 $A=O$ 已成立。若 $A$ 非数量阵，必存在非零向量 $\alpha_1$ 使 $\alpha_1$ 与 $A\alpha_1$ 线性无关。扩充为基 $\alpha_1, A\alpha_1, \alpha_3,\dots,\alpha_n$，在此基下 $A$ 的矩阵第一列为 $(0, 1, 0,\dots,0)^T$，左上角元素为 $0$，右下 $(n-1)\times(n-1)$ 块 $A_1$ 满足 $\operatorname{tr}A_1 = \operatorname{tr}A - 0 = 0$。由归纳假设对 $A_1$ 相似化对角元全零即证。

</details>

#### 全书总习题 · 题 34（`WANG-P-TOT-34to40-Q1` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

证若 $A$ 为 $n$ 阶 Jordan 块 $J(\lambda_0, n)$，则与 $A$ 可交换的矩阵必是 $A$ 的多项式。

<details>
<summary>展开破题提示</summary>

设 $B$ 与 $J$ 交换，比较 $BJ=JB$ 得 Toeplitz 结构，再写成 $J$ 的多项…

</details>

<details>
<summary>展开解答</summary>

令 $N = J(0, n) = A - \lambda_0 E$，则 $AB=BA \iff NB=BN$。直接按元素比较 $NB$ 与 $BN$ 知 $B$ 必为上（或下，依 $J$ 的超/次对角约定）Toeplitz 三角阵，即 $B = c_0 E + c_1 N + \cdots + c_{n-1} N^{n-1} = \sum c_k (A-\lambda_0 E)^k$，确为 $A$ 的多项式。

</details>

#### 全书总习题 · 题 35（`WANG-P-TOT-34to40-Q2` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

记中心化子 $C(A) = \{B\in P^{n\times n} \mid BA=AB\}$，证 $\dim C(A) \ge n$。

<details>
<summary>展开破题提示</summary>

多项式全体 $\{f(A)\}$ 含于 $C(A)$，其维数至少为最小多项式次数。

</details>

<details>
<summary>展开解答</summary>

将 $A$ 化为有理标准形 $R = \operatorname{diag}(M(d_1),\dots,M(d_s))$（其中 $\sum \partial(d_i) = n$）。所有形如 $\operatorname{diag}(f_1(M(d_1)),\dots,f_s(M(d_s)))$（$\partial(f_i) < \partial(d_i)$）的分块对角阵皆与 $R$ 可交换，且构成 $C(R)$ 的一个 $\sum \partial(d_i) = n$ 维子空间。因相似不改变中心化子维数，故 $\dim C(A) = \dim C(R) \ge n$。（注：精确公式为 $\dim C(A) = \sum_{i=1}^s (2(s-i)+1)\partial(d_i) \ge n$）

</details>

#### 全书总习题 · 题 36（Frobenius-循环变换中心化子定理）（`WANG-P-TOT-34to40-Q3` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

$V$ 为 $n$ 维复空间，$\mathscr{A},\mathscr{B}\in L(V)$ 满足 $\mathscr{A}\mathscr{B}=\mathscr{B}\mathscr{A}$。证明：1) $\mathscr{B}$ 不变 $\mathscr{A}$ 的每个根子空间；2) 若 $\mathscr{A}$ 仅有一个非常数不变因子，则 $\mathscr{B}$ 是 $\mathscr{A}$ 的多项式；3) 若与 $\mathscr{A}$ 可交换的变换仅有 $\mathscr{A}$ 的多项式，则 $\mathscr{A}$ 仅有一个非常数不变因子。

<details>
<summary>展开破题提示</summary>

用循环向量生成基，由交换性逐项确定 $\mathscr{B}$ 在循环基上的像即得多项式表示。

</details>

<details>
<summary>展开解答</summary>

1) 设 $v \in V_{\lambda_i} = \ker(\mathscr{A}-\lambda_i\mathscr{E})^{k_i}$，由可交换得 $(\mathscr{A}-\lambda_i\mathscr{E})^{k_i}(\mathscr{B}v) = \mathscr{B}(\mathscr{A}-\lambda_i\mathscr{E})^{k_i}v = 0$，故 $\mathscr{B}v \in V_{\lambda_i}$。
  2) 若 $\mathscr{A}$ 仅有一个非常数不变因子 $d(\lambda) = \prod_{i=1}^t (\lambda-\lambda_i)^{k_i}$，则每个特征值仅对应**一个** Jordan 块。由 (1) 与题 34，$\mathscr{B}$ 在每个根子空间 $V_{\lambda_i}$ 上皆为 $\mathscr{A}$ 的多项式 $g_i(\mathscr{A})$。因 $(\lambda-\lambda_i)^{k_i}$ 两两互素，由中国剩余定理存在统一多项式 $g(\lambda)$ 使 $g(\lambda) \equiv g_i(\lambda) \pmod{(\lambda-\lambda_i)^{k_i}}$，从而在全空间上有 $\mathscr{B} = g(\mathscr{A})$。
  3) 若有 $s \ge 2$ 个非常数不变因子 $d_1 \mid \cdots \mid d_s$，则 $\partial(d_s) < n$，故 $P[\mathscr{A}]$ 的维数 $= \partial(d_s) < n \le \dim C(\mathscr{A})$（由题 35），故必存在不是 $\mathscr{A}$ 多项式的可交换变换，矛盾。

</details>

#### 全书总习题 · 题 37（Sylvester 方程）（`WANG-P-TOT-34to40-Q4` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

$A, B \in \mathbb{C}^{n\times n}$，证 $AX = XB$ 有非零解 $\iff A, B$ 有公共特征值。

<details>
<summary>展开破题提示</summary>

将 $X$ 按列拉直为 Kronecker 方程，用 $A\otimes I-I\otimes B^T$ 奇异与公共特征值等价。

</details>

<details>
<summary>展开解答</summary>

($\Rightarrow$) 设 $AX=XB\;(X\neq 0)$，归纳得 $f(A)X = X f(B)$ 对一切多项式成立。取 $f$ 为 $B$ 的特征多项式，则 $f(A)X = X\cdot O = O$，因 $X\neq 0$ 知 $|f(A)| = 0$，由总习题 11 知 $A, B$ 特征多项式不互素，即有公共特征值。

($\Leftarrow$) 设 $\lambda$ 是公共特征值，取 $A\alpha = \lambda\alpha\;(\alpha\neq 0)$ 及 $B^T\beta = \lambda\beta\;(\beta\neq 0)$，令 $X = \alpha\beta^T \neq 0$，则 $AX = (A\alpha)\beta^T = \lambda\alpha\beta^T = \alpha(B^T\beta)^T = \alpha\beta^T B = XB$。

</details>

#### 全书总习题 · 题 38（`WANG-P-TOT-34to40-Q5` · 习题 · 同构备查 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304） ｜ 同源精刷母题：`AA-P-0297`*

在 $P^{n\times n}$ 中证：若 $A=BC$ 且 $B=AD$，则存在可逆阵 $Q$ 使 $B=AQ$。

<details>
<summary>展开破题提示</summary>

取可逆阵 $P,U$ 使 $PAU=\operatorname{diag}(E_r,O)$，由 $B=AD$ 及同秩性知 $PB$ 的前 $r$ 行行满秩，再右乘可逆阵 $W$ 化至同一标准形即得 $Q=UW^{-1}$。

</details>

<details>
<summary>展开解答</summary>

由 $A=BC, B=AD$ 知 $A, B$ 列空间相同且同秩 $r$。取可逆阵 $P, U, V$ 使 $PAU = \begin{pmatrix} E_r & O \\ O & O \end{pmatrix}$；因 $B$ 与 $A$ 行关系等价，必有 $PB = \begin{pmatrix} B_1 \\ O \end{pmatrix}$ 且 $\operatorname{rank}(B_1)=r$，故存在可逆阵 $W$ 使 $PBW = \begin{pmatrix} E_r & O \\ O & O \end{pmatrix} = PAU$，消去 $P$ 得 $B = A(UW^{-1})$，令 $Q = UW^{-1}$ 可逆。

</details>

#### 全书总习题 · 题 39（`WANG-P-TOT-34to40-Q6` · 习题 · 进阶拔高 · 压轴 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

$\mathscr{A}$ 可对角化，$V = V_{\lambda_1}\oplus\cdots\oplus V_{\lambda_s}$，$W$ 为 $\mathscr{A}$-不变子空间，证对 $w = w_1+\cdots+w_s \in W\;(w_i\in V_{\lambda_i})$ 必有每个 $w_i \in W$。

<details>
<summary>展开破题提示</summary>

对 $\mathscr{A}$ 在 $W$ 上用 Lagrange 插值投影算子分离各特征分量。

</details>

<details>
<summary>展开解答</summary>

因 $W$ 是 $\mathscr{A}$-不变子空间，故 $w, \mathscr{A}w, \dots, \mathscr{A}^{s-1}w \in W$，即 $\sum_{i=1}^s \lambda_i^k w_i \in W\;(k=0,1,\dots,s-1)$。系数矩阵为互异 $\lambda_1,\dots,\lambda_s$ 的 $s\times s$ Vandermonde 阵（可逆），左乘其逆矩阵即将每个 $w_i$ 表为 $w, \mathscr{A}w, \dots, \mathscr{A}^{s-1}w$ 的线性组合，故每个 $w_i \in W$。

</details>

#### 全书总习题 · 题 40（`WANG-P-TOT-34to40-Q7` · 习题 · 精刷母题 · 强化 · 王高代第5版原书）
*出处：王高代第五版 总习题 34–40（PDF p.304）*

证复空间线性变换 $\mathscr{A}$ 的 Jordan 标准形中 Jordan 块的总数目等于 $\mathscr{A}$ 的线性无关特征向量的最大数目。

<details>
<summary>展开破题提示</summary>

每个 Jordan 块贡献一个特征向量，比较各特征值几何重数之和即得。

</details>

<details>
<summary>展开解答</summary>

每个 Jordan 块 $J(\lambda_i, k_i)$ 对应 $\lambda_i$ 的几何重数恰为 $1$（即 1 维特征子空间），故对每个不同特征值 $\lambda$，特征子空间维数 $\dim V_\lambda$ 等于属于 $\lambda$ 的 Jordan 块个数；不同特征值的特征子空间为直和，故线性无关特征向量最大数目 $= \sum_\lambda \dim V_\lambda =$ Jordan 块总数。

</details>
