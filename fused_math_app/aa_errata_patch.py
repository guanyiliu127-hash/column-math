"""Comprehensive post-load errata patches for Advanced Algebra entries.

Fixes upstream OCR defects (broken matrices/determinants, ASCII `||...||`
pipes, stacked fractions, garbled exponents/subscripts, page-break truncations,
split problem statements, and glued next-problem text) without mutating the
read-only raw JSON archives in `fused_knowledge_base/`.
"""

from __future__ import annotations

import re

# Full field replacements: entry_id -> {field: clean_text}
AA_ENTRY_FIXES: dict[str, dict[str, str]] = {
    # ======================== Chapter 1: 多项式 ========================
    "AA-K-0007": {
        "primary": r"设 $f(x)$ 是一个整系数多项式，如果存在正整数 $m$ 满足 $m\nmid f(0),\, m\nmid f(1),\,\dots,\, m\nmid f(m-1)$，则 $f(x)$ 没有整数根。",
    },
    "AA-K-0008": {
        "primary": r"复数域、实数域与有理数域上的多项式可约性基本判别结论见下方定理 $1.3.1$ 与 $1.3.2$。",
    },
    "AA-K-0009": {
        "primary": r"复数域上不可约多项式只有一次的；实数域上不可约多项式只有一次的和判别式 $\Delta < 0$ 的二次多项式。",
    },
    "AA-K-0011": {
        "primary": r"已知 $f(x)$ 是 $P[x]$ 中的多项式，$a\in P$，则 $f(x)$ 与 $f(x+a)$ 在 $P[x]$ 中的可约性相同。",
    },
    "AA-K-0012": {
        "primary": r"设 $f(x)=a_{n}x^{n}+a_{n-1}x^{n-1}+\cdots +a_{1}x+a_{0}$，$g(x)=a_{0}x^{n}+a_{1}x^{n-1}+\cdots +a_{n-1}x+a_{n}$，其中 $a_{0}a_{n}\neq 0$，则 $f(x)$ 与 $g(x)$ 的可约性相同。",
    },
    "AA-K-0014": {
        "secondary": (
            r"现在讨论：$f(x),g(x)$ 任一组合都是它们的最大公因式吗？当然不是！"
            r"因为 $f(x),g(x)$ 的任一组合 $u(x)f(x)+v(x)g(x)$ 不一定是 $f(x),g(x)$ 的公因式，但显然是 $f(x),g(x)$ 所有公因式的倍式。所以有以下 $(a),(b)$ 两点结论："
            r"\n\n$(a)$ 如果已知 $s(x)=u(x)f(x)+v(x)g(x)$ 是 $f(x),g(x)$ 的公因式，那 $s(x)$ 肯定也是 $f(x),g(x)$ 的最大公因式（见命题 $1.4.1$）。"
        ),
    },
    "AA-K-0015": {
        "primary": (
            r"已知 $f(x),g(x)$ 是不为 $0$ 的多项式，$h(x)$ 的首项系数为 $1$，则 $(f(x),g(x))=d(x)$ 的充要条件是 $(f(x)h(x),g(x)h(x))=d(x)h(x)$。"
            r"\n\n$(b)$ 如果存在 $u(x),v(x)$ 使得 $u(x)f(x)+v(x)g(x)=1$，则 $f(x),g(x)$ 的首项系数为 $1$ 的最大公因式一定是 $1$，即 $f(x),g(x)$ 互素（见命题 $1.4.2$）。"
        ),
    },
    "AA-K-0016": {
        "primary": (
            r"设 $(f(x),g(x))=1$，那么：\n"
            r"(1) 若 $f(x)\mid g(x)h(x)$，则 $f(x)\mid h(x)$；\n"
            r"(2) 若 $f(x)\mid h(x),\; g(x)\mid h(x)$，则 $f(x)g(x)\mid h(x)$。\n\n"
            r"补充说明：$f(x),g(x)$ 的最大公因式可表为 $d(x)=u(x)f(x)+v(x)g(x)$，但 $u(x),v(x)$ 不唯一。"
            r"对任意多项式 $k(x)$，$u_{1}(x)=u(x)+k(x)g(x)$、$v_{1}(x)=v(x)-k(x)f(x)$ 也满足 $d(x)=u_{1}(x)f(x)+v_{1}(x)g(x)$。"
            r"为使 $u(x),v(x)$ 的取法唯一，需加上次数限制 $\partial(u(x))<\partial(g(x))$ 且 $\partial(v(x))<\partial(f(x))$（见例题 $1.4.1$）。"
        ),
    },
    "AA-K-0018": {
        "primary": r"把 $f(x),g(x)$ 的首项系数为 $1$ 的最小公倍式记为 $[f(x),g(x)]$。证明：如果 $f(x),g(x)$ 是两个首一多项式，则"
        "\n"
        r"$$[f(x),g(x)]=\frac{f(x)g(x)}{(f(x),g(x))}.$$",
        "secondary": (
            r"**解答.** 设 $(f(x),g(x))=d(x)$，则"
            "\n"
            r"$$\frac{f(x)g(x)}{(f(x),g(x))}=\frac{f(x)g(x)}{d(x)}$$"
            "\n"
            r"明显是 $f(x),g(x)$ 的公倍式。"
            "\n"
            r"接下来证明“最小”：设 $f(x)=d(x)f_{1}(x)$，$g(x)=d(x)g_{1}(x)$，则 $(f_{1}(x),g_{1}(x))=1$。"
            r"现在设 $s(x)$ 是 $f(x),g(x)$ 的任一公倍式，则 $f(x)\mid s(x),\; g(x)\mid s(x)$，不妨设 $s(x)=k(x)f(x)$，那么由 $g(x)\mid k(x)f(x)$ 可知 $d(x)g_{1}(x)\mid k(x)d(x)f_{1}(x)$，即 $g_{1}(x)\mid k(x)f_{1}(x)$。"
            r"由于 $(f_{1}(x),g_{1}(x))=1$，所以 $g_{1}(x)\mid k(x)$，从而 $f(x)g_{1}(x)\mid k(x)f(x)=s(x)$。"
            r"综上可知 $\frac{f(x)g(x)}{d(x)}=f(x)g_{1}(x)$ 是 $f(x),g(x)$ 的最小公倍式，即有"
            "\n"
            r"$$[f(x),g(x)]=\frac{f(x)g(x)}{(f(x),g(x))}. \quad \square$$"
            "\n\n"
            r"注. 此命题也说明：如果 $h(x)$ 是 $f(x),g(x)$ 的一个公倍式，且 $(f(x),g(x))=d(x)$，则必有 $f(x)g(x)\mid d(x)h(x)$。"
        ),
    },
    "AA-K-0022": {
        "primary": r"由于不可约多项式与任意多项式的关系不是互素就是整除，本节利用这一基本性质处理典型的整除与互素证明问题。",
    },
    "AA-K-0031": {
        "primary": r"“有物不知其数，三三数之剩二，五五数之剩三，七七数之剩二……问物几何？”这类问题称为一次同余式组，而中国剩余定理（亦称孙子定理）正是解决此类问题的方法，下面将其推广到多项式环情形。",
    },
    "AA-P-0004": {
        "secondary": r"**提示.** 注意到 $x^{n}-p_{1}p_{2}\cdots p_{t}$ 在有理数域上由 Eisenstein 判别法（取素因子 $p_{1}$）可知不可约，因 $n\geq 2$，故它在 $\mathbb{Q}$ 上无有理根，所以它的根 $\sqrt[n]{p_{1}p_{2}\cdots p_{t}}$ 只能是无理数。 $\square$",
    },
    "AA-P-0016": {
        "secondary": (
            r"**解答.** 显然只需要证明结论对于整系数多项式成立。设 $f(x)=a_{n}x^{n}+\cdots +a_{1}x+a_{0}$ 是整系数多项式，其中 $a_{n}\neq 0,\; n\geq 2$，对任意素数 $p$，注意到"
            "\n"
            r"$$pf(x)=[(pa_{n}-1)x^{n}+p(a_{n-1}x^{n-1}+\cdots +a_{1}x)+p(a_{0}-1)]+(x^{n}+p)$$"
            "\n"
            r"$$=[(pa_{n}+1)x^{n}+p(a_{n-1}x^{n-1}+\cdots +a_{1}x)+p(a_{0}+1)]-(x^{n}+p). \tag{1.1}$$"
            "\n"
            r"若 $a_{0}\neq 1$，取素数 $p$ 满足 $p\nmid (pa_{n}-1)$（自动成立）且 $p\nmid (a_{0}-1)$，根据艾森斯坦判别法可知"
            r"$g_{1}(x)=(pa_{n}-1)x^{n}+p(a_{n-1}x^{n-1}+\cdots +a_{1}x)+p(a_{0}-1)$ 与 $h_{1}(x)=x^{n}+p$ 均在有理数域上不可约。"
            r"记 $g(x)=\frac{1}{p}g_{1}(x),\; h(x)=\frac{1}{p}h_{1}(x)$，则 $f(x)=g(x)+h(x)$，其中 $g(x),h(x)$ 也在有理数域上不可约。"
            r"若 $a_{0}=1$，此时 $a_{0}+1=2$，任取奇素数 $p$（即 $p\nmid (a_{0}+1)$），由 $(1.1)$ 第二式同理可得结论成立。 $\square$"
        ),
    },
    "AA-P-0017": {
        "secondary": (
            r"**解答.** 由于 $f(x),g(x)$ 互素，所以存在 $a(x),b(x)$ 使得 $a(x)f(x)+b(x)g(x)=1$。"
            r"这意味着 $a(x),g(x)$ 互素，让 $a(x)$ 对 $g(x)$ 作带余除法，设 $a(x)=q(x)g(x)+u(x)$。"
            r"那么 $u(x)\neq 0$，且 $\partial (u(x))<\partial (g(x))$，从而"
            "\n"
            r"$$(q(x)g(x)+u(x))f(x)+b(x)g(x)=1 \implies u(x)f(x)+(b(x)+q(x)f(x))g(x)=1.$$"
            "\n"
            r"令 $v(x)=b(x)+q(x)f(x)$，则 $u(x)f(x)+v(x)g(x)=1$。"
            r"下证 $\partial (v(x))<\partial (f(x))$：如果 $\partial (v(x))\geq \partial (f(x))$，结合 $\partial (u(x))<\partial (g(x))$ 可知 $\partial (v(x)g(x))>\partial (u(x)f(x))$，从而有"
            "\n"
            r"$$0=\partial (1)=\partial (u(x)f(x)+v(x)g(x))=\partial (v(x)g(x))\neq 0,$$"
            "\n"
            r"这显然矛盾，所以 $\partial (v(x))<\partial (f(x))$。"
            r"最后证唯一性：设还存在 $u_{1}(x),v_{1}(x)$ 满足 $u_{1}(x)f(x)+v_{1}(x)g(x)=1$，其中 $\partial (u_{1}(x))<\partial (g(x)),\; \partial (v_{1}(x))<\partial (f(x))$，则 $(u(x)-u_{1}(x))f(x)=(v_{1}(x)-v(x))g(x)$。"
            r"由于 $f(x),g(x)$ 互素，所以 $f(x)\mid (v_{1}(x)-v(x))$，而 $\partial (v(x)),\partial (v_{1}(x))<\partial (f(x))$，故只能是 $v_{1}(x)-v(x)=0$，即 $v_{1}(x)=v(x)$，同理有 $u_{1}(x)=u(x)$。 $\square$"
        ),
    },
    "AA-P-0026": {
        "primary": r"设 $g(x)=1+x+x^{2}+\cdots +x^{n},\; f(x)=g(x^{k})$，其中 $k$ 是一个正整数，且 $(k,n+1)=1$。证明：$g(x)\mid f(x)$。",
        "secondary": (
            r"**解答.** 由于 $g(x)=\frac{x^{n+1}-1}{x-1}$，从而 $f(x)=\frac{x^{k(n+1)}-1}{x^{k}-1}$，所以"
            "\n"
            r"$$g(x)\mid f(x)\Longleftrightarrow (x^{k}-1)(x^{n+1}-1)\mid (x-1)[x^{k(n+1)}-1].$$"
            "\n"
            r"由 $(k,n+1)=1$，根据命题 $1.5.1$ 有 $(x^{k}-1,\, x^{n+1}-1)=x-1$。"
            r"同时 $x^{k}-1\mid x^{k(n+1)}-1$ 且 $x^{n+1}-1\mid x^{k(n+1)}-1$ 是显然的，即 $x^{k(n+1)}-1$ 是 $x^{k}-1$ 与 $x^{n+1}-1$ 的一个公倍式，根据命题 $1.4.4$ 的注可得"
            "\n"
            r"$$(x^{k}-1)(x^{n+1}-1)\mid (x-1)[x^{k(n+1)}-1].$$"
            "\n"
            r"这就说明 $g(x)\mid f(x)$。 $\square$"
        ),
    },
    "AA-P-0028": {
        "primary": r"$f,g$ 是数域 $P$ 上的首一多项式，$f^{27}\mid g^{29}$，且 $\partial(g)\leq 13$，证明：$f\mid g$。",
        "secondary": (
            r"**解答.** 根据因式分解定理，存在数域 $P$ 上的首一不可约多项式 $p_{1}(x),p_{2}(x),\dots ,p_{s}(x)$，满足"
            "\n"
            r"$$f(x)=p_{1}^{r_{1}}(x)p_{2}^{r_{2}}(x)\cdots p_{s}^{r_{s}}(x), \qquad g(x)=p_{1}^{t_{1}}(x)p_{2}^{t_{2}}(x)\cdots p_{s}^{t_{s}}(x),$$"
            "\n"
            r"其中 $r_{i},t_{i}\;(i=1,2,\dots ,s)$ 为非负整数，且 $\sum_{i=1}^{s} t_{i}\leq \partial(g)\leq 13$。根据 $f^{27}\mid g^{29}$ 可知"
            "\n"
            r"$$27r_{i}\leq 29t_{i}, \quad i=1,2,\dots ,s.$$"
            "\n"
            r"若存在 $j\;(1\leq j\leq s)$ 使得 $r_{j}>t_{j}$，那么 $r_{j}\geq t_{j}+1$，因此 $27(t_{j}+1)\leq 27r_{j}\leq 29t_{j}$，"
            r"从而 $t_{j}\geq \frac{27}{2}$，进而 $t_{j}>13$，这与 $\sum_{i=1}^{s} t_{i}\leq 13$ 相矛盾。"
            r"于是对一切 $i=1,2,\dots ,s$ 皆有 $r_{i}\leq t_{i}$，即 $f(x)\mid g(x)$。 $\square$"
        ),
    },
    "AA-P-0031": {
        "secondary": r"**解答.** 利用反证法：假设 $(f(x),g(x)h(x))\neq 1$，则它们有公共的不可约公因式 $q(x)$，满足 $q(x)\mid f(x)$ 且 $q(x)\mid g(x)h(x)$。由于 $q(x)$ 是不可约因式，所以 $q(x)\mid g(x)$ 或者 $q(x)\mid h(x)$，不妨设 $q(x)\mid g(x)$，这就与 $(f(x),g(x))=1$ 矛盾，故 $(f(x),g(x)h(x))=1$。 $\square$",
    },
    "AA-P-0035": {
        "secondary": (
            r"**解答.** 区别于例题 $1.4.7$ 的因式分解法，这里记 $(f(x),g(x))=d(x)$，则可令 $f(x)=d(x)f_{1}(x),\; g(x)=d(x)g_{1}(x)$，其中 $(f_{1}(x),g_{1}(x))=1$。从而结合命题 $1.4.1$ 可知"
            "\n"
            r"$$(f(x),g(x))^{n}=(f^{n}(x),g^{n}(x))\Longleftrightarrow d^{n}(x)=(d^{n}(x)f_{1}^{n}(x),\, d^{n}(x)g_{1}^{n}(x)) \Longleftrightarrow 1=(f_{1}^{n}(x),g_{1}^{n}(x)).$$"
            "\n"
            r"而根据例题 $1.6.2$ 的 $(2)$，由 $(f_{1}(x),g_{1}(x))=1$ 可知 $(f_{1}^{n}(x),g_{1}^{n}(x))=1$。 $\square$"
        ),
    },
    "AA-P-0037": {
        "secondary": r"**解答.** 反证法：假设 $p(x)$ 不是不可约多项式，则存在次数大于 $0$ 的多项式 $f(x),g(x)$ 使得 $p(x)=f(x)g(x)$。这时显然有 $p(x)\mid f(x)g(x)$，但因 $\partial(f)<\partial(p)$ 且 $\partial(g)<\partial(p)$，故 $p(x)\nmid f(x)$ 且 $p(x)\nmid g(x)$，与已知条件矛盾！因此 $p(x)$ 必为不可约多项式。 $\square$",
    },
    "AA-P-0050": {
        "secondary": (
            r"**解答.** 当 $x^{2}=1$ 时需单独验证：$n=0$（偶数）时 $f(x)=g(x)=1$ 整除成立；当 $x^{2}\neq 1$ 时（多项式恒等意义下）由等比求和得"
            "\n"
            r"$$f(x)=\frac{x^{2n+2}-1}{x^{2}-1}, \qquad g(x)=\frac{x^{4n+4}-1}{x^{4}-1}=\frac{(x^{2n+2}-1)(x^{2n+2}+1)}{(x^{2}-1)(x^{2}+1)},$$"
            "\n"
            r"从而"
            "\n"
            r"$$f(x)\mid g(x)\Longleftrightarrow \frac{x^{2n+2}-1}{x^{2}-1}\;\Big|\;\frac{(x^{2n+2}-1)(x^{2n+2}+1)}{(x^{2}-1)(x^{2}+1)}\Longleftrightarrow x^{2}+1\mid x^{2n+2}+1.$$"
            "\n"
            r"而 $x^{2}+1\mid x^{2n+2}+1$ 等价于 $\pm i$ 是 $x^{2n+2}+1$ 的根，即 $(\pm i)^{2n+2}+1=(-1)^{n+1}+1=0$，也就是 $n$ 为偶数。 $\square$"
        ),
    },
    "AA-P-0053": {
        "secondary": (
            r"**解答.** 由已知，$F(x)=(x+1)f(x)-x$ 是一个 $n+1$ 次多项式，且有 $n+1$ 个根 $x=0,1,2,\dots ,n$，从而只能是"
            "\n"
            r"$$F(x)=cx(x-1)(x-2)\cdots (x-n),$$"
            "\n"
            r"其中 $c$ 是一个待定常数，从而"
            "\n"
            r"$$f(x)=\frac{F(x)+x}{x+1}=\frac{x+cx(x-1)(x-2)\cdots (x-n)}{x+1}.$$"
            "\n"
            r"由于 $f(x)$ 是多项式，所以必有 $x+1\mid x+cx(x-1)(x-2)\cdots (x-n)$。这说明 $-1$ 是 $x+cx(x-1)(x-2)\cdots (x-n)$ 的根，从而"
            "\n"
            r"$$-1+c(-1)(-2)\cdots (-n-1)=0\Longrightarrow c=\frac{(-1)^{n+1}}{(n+1)!}.$$"
            "\n"
            r"所以"
            "\n"
            r"$$f(n+1)=\frac{(n+1)+\frac{(-1)^{n+1}}{(n+1)!}(n+1)!}{n+2}=\frac{(-1)^{n+1}+n+1}{n+2}. \quad \square$$"
        ),
    },
    "AA-P-0057": {
        "secondary": (
            r"**解答.** ① 当 $f(x)$ 是常值多项式时，可设 $f(x)=k$，结合 $f(x^{2})=f(x)f(x+1)$ 可得 $k=k^{2}$，解得 $k=0$ 或 $1$，所以 $f(x)=0$ 或者 $f(x)=1$。"
            "\n\n"
            r"② 当 $f(x)$ 是次数大于 $0$ 的多项式时，设 $\alpha$ 是 $f(x)$ 的一个复根，那么显然就有 $f(\alpha^{2})=f(\alpha)f(\alpha+1)=0$，即 $\alpha^{2}$ 也是 $f(x)$ 的根，递推可知 $\alpha,\alpha^{2},\dots,\alpha^{2^{k}},\dots$ 都是 $f(x)$ 的根。"
            r"由多项式根的有限性，存在 $t<s$ 使得 $\alpha^{2^{t}}=\alpha^{2^{s}}$，即 $\alpha^{2^{t}}(\alpha^{2^{s}-2^{t}}-1)=0$，故 $\alpha=0$ 或 $|\alpha|=1$（记为限制 $A$）。"
            r"同时，若 $\alpha$ 是 $f(x)$ 的根，则 $f((\alpha-1)^{2})=f(\alpha-1)f(\alpha)=0$，于是 $(\alpha-1)^{2}$ 也是 $f(x)$ 的根，结合限制 $A$ 得 $\alpha-1=0$ 或 $|\alpha-1|=1$（记为限制 $B$）。"
            r"\n- $(a)$ 当 $\alpha=0$ 时满足限制 $A,B$；"
            r"\n- $(b)$ 当 $|\alpha|=1$ 时，设 $\alpha=\cos\theta+i\sin\theta\;(0\leq\theta<2\pi)$。$\theta=0$ 时 $\alpha=1$ 满足限制 $A,B$；若 $0<\theta<2\pi$，由 $|\alpha-1|=1$ 得 $(\cos\theta-1)^{2}+\sin^{2}\theta=1 \implies \cos\theta=\frac{1}{2}$，故 $\alpha=\frac{1}{2}\pm\frac{\sqrt{3}}{2}i$，此时 $\alpha^{2}=-\frac{1}{2}\pm\frac{\sqrt{3}}{2}i$ 也是根，但 $|\alpha^{2}-1|=\left|-\frac{3}{2}\pm\frac{\sqrt{3}}{2}i\right|=\sqrt{3}\neq 0,1$，与限制 $B$ 矛盾！"
            "\n"
            r"所以 $f(x)$ 的根只能是 $0$ 与 $1$，不妨设 $f(x)=kx^{m}(x-1)^{n}$，代入 $f(x^{2})=f(x)f(x+1)$ 得"
            "\n"
            r"$$kx^{2m}(x^{2}-1)^{n}=kx^{m}(x-1)^{n}\cdot k(x+1)^{m}x^{n}.$$"
            "\n"
            r"比较首项系数与 $(x+1)$ 的幂次可得 $k=1$ 且 $m=n$，即 $f(x)=x^{n}(x-1)^{n}$。"
            r"综上，所有满足条件的多项式为 $f(x)=0,\; 1$ 及 $f(x)=x^{n}(x-1)^{n}\;(n\in \mathbb{Z}_{+})$。 $\square$"
        ),
    },
    "AA-P-0059": {
        "secondary": (
            r"**解答.** 由于 $f'(x)=1+x+\frac{x^{2}}{2!}+\cdots +\frac{x^{n-1}}{(n-1)!}$，所以 $f(x)-f'(x)=\frac{x^{n}}{n!}$，由命题 $1.4.3$ 得"
            "\n"
            r"$$(f(x),f'(x))=(f(x),f(x)-f'(x))=\left(f(x),\frac{x^{n}}{n!}\right)=(f(x),x^{n})=x^{k},$$"
            "\n"
            r"其中 $0\leq k\leq n$ 为整数。由于 $f(0)=1\neq 0$，$0$ 不是 $f(x)$ 的根，所以只能是 $k=0$，即 $(f(x),f'(x))=1$，这说明 $f(x)$ 没有重根。 $\square$"
        ),
    },
    "AA-P-0065": {
        "secondary": (
            r"**解答.** 由于 $f'(x)=[nx^{m}+a(n-m)]x^{n-m-1},\; f''(x)=[n(n-1)x^{m}+a(n-m)(n-m-1)]x^{n-m-2}$，"
            r"若 $f(x)$ 有重数大于 $2$ 的非零根，则它必须是 $f(x),f'(x),f''(x)$ 的公共根，即同时是 $nx^{m}+a(n-m)$ 与 $n(n-1)x^{m}+a(n-m)(n-m-1)$ 的公共根，说明 $a\neq 0,\; n-m\neq 0$，那么"
            "\n"
            r"$$[n(n-1)x^{m}+a(n-m)(n-m-1)]-(n-1)[nx^{m}+a(n-m)]=-am(n-m)\neq 0.$$"
            "\n"
            r"这说明 $nx^{m}+a(n-m)$ 与 $n(n-1)x^{m}+a(n-m)(n-m-1)$ 互素（命题 $1.4.3$），不可能有公共根，矛盾。 $\square$"
        ),
    },
    "AA-P-0070": {
        "secondary": (
            r"**解答.** 由于 $(x-1)^{4}\mid (f(x)+1)$，可设 $f(x)+1=(x-1)^{4}g(x)$，求导得 $f'(x)=4(x-1)^{3}g(x)+(x-1)^{4}g'(x)$，由此可知 $(x-1)^{3}\mid f'(x)$。"
            r"同理，由 $(x+1)^{4}\mid (f(x)-1)$ 可得 $(x+1)^{3}\mid f'(x)$，而 $(x-1)^{3}$ 与 $(x+1)^{3}$ 互素，故 $(x-1)^{3}(x+1)^{3}\mid f'(x)$。"
            r"又 $f'(x)$ 是 $6$ 次多项式，故存在非零常数 $k$ 使得 $f'(x)=k(x-1)^{3}(x+1)^{3}=k(x^{6}-3x^{4}+3x^{2}-1)$，进而"
            "\n"
            r"$$f(x)=k\left(\frac{1}{7}x^{7}-\frac{3}{5}x^{5}+x^{3}-x\right)+c.$$"
            "\n"
            r"由 $f(1)=-1,\; f(-1)=1$ 得"
            "\n"
            r"$$\begin{cases} k\left(\dfrac{1}{7}-\dfrac{3}{5}+1-1\right)+c=-1, \\ k\left(-\dfrac{1}{7}+\dfrac{3}{5}-1+1\right)+c=1. \end{cases}$$"
            "\n"
            r"解得 $k=\frac{35}{16},\; c=0$，即"
            "\n"
            r"$$f(x)=\frac{35}{16}\left(\frac{1}{7}x^{7}-\frac{3}{5}x^{5}+x^{3}-x\right)=\frac{5}{16}x^{7}-\frac{21}{16}x^{5}+\frac{35}{16}x^{3}-\frac{35}{16}x. \quad \square$$"
        ),
    },
    "AA-P-0081": {
        "secondary": (
            r"**解答.** $(1)$ 假设 $f(x)$ 在有理数域上可约，则存在次数小于 $n$ 的整系数多项式 $f_{1}(x),f_{2}(x)$ 使得 $f(x)=f_{1}(x)f_{2}(x)$，代入 $x=a_{i}$ 得 $f_{1}(a_{i})f_{2}(a_{i})=-1\;(i=1,2,\dots ,n)$。"
            r"由于 $f_{1}(a_{i}),f_{2}(a_{i})$ 均为整数，必有 $f_{1}(a_{i})+f_{2}(a_{i})=0$，即 $F(x)=f_{1}(x)+f_{2}(x)$ 有 $n$ 个零点，而 $\partial(F(x))<n$，故 $F(x)=0$，即 $f_{1}(x)=-f_{2}(x)$，从而 $f(x)=-f_{2}(x)^{2}$，与 $f(x)$ 首一矛盾。"
            "\n\n"
            r"$(2)$ 同 $(1)$ 之理，若 $g(x)$ 在 $\mathbb{Q}$ 上可约，则 $g(x)$ 必可分解为某整系数多项式 $g_{1}(x)$ 的平方，故 $n$ 必为偶数。"
            "\n\n"
            r"$(3)$ 当 $n=2$ 时，$g(x)=(x-1)(x+1)+1=x^{2}$ 可约（$n=4$ 时如 $(x-1)(x-2)(x-3)(x-4)+1=(x^{2}-5x+5)^{2}$ 亦可约）。"
            r"当 $n\geq 6$ 且为偶数时，由 $(2)$ 若可约则存在 $k(x)$ 使 $g(x)=k^{2}(x)\geq 0$。不妨设 $a_{1}>a_{2}>\cdots >a_{n}$，则 $a_{1}-a_{i}\geq i-1\;(i\geq 2)$，于是"
            "\n"
            r"$$\begin{aligned} g\left(a_{1}-\frac{1}{2}\right) &= -\frac{1}{2}\left(a_{1}-a_{2}-\frac{1}{2}\right)\left(a_{1}-a_{3}-\frac{1}{2}\right)\cdots\left(a_{1}-a_{n}-\frac{1}{2}\right)+1 \\ &\leq -\frac{1}{2}\left(1-\frac{1}{2}\right)\left(2-\frac{1}{2}\right)\cdots\left(n-1-\frac{1}{2}\right)+1 \\ &= -\frac{1}{2}\cdot\frac{1}{2}\cdot\frac{3}{2}\cdots\frac{2n-3}{2}+1 \\ &\leq -\frac{1}{2}\cdot\frac{1}{2}\cdot\frac{3}{2}\cdot\frac{5}{2}\cdot\frac{7}{2}\cdot\frac{9}{2}+1 = -\frac{15\times 63}{64}+1 < 0, \end{aligned}$$"
            "\n"
            r"矛盾！故 $n\geq 6$ 时 $g(x)$ 在 $\mathbb{Q}$ 上必不可约。"
            "\n\n"
            r"$(4)$ 若 $h(x)=h_{1}(x)h_{2}(x)$（$h_{1},h_{2}$ 为首一非常数整系数多项式），则 $h_{1}(a_{i})h_{2}(a_{i})=1$ 且 $h_{1},h_{2}$ 无有理根，否则与 $h(x)\geq 1$ 矛盾。又若某 $h_{i}(a_{j})=-1$，因实值连续且无实根，必全为 $+1$ 或全为 $-1$；不妨设全为 $+1$（全为 $-1$ 时同此可得 $(x-a_{1})\cdots(x-a_{n})\pm 1$ 导出矛盾）。若 $\partial(h_{1})=\partial(h_{2})=n$，则 $h_{1}(x)=h_{2}(x)=(x-a_{1})\cdots(x-a_{n})+1$，展开与 $h(x)$ 比较即得 $2\prod_{i=1}^{n}(x-a_{i})=0$，矛盾；若其中之一次数 $<n$，则 $h_{1}(x)-1$ 有 $n$ 个根却次数 $<n$，得 $h_{1}(x)=1$ 亦矛盾。"
            "\n\n"
            r"$(5)$ 记 $n=2m+1$，则 $\partial(f(x))\leq 2m+1$。若 $f(x)=g(x)h(x)$ 为整系数非平凡分解且 $\partial(g(x))\leq \partial(h(x))$，则 $\partial(g(x))\leq m$。"
            r"由 $|f(a_{i})|=|g(a_{i})h(a_{i})|=1$ 且皆为整数得 $g^{2}(a_{i})=1\;(i=1,2,\dots,n)$，即 $g^{2}(x)-1$ 有 $n$ 个不同根，但 $\partial(g^{2}(x)-1)=2\partial(g(x))\leq 2m<n$，矛盾。故 $f(x)$ 在有理数域上不可约。 $\square$"
        ),
    },
    "AA-P-0083": {
        "secondary": (
            r"**解答.** 反证法：若整系数多项式 $f(x)$ 在有理数域上可约，则存在次数大于 $0$ 且小于 $18$ 的两个整系数多项式 $g(x),h(x)$，使得 $f(x)=g(x)h(x)$，进而"
            "\n"
            r"$$f(k)=g(k)h(k)=23, \quad k=1,2,\dots ,18.$$"
            "\n"
            r"而 $g(k),h(k)$ 均为整数，于是 $g(k),h(k)\in \{\pm 1,\pm 23\}$。根据抽屉原理，在 $1,2,\dots ,18$ 中至少存在 $5$ 个点（因为 $18 = 4\times 4 + 2$）处 $g(k)$ 取同一值，设为 $m\in \{\pm 1,\pm 23\}$；设 $a_{1}<a_{2}<\cdots <a_{s}\;(s\geq 5)$ 为 $1,2,\dots ,18$ 中所有满足 $g(a_{i})=m$ 的点，那么 $h(a_{i})=\frac{23}{m}\;(i=1,2,\dots ,s)$。由此可知"
            "\n"
            r"$$\prod_{i=1}^{s} (x-a_{i})\;\Big|\;(g(x)-m), \qquad \prod_{i=1}^{s} (x-a_{i})\;\Big|\;\left(h(x)-\frac{23}{m}\right). \tag{1.9}$$"
            "\n"
            r"因 $g(x)-m$ 与 $h(x)-\frac{23}{m}$ 均非零多项式，故 $s+s\leq \partial (g(x))+\partial (h(x))=18$，即 $5\leq s\leq 9$。"
            "\n"
            r"① 若 $a_{1}>1$，将 $x=1$ 代入 $(1.9)$ 第一式得 $\prod_{i=1}^{s} (1-a_{i})\mid (g(1)-m)$。而 $a_{s}-1>\cdots>a_{1}-1>0$，故"
            "\n"
            r"$$\left|\prod_{i=1}^{s} (1-a_{i})\right|=\prod_{i=1}^{s} (a_{i}-1)\geq s!\geq 5!=120.$$"
            "\n"
            r"同时 $g(1)\neq m$，所以 $g(1)-m\in \{\pm 2,\pm 22,\pm 24,\pm 46\}$，即 $0<|g(1)-m|\leq 46<120$，矛盾。"
            "\n"
            r"② 同理，若 $a_{s}<18$，将 $x=18$ 代入 $(1.9)$ 亦得矛盾。"
            "\n"
            r"③ 若 $a_{1}=1$ 且 $a_{s}=18$，由于 $s\leq 9$，在 $5,6,\dots ,14$ 这 $10$ 个数中至少存在一个数 $j$ 满足 $j\notin \{a_{1},\dots ,a_{s}\}$。将 $x=j$ 代入 $(1.9)$ 得 $\prod_{i=1}^{s} (j-a_{i})\mid (g(j)-m)$，此时"
            "\n"
            r"$$\left|\prod_{i=1}^{s} (j-a_{i})\right| > |(j-a_{1})(j-a_{s})|=(j-1)(18-j)\geq 4\cdot 13=52,$$"
            "\n"
            r"而 $0<|g(j)-m|\leq 46<52$，仍矛盾！综上，$f(x)$ 在有理数域上不可约。 $\square$"
        ),
    },
    "AA-P-0086": {
        "secondary": (
            r"**解答.** 根据 $r(x)$ 被 $x^{3}+x^{2}+1$ 除余 $x^{2}-1$，可设 $r(x)=k(x)(x^{3}+x^{2}+1)+x^{2}-1$；再根据 $r(x)$ 被 $x^{2}+1$ 除余 $x+1$，有 $x^{2}+1\mid r(x)-x-1$，即"
            "\n"
            r"$$x^{2}+1\mid k(x)(x^{3}+x^{2}+1)+x^{2}-x-2.$$"
            "\n"
            r"由 $x^{3}+x^{2}+1=(x+1)(x^{2}+1)-x$ 与 $x^{2}-x-2=(x^{2}+1)-x-3$，代入得"
            "\n"
            r"$$x^{2}+1\mid k(x)(-x)-x-3.$$"
            "\n"
            r"为使 $r(x)$ 次数最低，需使 $k(x)$ 次数尽可能低：当 $k(x)$ 为常数时上式不可能成立；取一次式 $k(x)=ax+b$，则 $-x(ax+b)-x-3=-a(x^{2}+1)$，对比系数解得 $a=3,\; b=-1$，故"
            "\n"
            r"$$r(x)=(3x-1)(x^{3}+x^{2}+1)+x^{2}-1=3x^{4}+2x^{3}+3x-2.$$"
            "\n"
            r"若另有多项式 $f(x)$ 满足同余条件，则 $(x^{2}+1)(x^{3}+x^{2}+1)\mid f(x)-r(x)$（因两除式互素），当 $f(x)\neq r(x)$ 时必有 $\partial(f)\geq 5>\partial(r)$，故 $r(x)$ 即为次数最低的多项式。 $\square$"
        ),
    },

    # ======================== Chapter 2: 行列式 ========================
    "AA-K-0032": {
        "primary": (
            r"1. **反对角行列式**："
            "\n"
            r"$$\begin{vmatrix} 0 & \cdots & 0 & a_{n} \\ \vdots & \ddots & \vdots & 0 \\ 0 & a_{2} & \cdots & 0 \\ a_{1} & 0 & \cdots & 0 \end{vmatrix}=(-1)^{\frac{n(n-1)}{2}}a_{1}a_{2}\cdots a_{n}.$$"
            "\n\n"
            r"2. **单行（或列）满元素的三角型行列式**（第 $i$ 行元素为 $b_{1},\dots,b_{i-1},a_{i},b_{i+1},\dots,b_{n}$，其余非对角元全为 $0$）："
            "\n"
            r"$$\begin{vmatrix} a_{1} & 0 & \cdots & 0 & \cdots & 0 \\ 0 & \ddots & & \vdots & & \vdots \\ b_{1} & \cdots & b_{i-1} & a_{i} & \cdots & b_{n} \\ \vdots & & & & \ddots & 0 \\ 0 & 0 & \cdots & 0 & \cdots & a_{n} \end{vmatrix}=a_{1}a_{2}\cdots a_{n}.$$"
            "\n\n"
            r"3. **“箭形”行列式**：设 $b_{i}\neq 0\;(i=2,\dots,n)$，则"
            "\n"
            r"$$\begin{vmatrix} x & a_{2} & \cdots & a_{n} \\ c_{2} & b_{2} & \cdots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ c_{n} & 0 & \cdots & b_{n} \end{vmatrix}=\begin{vmatrix} x-\displaystyle\sum_{i=2}^{n}\frac{a_{i}c_{i}}{b_{i}} & a_{2} & \cdots & a_{n} \\ 0 & b_{2} & \cdots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & b_{n} \end{vmatrix}=\left(x-\sum_{i=2}^{n}\frac{a_{i}c_{i}}{b_{i}}\right)\prod_{i=2}^{n} b_{i}.$$"
        ),
        "secondary": "以上三条特殊行列式（反对角行列式、单行满元素三角型行列式与箭形行列式）可直接代入化简对应题型。",
    },
    "AA-K-0033": {
        "primary": (
            r"矩阵"
            "\n"
            r"$$A=\begin{pmatrix} 0 & 0 & 0 & \cdots & 0 & -a_{0} \\ 1 & 0 & 0 & \cdots & 0 & -a_{1} \\ 0 & 1 & 0 & \cdots & 0 & -a_{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 0 & -a_{n-2} \\ 0 & 0 & 0 & \cdots & 1 & -a_{n-1} \end{pmatrix}$$"
            "\n"
            r"称为多项式 $f(x)=x^{n}+a_{n-1}x^{n-1}+\cdots +a_{1}x+a_{0}$ 的友矩阵，则 $A$ 的特征多项式"
            "\n"
            r"$$|xE-A|=\begin{vmatrix} x & 0 & 0 & \cdots & 0 & a_{0} \\ -1 & x & 0 & \cdots & 0 & a_{1} \\ 0 & -1 & x & \cdots & 0 & a_{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & x & a_{n-2} \\ 0 & 0 & 0 & \cdots & -1 & x+a_{n-1} \end{vmatrix}=f(x).$$"
        ),
    },
    "AA-K-0034": {
        "primary": (
            r"$n$ 阶行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} a & b & b & \cdots & b \\ b & a & b & \cdots & b \\ b & b & a & \cdots & b \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & a \end{vmatrix}=[a+(n-1)b](a-b)^{n-1}.$$"
        ),
        "secondary": (
            r"**解答.** 方法一（大拆分法）："
            "\n"
            r"$$\begin{vmatrix} a & b & b & \cdots & b \\ b & a & b & \cdots & b \\ b & b & a & \cdots & b \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & a \end{vmatrix}=\begin{vmatrix} b+(a-b) & b+0 & b+0 & \cdots & b+0 \\ b+0 & b+(a-b) & b+0 & \cdots & b+0 \\ b+0 & b+0 & b+(a-b) & \cdots & b+0 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b+0 & b+0 & b+0 & \cdots & b+(a-b) \end{vmatrix},$$"
            "\n"
            r"按行拆成 $2^{n}$ 个行列式之和，其中第 $i$ 行要么取 $(b,b,\dots,b)$，要么取 $(0,\dots,0,\underbrace{a-b}_{\text{第 }i\text{ 列}},0,\dots,0)$。"
            r"只要有两行同时取 $(b,b,\dots,b)$，该行列式即为 $0$。因此非零项仅有两类："
            r"一类是每一行都不取 $(b,b,\dots,b)$，其值为 $(a-b)^{n}$；"
            r"另一类是恰有一行（共 $n$ 种选法）取 $(b,b,\dots,b)$，每一个的值皆为 $b(a-b)^{n-1}$。所以"
            "\n"
            r"$$D_{n}=(a-b)^{n}+nb(a-b)^{n-1}=[a+(n-1)b](a-b)^{n-1}.$$"
            "\n\n"
            r"**方法二（小拆分法）：** 将左上角的 $a$ 写成 $b+(a-b)$，按第 $1$ 行拆分为两个行列式："
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} a-b & 0 & 0 & \cdots & 0 \\ b & a & b & \cdots & b \\ b & b & a & \cdots & b \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & a \end{vmatrix} + \begin{vmatrix} b & b & b & \cdots & b \\ b & a & b & \cdots & b \\ b & b & a & \cdots & b \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & a \end{vmatrix} \\ &= (a-b)D_{n-1} + \begin{vmatrix} b & b & \cdots & b \\ 0 & a-b & \cdots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & a-b \end{vmatrix} = (a-b)D_{n-1} + b(a-b)^{n-1}. \end{aligned}$$"
            "\n"
            r"从而当 $a\neq b$ 时，有"
            "\n"
            r"$$\frac{D_{n}}{(a-b)^{n}}=\frac{D_{n-1}}{(a-b)^{n-1}}+\frac{b}{a-b}.$$"
            "\n"
            r"这说明 $\left\{\dfrac{D_{n}}{(a-b)^{n}}\right\}$ 是等差数列，进而"
            "\n"
            r"$$\frac{D_{n}}{(a-b)^{n}}=\frac{D_{1}}{a-b}+\frac{(n-1)b}{a-b}=\frac{a+(n-1)b}{a-b}\implies D_{n}=[a+(n-1)b](a-b)^{n-1},$$"
            "\n"
            r"显然该式对 $a=b$ 亦成立。 $\square$"
        ),
    },
    "AA-K-0035": {
        "primary": (
            r"若 $A=(a_{ij})$ 是数域 $P$ 上的 $n$ 阶矩阵，记"
            "\n"
            r"$$f(\lambda)=|\lambda E-A|=a_{0}\lambda^{n}+a_{1}\lambda^{n-1}+\cdots +a_{n-1}\lambda +a_{n},$$"
            "\n"
            r"则 $a_{0}=1,\; a_{n}=(-1)^{n}|A|$，且 $a_{k}$ 等于 $A$ 的所有 $k$ 阶主子式之和乘以 $(-1)^{k}\;(k=1,2,\dots ,n-1)$。"
        ),
        "secondary": (
            r"**解答.** 将 $\lambda E-A$ 写成列形式：第 $j$ 列为 $(0,\dots,0,\lambda,0,\dots,0)^{T}-(a_{1j},a_{2j},\dots,a_{nj})^{T}$。"
            r"按列将 $f(\lambda)$ 拆成 $2^{n}$ 个行列式之和：其中全取含 $\lambda$ 列得 $\lambda^{n}$（故 $a_{0}=1$）；"
            r"全取 $-A$ 的列得 $(-1)^{n}|A|$（故 $a_{n}=(-1)^{n}|A|$）；"
            r"第 3 类为恰取 $n-k$ 列（记列标 $1\leq j_{1}<j_{2}<\cdots<j_{n-k}\leq n$）含 $\lambda$、其余 $k$ 列（补集 $1\leq j'_{1}<\cdots<j'_{k}\leq n$）取 $-A$ 的列。"
            r"按 $j_{1},\dots,j_{n-k}$ 列用 Laplace 定理展开，非零的 $(n-k)$ 阶子式仅为主对角线上全为 $\lambda$ 的子式（值 $\lambda^{n-k}$），其代数余子式为"
            "\n"
            r"$$(-1)^{(j_{1}+\cdots+j_{n-k})+(j_{1}+\cdots+j_{n-k})}(-A)\begin{pmatrix} j'_{1} & j'_{2} & \cdots & j'_{k} \\ j'_{1} & j'_{2} & \cdots & j'_{k} \end{pmatrix}=(-1)^{k}A\begin{pmatrix} j'_{1} & j'_{2} & \cdots & j'_{k} \\ j'_{1} & j'_{2} & \cdots & j'_{k} \end{pmatrix}.$$"
            "\n"
            r"对所有 $1\leq j'_{1}<\cdots<j'_{k}\leq n$ 求和即得 $\lambda^{n-k}$ 的系数为 $(-1)^{k}\displaystyle\sum_{1\leq j'_{1}<\cdots<j'_{k}\leq n}A\begin{pmatrix} j'_{1} & \cdots & j'_{k} \\ j'_{1} & \cdots & j'_{k} \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-K-0036": {
        "primary": r"对于行列式中有类似 $1,2,3,\dots ,n$ 类型的行（列），往往需要相邻两行（列）作减法消去递增规律。",
    },
    "AA-K-0037": {
        "primary": (
            r"所谓“三对角形”就是下面形式的行列式："
            "\n"
            r"$$\begin{vmatrix} a_{11} & a_{12} & 0 & \cdots & 0 \\ a_{21} & a_{22} & a_{23} & \ddots & \vdots \\ 0 & a_{32} & a_{33} & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & a_{n-1,n} \\ 0 & \cdots & 0 & a_{n,n-1} & a_{nn} \end{vmatrix}.$$"
        ),
    },
    "AA-K-0038": {
        "primary": (
            r"计算 $n$ 阶三对角行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} u & v & 0 & \cdots & 0 \\ w & a & b & \ddots & \vdots \\ 0 & c & a & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & b \\ 0 & \cdots & 0 & c & a \end{vmatrix} \quad (bc\neq 0).$$"
        ),
        "secondary": (
            r"**解答.** 将 $D_{n}$ 按最后一行（或列）展开，得递推公式"
            "\n"
            r"$$D_{n}=aD_{n-1}-bcD_{n-2} \quad (n\geq 3).$$"
            "\n"
            r"考虑特征方程 $x^{2}-ax+bc=0$：\n"
            r"1. 若方程有两个互异根 $x_{1},x_{2}$，由 Vieta 定理 $x_{1}+x_{2}=a,\; x_{1}x_{2}=bc$，故"
            "\n"
            r"$$D_{n}-x_{1}D_{n-1}=x_{2}^{n-2}(D_{2}-x_{1}D_{1}), \qquad D_{n}-x_{2}D_{n-1}=x_{1}^{n-2}(D_{2}-x_{2}D_{1}),$$"
            "\n"
            r"消去 $D_{n-1}$ 解得"
            "\n"
            r"$$D_{n}=\frac{x_{2}^{n-1}(D_{2}-x_{1}D_{1})-x_{1}^{n-1}(D_{2}-x_{2}D_{1})}{x_{2}-x_{1}}=C_{1}x_{1}^{n}+C_{2}x_{2}^{n}.$$"
            "\n"
            r"2. 若方程有二重根 $x_{0}$，则 $2x_{0}=a,\; x_{0}^{2}=bc\neq 0$，递推得 $D_{n}-x_{0}D_{n-1}=x_{0}^{n-2}(D_{2}-x_{0}D_{1})$，两边除以 $x_{0}^{n}$ 求和："
            "\n"
            r"$$\frac{D_{n}}{x_{0}^{n}}-\frac{D_{n-1}}{x_{0}^{n-1}}=\frac{D_{2}-x_{0}D_{1}}{x_{0}^{2}} \implies D_{n}=\left[\frac{D_{1}}{x_{0}}+(n-1)\frac{D_{2}-x_{0}D_{1}}{x_{0}^{2}}\right]x_{0}^{n}=(C_{1}+nC_{2})x_{0}^{n}. \quad \square$$"
            "\n\n"
            r"**特例**：当 $u=a,\; v=b,\; w=c$ 时，若有互异根 $x_{1},x_{2}$，则 $D_{n}=\dfrac{x_{2}^{n+1}-x_{1}^{n+1}}{x_{2}-x_{1}}$；若有重根 $x_{0}$，则 $D_{n}=(n+1)x_{0}^{n}=(n+1)\left(\dfrac{a}{2}\right)^{n}$。"
        ),
    },
    "AA-K-0040": {
        "primary": (
            r"已知 $A,D$ 分别是 $n$ 阶、$m$ 阶方阵，则：\n"
            r"(1) 当 $A$ 可逆时，$\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|A||D-CA^{-1}B|$；\n"
            r"(2) 当 $D$ 可逆时，$\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|D||A-BD^{-1}C|$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 当 $A$ 可逆时，有"
            "\n"
            r"$$\begin{pmatrix} E & O \\ -CA^{-1} & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}=\begin{pmatrix} A & B \\ O & D-CA^{-1}B \end{pmatrix},$$"
            "\n"
            r"两边取行列式可得 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|A||D-CA^{-1}B|$。\n\n"
            r"$(2)$ 当 $D$ 可逆时，有"
            "\n"
            r"$$\begin{pmatrix} E & -BD^{-1} \\ O & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}=\begin{pmatrix} A-BD^{-1}C & O \\ C & D \end{pmatrix},$$"
            "\n"
            r"两边取行列式可得 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|D||A-BD^{-1}C|$。 $\square$"
        ),
    },
    "AA-K-0041": {
        "secondary": (
            r"**解答.** $(1)$ 利用打洞原理有"
            "\n"
            r"$$|E_{n}\pm AB|=\begin{vmatrix} E_{n} & A \\ \mp B & E_{m} \end{vmatrix}=|E_{m}\pm BA|.$$"
            "\n"
            r"$(2)$ 设 $n\geq m$，利用打洞原理有"
            "\n"
            r"$$|\lambda E_{n}\pm AB|=\begin{vmatrix} \lambda E_{n} & A \\ \mp B & E_{m} \end{vmatrix}=\lambda^{n}\begin{vmatrix} E_{n} & \lambda^{-1}A \\ \mp B & E_{m} \end{vmatrix}=\lambda^{n-m}\begin{vmatrix} E_{n} & A \\ \mp B & \lambda E_{m} \end{vmatrix}=\lambda^{n-m}|\lambda E_{m}\pm BA|$$"
            "\n"
            r"（其中第 2 个等号是将前 $n$ 行各提取 $\lambda$，第 3 个等号是将后 $m$ 列各乘以 $\lambda$；当 $\lambda=0$ 时按多项式连续性亦成立）。 $\square$"
            "\n\n"
            r"注. $(2)$ 说明 $AB$ 与 $BA$ 有相同的非零特征值（重数相同）；当 $A,B$ 皆为方阵时，$AB$ 与 $BA$ 有相同的特征多项式。"
        ),
    },
    "AA-K-0043": {
        "secondary": (
            r"**解答.** 设 $f(x)=c_{1}+c_{2}x+\cdots +c_{n}x^{n-1}$ 满足 $f(a_{i})=b_{i}\;(i=1,2,\dots ,n)$，则关于 $c_{1},c_{2},\dots ,c_{n}$ 的线性方程组系数行列式为 Vandermonde 行列式"
            "\n"
            r"$$\begin{vmatrix} 1 & a_{1} & \cdots & a_{1}^{n-1} \\ 1 & a_{2} & \cdots & a_{2}^{n-1} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & a_{n} & \cdots & a_{n}^{n-1} \end{vmatrix}=\prod_{1\leq j<i\leq n}(a_{i}-a_{j})\neq 0,$$"
            "\n"
            r"所以方程组有唯一解，即满足条件的 $f(x)$ 存在且唯一。 $\square$"
            "\n\n"
            r"注. 由 Lagrange 插值公式，$f(x)$ 的具体表达式为"
            "\n"
            r"$$f(x)=\sum_{i=1}^{n}\frac{(x-a_{1})\cdots(x-a_{i-1})(x-a_{i+1})\cdots(x-a_{n})}{(a_{i}-a_{1})\cdots(a_{i}-a_{i-1})(a_{i}-a_{i+1})\cdots(a_{i}-a_{n})}b_{i}.$$"
        ),
    },
    "AA-K-0044": {
        "primary": (
            r"已知 $A,B$ 分别为 $k$ 阶和 $r$ 阶方阵，$C$ 为 $r\times k$ 矩阵，则：\n"
            r"(1) $\begin{vmatrix} A & O \\ C & B \end{vmatrix}=|A|\cdot|B|$；\n"
            r"(2) $\begin{vmatrix} O & A \\ B & C \end{vmatrix}=(-1)^{kr}|A|\cdot|B|$。"
        ),
    },
    "AA-K-0046": {
        "primary": (
            r"如果数域 $P$ 上 $n$ 阶矩阵 $A$ 的所有复特征值为 $\lambda_{1},\lambda_{2},\dots ,\lambda_{n}$，则对任意整数 $m$（取负整数时要求 $A$ 可逆），$A^{m}$ 的特征值为 $\lambda_{1}^{m},\lambda_{2}^{m},\dots ,\lambda_{n}^{m}$。从而：\n"
            r"(1) 对数域 $P$ 上的任意多项式 $f(x)$，$f(A)$ 的所有复特征值为 $f(\lambda_{1}),f(\lambda_{2}),\dots ,f(\lambda_{n})$，且 $|f(A)|=f(\lambda_{1})f(\lambda_{2})\cdots f(\lambda_{n})$；\n"
            r"(2) 当 $A$ 可逆时，对任意有理分式 $f(x)=a_{n}x^{n}+\cdots +a_{1}x+a_{0}+\dfrac{b_{1}}{x}+\cdots +\dfrac{b_{m}}{x^{m}}$，同样有 $f(A)$ 的特征值为 $f(\lambda_{1}),\dots,f(\lambda_{n})$ 且 $|f(A)|=\prod_{i=1}^{n} f(\lambda_{i})$。"
        ),
        "secondary": r"注. 以上公式仅适用于单个矩阵 $A$ 的函数 $f(A)$。对于两个矩阵 $A,B$，即使分别知道它们的特征值为 $\lambda_{1},\dots,\lambda_{n}$ 与 $\mu_{1},\dots,\mu_{n}$，一般也不能推出 $A+B$ 的特征值为 $\lambda_{i}+\mu_{i}$，更不能写成 $|A+B|=\prod_{i=1}^{n}(\lambda_{i}+\mu_{i})$。",
    },
    "AA-P-0091": {
        "secondary": (
            r"**解答.** 将 $D_{n}$ 按定义展开为 $n!$ 项的代数和。考虑其中不是 $n+1$ 倍数的项：第 $n$ 行除第 1 个元 $n^{n}$ 外其余均含有因子 $(n+1)$，故非 $(n+1)$ 倍数的项在第 $n$ 行只能取 $n^{n}$；"
            r"划去第 $n$ 行与第 1 列后，第 $n-1$ 行剩下的元素除第一个元 $n^{n-1}$ 外均为 $(n+1)^{n-1}$，故只能取 $n^{n-1}$。依此递推，展开式中有且仅有一项 $n^{n+(n-1)+\cdots+1}$（反对角线元素之积）不是 $n+1$ 的倍数，其余 $(n!-1)$ 项皆为 $n+1$ 的倍数，故 $D_{n}$ 不能被 $n+1$ 整除，从而 $D_{n}\neq 0$。 $\square$"
        ),
    },
    "AA-P-0095": {
        "primary": (
            r"(1) 当 $n\geq 2$ 时，证明 $\begin{vmatrix} 1 & 2 & 2 & \cdots & 2 \\ 2 & 2 & 2 & \cdots & 2 \\ 2 & 2 & 3 & \cdots & 2 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 2 & 2 & 2 & \cdots & n \end{vmatrix}=-2(n-2)!$；\n\n"
            r"(2) 设 $a_{i}-x\neq 0\;(i=1,2,\dots ,n)$，证明"
            "\n"
            r"$$\begin{vmatrix} a_{1} & x & \cdots & x \\ x & a_{2} & \cdots & x \\ \vdots & \vdots & \ddots & \vdots \\ x & x & \cdots & a_{n} \end{vmatrix}=\left(1+\sum_{i=1}^{n}\frac{x}{a_{i}-x}\right)\prod_{i=1}^{n}(a_{i}-x);$$"
            "\n\n"
            r"(3) 设 $x_{i}\neq a_{i}\;(i=1,2,\dots ,n)$，证明"
            "\n"
            r"$$\begin{vmatrix} x_{1} & a_{2} & a_{3} & \cdots & a_{n} \\ a_{1} & x_{2} & a_{3} & \cdots & a_{n} \\ a_{1} & a_{2} & x_{3} & \cdots & a_{n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{1} & a_{2} & a_{3} & \cdots & x_{n} \end{vmatrix}=\left(1+\sum_{i=1}^{n}\frac{a_{i}}{x_{i}-a_{i}}\right)\prod_{i=1}^{n}(x_{i}-a_{i});$$"
            "\n\n"
            r"(4) 证明"
            "\n"
            r"$$\begin{vmatrix} a_{1}+x & a_{2} & a_{3} & \cdots & a_{n} \\ a_{1} & a_{2}+x & a_{3} & \cdots & a_{n} \\ a_{1} & a_{2} & a_{3}+x & \cdots & a_{n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{1} & a_{2} & a_{3} & \cdots & a_{n}+x \end{vmatrix}=x^{n}+(a_{1}+a_{2}+\cdots +a_{n})x^{n-1}.$$"
        ),
        "secondary": (
            r"**解答（大拆分法）.** 对 $(1)$，将矩阵拆写为"
            "\n"
            r"$$\begin{vmatrix} 2+(-1) & 2+0 & 2+0 & \cdots & 2+0 \\ 2+0 & 2+0 & 2+0 & \cdots & 2+0 \\ 2+0 & 2+0 & 2+1 & \cdots & 2+0 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 2+0 & 2+0 & 2+0 & \cdots & 2+(n-2) \end{vmatrix}=-2(n-2)!$$"
            "\n"
            r"（第 $2$ 行全为 $2$，拆分时第 $1$ 行第 $1$ 列取 $-1$，第 $k\;(k\geq 3)$ 行第 $k$ 列取 $k-2$，故第 $2$ 行必在其余行所取非零元的余项第 $2$ 列取 $2$，含两个相同行 $(2,2,\dots,2)$ 的拆分项均为 $0$，于是仅存主对角元乘积 $(-1)\cdot 2\cdot 1\cdot 2\cdots(n-2)=-2(n-2)!$）。"
            r"$(2),(3),(4)$ 均同法拆分：对 $(2)$ 将主对角元写为 $x+(a_{i}-x)$，对 $(3)$ 写为 $a_{i}+(x_{i}-a_{i})$，对 $(4)$ 写为 $a_{i}+x$，按行（或按列）拆分并舍去含两行成比例者，立即得出各公式。 $\square$"
        ),
    },
    "AA-P-0097": {
        "primary": (
            r"证明下列行列式的值均为 $0$：\n"
            r"(1) 当 $n\geq 3$ 时，$\begin{vmatrix} a_{1}-b_{1} & a_{1}-b_{2} & \cdots & a_{1}-b_{n} \\ a_{2}-b_{1} & a_{2}-b_{2} & \cdots & a_{2}-b_{n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{n}-b_{1} & a_{n}-b_{2} & \cdots & a_{n}-b_{n} \end{vmatrix}=0$；\n\n"
            r"(2) $\begin{vmatrix} a^{2} & (a+1)^{2} & (a-2)^{2} & (a+3)^{2} \\ b^{2} & (b+1)^{2} & (b-2)^{2} & (b+3)^{2} \\ c^{2} & (c+1)^{2} & (c-2)^{2} & (c+3)^{2} \\ d^{2} & (d+1)^{2} & (d-2)^{2} & (d+3)^{2} \end{vmatrix}=0$；\n\n"
            r"(3) 当 $n\geq 4$ 时，$\begin{vmatrix} (a_{1}+b_{1})^{2} & (a_{1}+b_{2})^{2} & \cdots & (a_{1}+b_{n})^{2} \\ (a_{2}+b_{1})^{2} & (a_{2}+b_{2})^{2} & \cdots & (a_{2}+b_{n})^{2} \\ \vdots & \vdots & \ddots & \vdots \\ (a_{n}+b_{1})^{2} & (a_{n}+b_{2})^{2} & \cdots & (a_{n}+b_{n})^{2} \end{vmatrix}=0$；\n\n"
            r"(4) 当 $n\geq 3$ 时，$\begin{vmatrix} a_{1}+b_{1}c_{1} & a_{2}+b_{1}c_{2} & \cdots & a_{n}+b_{1}c_{n} \\ a_{1}+b_{2}c_{1} & a_{2}+b_{2}c_{2} & \cdots & a_{n}+b_{2}c_{n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{1}+b_{n}c_{1} & a_{2}+b_{n}c_{2} & \cdots & a_{n}+b_{n}c_{n} \end{vmatrix}=0$。"
        ),
    },
    "AA-P-0099": {
        "secondary": r"**解答.** 两个行列式的值都等于 Vandermonde 行列式的值，即 $\displaystyle\prod_{1\leq j<i\leq n}(x_{i}-x_{j})$。对 $(1)$ 直接由上到下把第 $i$ 行的 $-1$ 倍加到第 $i+1$ 行，从后向前逐行消去低次项即化为标准 Vandermonde 行列式；对 $(2)$ 可由第 $1$ 列开始依次对后面各列消去低次项（利用 $x_i^{k}$ 的线性组合）亦化为 Vandermonde 行列式。 $\square$",
    },
    "AA-P-0100": {
        "secondary": (
            r"**解答（注）. ** 在已知等式中取 $x=1$，然后将左边行列式与 $|A|$ 都利用后一列的 $(-1)$ 倍加到前一列，就有"
            "\n"
            r"$$\begin{vmatrix} a_{11}-a_{12} & a_{12}-a_{13} & \cdots & a_{1,n-1}-a_{1n} & a_{1n}+1 \\ a_{21}-a_{22} & a_{22}-a_{23} & \cdots & a_{2,n-1}-a_{2n} & a_{2n}+1 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ a_{n1}-a_{n2} & a_{n2}-a_{n3} & \cdots & a_{n,n-1}-a_{nn} & a_{nn}+1 \end{vmatrix}=\begin{vmatrix} a_{11}-a_{12} & a_{12}-a_{13} & \cdots & a_{1,n-1}-a_{1n} & a_{1n} \\ a_{21}-a_{22} & a_{22}-a_{23} & \cdots & a_{2,n-1}-a_{2n} & a_{2n} \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ a_{n1}-a_{n2} & a_{n2}-a_{n3} & \cdots & a_{n,n-1}-a_{nn} & a_{nn} \end{vmatrix}+\sum_{i=1}^{n}\sum_{j=1}^{n}A_{ij}.$$"
            "\n"
            r"按最后一列拆分相减即得"
            "\n"
            r"$$\begin{vmatrix} a_{11}-a_{12} & a_{12}-a_{13} & \cdots & a_{1,n-1}-a_{1n} & 1 \\ a_{21}-a_{22} & a_{22}-a_{23} & \cdots & a_{2,n-1}-a_{2n} & 1 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ a_{n1}-a_{n2} & a_{n2}-a_{n3} & \cdots & a_{n,n-1}-a_{nn} & 1 \end{vmatrix}=\sum_{i=1}^{n}\sum_{j=1}^{n}A_{ij}. \quad \square$$"
        ),
    },
    "AA-P-0102": {
        "primary": r"已知 $A$ 和 $B$ 是 $3\times 3$ 的实矩阵，用 $\det(A)$ 表示 $A$ 的行列式，若 $\det(A)=\det(B)=\det(A+B)=\det(A-B)=0$，证明：对任意 $x,y\in\mathbb{R}$，都有 $\det(xA+yB)=0$。",
        "secondary": (
            r"**解答.** 设 $A=(\alpha_{1},\alpha_{2},\alpha_{3}),\; B=(\beta_{1},\beta_{2},\beta_{3})$，则 $xA+yB=(x\alpha_{1}+y\beta_{1},\, x\alpha_{2}+y\beta_{2},\, x\alpha_{3}+y\beta_{3})$，记"
            "\n"
            r"$$a=\det(\alpha_{1},\alpha_{2},\beta_{3})+\det(\alpha_{1},\beta_{2},\alpha_{3})+\det(\beta_{1},\alpha_{2},\alpha_{3}),$$"
            "\n"
            r"$$b=\det(\beta_{1},\beta_{2},\alpha_{3})+\det(\beta_{1},\alpha_{2},\beta_{3})+\det(\alpha_{1},\beta_{2},\beta_{3}).$$"
            "\n"
            r"将 $\det(xA+yB)$ 按列拆分为 $8$ 个行列式之和，得"
            "\n"
            r"$$\det(xA+yB)=x^{3}\det(A)+x^{2}ya+xy^{2}b+y^{3}\det(B)=x^{2}ya+xy^{2}b.$$"
            "\n"
            r"分别取 $(x,y)=(1,1)$ 和 $(1,-1)$，有 $\det(A+B)=a+b=0$，且 $\det(A-B)=-a+b=0$，解得 $a=b=0$。于是对任意 $x,y\in\mathbb{R}$，恒有 $\det(xA+yB)=x^{2}ya+xy^{2}b=0$。 $\square$"
        ),
    },
    "AA-P-0103": {
        "secondary": (
            r"**解答.** 利用小拆分法："
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} b+(x-b) & a & a & \cdots & a \\ b+0 & x & a & \cdots & a \\ b+0 & b & x & \cdots & a \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b+0 & b & b & \cdots & x \end{vmatrix} \\ &= (x-b)D_{n-1} + \begin{vmatrix} b & a & a & \cdots & a \\ b & x & a & \cdots & a \\ b & b & x & \cdots & a \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & x \end{vmatrix} \\ &= (x-b)D_{n-1} + \begin{vmatrix} b & 0 & 0 & \cdots & 0 \\ b & x-a & 0 & \cdots & 0 \\ b & b-a & x-a & \cdots & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b-a & b-a & \cdots & x-a \end{vmatrix} = (x-b)D_{n-1}+b(x-a)^{n-1}. \end{aligned}$$"
            "\n"
            r"由 $a,b$ 对称性亦有 $D_{n}=(x-a)D_{n-1}+a(x-b)^{n-1}$，联立消去 $D_{n-1}$："
            "\n"
            r"$$\begin{cases} (x-a)D_{n}=(x-a)(x-b)D_{n-1}+b(x-a)^{n}, \\ (x-b)D_{n}=(x-a)(x-b)D_{n-1}+a(x-b)^{n}, \end{cases}$$"
            "\n"
            r"两式相减即得（当 $a\neq b$ 时）"
            "\n"
            r"$$D_{n}=\frac{b(x-a)^{n}-a(x-b)^{n}}{b-a};$$"
            "\n"
            r"当 $a=b$ 时即为命题 $2.2.1$，结果为 $D_{n}=[x+(n-1)a](x-a)^{n-1}$。 $\square$"
        ),
    },
    "AA-P-0104": {
        "primary": (
            r"设 $a\neq b$，计算行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} x_{1} & a & a & \cdots & a \\ b & x_{2} & a & \cdots & a \\ b & b & x_{3} & \cdots & a \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & b & b & \cdots & x_{n} \end{vmatrix}=\frac{1}{a-b}\left[a\prod_{i=1}^{n}(x_{i}-b)-b\prod_{i=1}^{n}(x_{i}-a)\right].$$"
        ),
    },
    "AA-P-0105": {
        "primary": (
            r"求 $n\;(n\geq 2)$ 阶行列式 $D_{n}$ 的值，其中"
            "\n"
            r"$$D_{n}=\begin{vmatrix} \lambda & a & a & \cdots & a \\ b & \alpha & \beta & \cdots & \beta \\ b & \beta & \alpha & \cdots & \beta \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & \beta & \beta & \cdots & \alpha \end{vmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 当 $n\geq 2$ 时，将 $\lambda$ 拆写为 $(\lambda-a)+a$ 并按第 $1$ 行拆分："
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} \lambda-a & 0 & 0 & \cdots & 0 \\ b & \alpha & \beta & \cdots & \beta \\ b & \beta & \alpha & \cdots & \beta \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & \beta & \beta & \cdots & \alpha \end{vmatrix} + \begin{vmatrix} a & a & a & \cdots & a \\ b & \alpha & \beta & \cdots & \beta \\ b & \beta & \alpha & \cdots & \beta \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ b & \beta & \beta & \cdots & \alpha \end{vmatrix} \\ &= (\lambda-a)\begin{vmatrix} \alpha & \beta & \cdots & \beta \\ \beta & \alpha & \cdots & \beta \\ \vdots & \vdots & \ddots & \vdots \\ \beta & \beta & \cdots & \alpha \end{vmatrix}_{n-1} + \begin{vmatrix} a & a & a & \cdots & a \\ 0 & \alpha-b & \beta-b & \cdots & \beta-b \\ 0 & \beta-b & \alpha-b & \cdots & \beta-b \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & \beta-b & \beta-b & \cdots & \alpha-b \end{vmatrix} \\ &= (\lambda-a)[\alpha+(n-2)\beta](\alpha-\beta)^{n-2}+a[(\alpha-b)+(n-2)(\beta-b)](\alpha-\beta)^{n-2} \\ &= [\lambda\alpha+(n-2)\lambda\beta-(n-1)ab](\alpha-\beta)^{n-2}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0106": {
        "secondary": (
            r"**解答.** 从第 $1$ 行开始，每一行减去下一行（第 $n$ 行保留），再将第 $1$ 列加到之后的每一列上，可得"
            "\n"
            r"$$\begin{aligned} |A| &= \begin{vmatrix} 0 & 1 & 2 & \cdots & n-2 & n-1 \\ 1 & 0 & 1 & \cdots & n-3 & n-2 \\ 2 & 1 & 0 & \cdots & n-4 & n-3 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ n-2 & n-3 & n-4 & \cdots & 0 & 1 \\ n-1 & n-2 & n-3 & \cdots & 1 & 0 \end{vmatrix} = \begin{vmatrix} -1 & 1 & 1 & \cdots & 1 & 1 \\ -1 & -1 & 1 & \cdots & 1 & 1 \\ -1 & -1 & -1 & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ -1 & -1 & -1 & \cdots & -1 & 1 \\ n-1 & n-2 & n-3 & \cdots & 1 & 0 \end{vmatrix} \\ &= \begin{vmatrix} -1 & 0 & 0 & \cdots & 0 & 0 \\ -1 & -2 & 0 & \cdots & 0 & 0 \\ -1 & -2 & -2 & \cdots & 0 & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ -1 & -2 & -2 & \cdots & -2 & 0 \\ n-1 & 2n-3 & 2n-4 & \cdots & n & n-1 \end{vmatrix}=(-1)^{n-1}(n-1)2^{n-2}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0107": {
        "secondary": (
            r"**解答.** 从第 $2$ 行开始，每一行的 $(-1)$ 倍依次加到上一行，再将最后一列的 $(-1)$ 倍加到每一列，就有"
            "\n"
            r"$$\begin{aligned} &\begin{vmatrix} 1 & 2 & 3 & \cdots & n-1 & n \\ n & 1 & 2 & \cdots & n-2 & n-1 \\ n-1 & n & 1 & \cdots & n-3 & n-2 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 3 & 4 & 5 & \cdots & 1 & 2 \\ 2 & 3 & 4 & \cdots & n & 1 \end{vmatrix} = \begin{vmatrix} 1-n & 1 & 1 & \cdots & 1 & 1 \\ 1 & 1-n & 1 & \cdots & 1 & 1 \\ 1 & 1 & 1-n & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 1 & 1 & 1 & \cdots & 1-n & 1 \\ 2 & 3 & 4 & \cdots & n & 1 \end{vmatrix} \\ &= \begin{vmatrix} -n & 0 & 0 & \cdots & 0 & 1 \\ 0 & -n & 0 & \cdots & 0 & 1 \\ 0 & 0 & -n & \cdots & 0 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & -n & 1 \\ 1 & 2 & 3 & \cdots & n-1 & 1 \end{vmatrix} = \begin{vmatrix} -n & 0 & 0 & \cdots & 0 & 0 \\ 0 & -n & 0 & \cdots & 0 & 0 \\ 0 & 0 & -n & \cdots & 0 & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & -n & 0 \\ 1 & 2 & 3 & \cdots & n-1 & 1+\dfrac{1+2+\cdots+(n-1)}{n} \end{vmatrix} \\ &= (-n)^{n-1}\left(1+\frac{n-1}{2}\right)=\frac{n+1}{2}(-n)^{n-1}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0108": {
        "primary": (
            r"计算 $n$ 阶循环行列式"
            "\n"
            r"$$\begin{vmatrix} 1 & 2 & \cdots & n-1 & n \\ 2 & 3 & \cdots & n & 1 \\ 3 & 4 & \cdots & 1 & 2 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ n & 1 & \cdots & n-2 & n-1 \end{vmatrix}=(-1)^{\frac{n(n-1)}{2}}\frac{n^{n-1}(n+1)}{2}.$$"
        ),
        "secondary": (
            r"**解答.** 从最后一行开始，上一行的 $(-1)$ 倍依次加到下一行，然后由最后一列开始逐列调整可得"
            "\n"
            r"$$\begin{aligned} &\begin{vmatrix} 1 & 2 & \cdots & n-1 & n \\ 2 & 3 & \cdots & n & 1 \\ 3 & 4 & \cdots & 1 & 2 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ n & 1 & \cdots & n-2 & n-1 \end{vmatrix} = \begin{vmatrix} 1 & 2 & \cdots & n-1 & n \\ 1 & 1 & \cdots & 1 & 1-n \\ 1 & 1 & \cdots & 1-n & 1 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 1 & 1-n & \cdots & 1 & 1 \end{vmatrix} = \begin{vmatrix} 1 & 1 & \cdots & n-2 & n-1 \\ 1 & 0 & \cdots & 0 & -n \\ 1 & 0 & \cdots & -n & 0 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 1 & -n & \cdots & 0 & 0 \end{vmatrix} \\ &= \begin{vmatrix} 1+\frac{1}{n}+\cdots+\frac{n-1}{n} & 1 & \cdots & n-2 & n-1 \\ 0 & 0 & \cdots & 0 & -n \\ 0 & 0 & \cdots & -n & 0 \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & -n & \cdots & 0 & 0 \end{vmatrix} = \left[1+\frac{1}{2}(n-1)\right]\begin{vmatrix} 0 & \cdots & 0 & -n \\ 0 & \cdots & -n & 0 \\ \vdots & \ddots & \vdots & \vdots \\ -n & \cdots & 0 & 0 \end{vmatrix} \\ &= \frac{n+1}{2}(-1)^{\frac{(n-1)(n-2)}{2}}(-n)^{n-1} = (-1)^{\frac{n(n-1)}{2}}\frac{n^{n-1}(n+1)}{2}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0109": {
        "primary": (
            r"计算 $n$ 阶行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} 1 & 2 & 3 & \cdots & n \\ x & 1 & 2 & \cdots & n-1 \\ x & x & 1 & \cdots & n-2 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ x & x & x & \cdots & 1 \end{vmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 从第 $2$ 行开始，每一行的 $(-1)$ 倍依次加到上一行，然后结合拆分法可得"
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} 1-x & 1 & 1 & \cdots & 1 & 1 \\ 0 & 1-x & 1 & \cdots & 1 & 1 \\ 0 & 0 & 1-x & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 1-x & 1 \\ x & x & x & \cdots & x & 1 \end{vmatrix} = \begin{vmatrix} 1-x & 1 & 1 & \cdots & 1 & 1 \\ 0 & 1-x & 1 & \cdots & 1 & 1 \\ 0 & 0 & 1-x & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 1-x & 1 \\ x & x & x & \cdots & x & x+(1-x) \end{vmatrix} \\ &= \begin{vmatrix} 1-x & 1 & 1 & \cdots & 1 & 1 \\ 0 & 1-x & 1 & \cdots & 1 & 1 \\ 0 & 0 & 1-x & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 1-x & 1 \\ x & x & x & \cdots & x & x \end{vmatrix} + \begin{vmatrix} 1-x & 1 & 1 & \cdots & 1 & 1 \\ 0 & 1-x & 1 & \cdots & 1 & 1 \\ 0 & 0 & 1-x & \cdots & 1 & 1 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 1-x & 1 \\ 0 & 0 & 0 & \cdots & 0 & 1-x \end{vmatrix} \\ &= \begin{vmatrix} -x & 0 & 0 & \cdots & 0 & 0 \\ -1 & -x & 0 & \cdots & 0 & 0 \\ -1 & -1 & -x & \cdots & 0 & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ -1 & -1 & -1 & \cdots & -x & 0 \\ x & x & x & \cdots & x & x \end{vmatrix} + (1-x)^{n} = (-1)^{n-1}x^{n}+(1-x)^{n}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0110": {
        "primary": (
            r"计算 $n$ 阶行列式 $D_{n}$，其中"
            "\n"
            r"$$D_{n}=\begin{vmatrix} \alpha+\beta & \alpha\beta & 0 & \cdots & 0 \\ 1 & \alpha+\beta & \alpha\beta & \ddots & \vdots \\ 0 & 1 & \alpha+\beta & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & \alpha\beta \\ 0 & \cdots & 0 & 1 & \alpha+\beta \end{vmatrix}.$$"
        ),
        "secondary": r"**答案.** 当 $\alpha\neq\beta$ 时，$D_{n}=\dfrac{\alpha^{n+1}-\beta^{n+1}}{\alpha-\beta}$；当 $\alpha=\beta$ 时，$D_{n}=(n+1)\alpha^{n}$。 $\square$",
    },
    "AA-P-0111": {
        "primary": (
            r"(1) 计算 $n$ 阶行列式 $\begin{vmatrix} 9 & 5 & 0 & \cdots & 0 \\ 4 & 9 & 5 & \ddots & \vdots \\ 0 & 4 & 9 & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & 5 \\ 0 & \cdots & 0 & 4 & 9 \end{vmatrix}$；\n\n"
            r"(2) 计算 $n$ 阶行列式 $\begin{vmatrix} 0 & 1 & 0 & \cdots & 0 \\ 1 & 0 & 1 & \ddots & \vdots \\ 0 & 1 & 0 & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & 1 \\ 0 & \cdots & 0 & 1 & 0 \end{vmatrix}$；\n\n"
            r"(3) 计算 $n$ 阶行列式 $\begin{vmatrix} 1 & -1 & 0 & \cdots & 0 \\ 1 & 1 & -1 & \ddots & \vdots \\ 0 & 1 & 1 & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & -1 \\ 0 & \cdots & 0 & 1 & 1 \end{vmatrix}$；\n\n"
            r"(4) 计算 $n$ 阶行列式 $\begin{vmatrix} 2 & -1 & 0 & \cdots & 0 \\ -1 & 2 & -1 & \ddots & \vdots \\ 0 & -1 & 2 & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & -1 \\ 0 & \cdots & 0 & -2 & 2 \end{vmatrix}$。"
        ),
    },
    "AA-P-0112": {
        "primary": (
            r"计算 $n$ 阶行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} 1+x^{2} & x & 0 & \cdots & 0 \\ x & 1+x^{2} & x & \ddots & \vdots \\ 0 & x & 1+x^{2} & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & x \\ 0 & \cdots & 0 & x & 1+x^{2} \end{vmatrix}.$$"
        ),
    },
    "AA-P-0113": {
        "primary": (
            r"计算 $n$ 阶行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} 1-a_{1} & a_{2} & 0 & \cdots & 0 \\ -1 & 1-a_{2} & a_{3} & \ddots & \vdots \\ 0 & -1 & 1-a_{3} & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & a_{n} \\ 0 & \cdots & 0 & -1 & 1-a_{n} \end{vmatrix}.$$"
        ),
    },
    "AA-P-0114": {
        "primary": (
            r"设 $\alpha\in\mathbb{R}$，证明："
            "\n"
            r"$$D_{n}=\begin{vmatrix} \cos\alpha & 1 & 0 & \cdots & 0 \\ 1 & 2\cos\alpha & 1 & \ddots & \vdots \\ 0 & 1 & 2\cos\alpha & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & 1 \\ 0 & \cdots & 0 & 1 & 2\cos\alpha \end{vmatrix}=\cos n\alpha.$$"
        ),
    },
    "AA-P-0115": {
        "primary": (
            r"解答如下问题：\n"
            r"(1) 设 $\alpha\in(0,\pi)$，计算 $n$ 阶行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} 2\cos\alpha & 1 & 0 & \cdots & 0 \\ 1 & 2\cos\alpha & 1 & \ddots & \vdots \\ 0 & 1 & 2\cos\alpha & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & 1 \\ 0 & \cdots & 0 & 1 & 2\cos\alpha \end{vmatrix};$$"
            "\n"
            r"(2) 已知正整数 $p,q$ 满足 $p<q,\; (p,q)=1$，且 $\cos\frac{p}{q}\pi\in\mathbb{Q}$，证明：$\frac{p}{q}\in\left\{\frac{1}{3},\frac{1}{2},\frac{2}{3}\right\}$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 将 $D_{n}$ 按照最后一列展开，易知 $D_{n}=2(\cos\alpha)D_{n-1}-D_{n-2}$。"
            r"考虑特征方程 $x^{2}-2x\cos\alpha+1=0$，因 $\sin\alpha\neq 0$，两互异根为 $x_{1,2}=\cos\alpha\pm i\sin\alpha$，于是"
            "\n"
            r"$$D_{n}=\frac{x_{1}^{n+1}-x_{2}^{n+1}}{x_{1}-x_{2}}=\frac{\sin(n+1)\alpha}{\sin\alpha}.$$"
            "\n\n"
            r"$(2)$ 记 $q-1$ 阶行列式"
            "\n"
            r"$$f(x)=\begin{vmatrix} x & 1 & 0 & \cdots & 0 \\ 1 & x & 1 & \ddots & \vdots \\ 0 & 1 & x & \ddots & 0 \\ \vdots & \ddots & \ddots & \ddots & 1 \\ 0 & \cdots & 0 & 1 & x \end{vmatrix}.$$"
            "\n"
            r"显然 $f(x)$ 是首一的 $q-1$ 次整系数多项式。由 $(1)$，$f(2\cos\alpha)=\dfrac{\sin q\alpha}{\sin\alpha}\;(\alpha\in(0,\pi))$。"
            r"取 $\alpha=\frac{p}{q}\pi\in(0,\pi)$，有"
            "\n"
            r"$$f\left(2\cos\frac{p}{q}\pi\right)=\frac{\sin p\pi}{\sin\frac{p}{q}\pi}=0.$$"
            "\n"
            r"这说明 $2\cos\frac{p}{q}\pi$ 是首一整系数多项式 $f(x)$ 的有理根，故必为整数；又 $2\cos\frac{p}{q}\pi\in(-2,2)$，所以 $2\cos\frac{p}{q}\pi\in\{-1,0,1\}$，即 $\frac{p}{q}\in\left\{\frac{1}{3},\frac{1}{2},\frac{2}{3}\right\}$。 $\square$"
            "\n\n"
            r"注. 对 $n$ 阶实对称三对角阵 $A=\operatorname{tridiag}(-1,0,-1)$，其全部特征值为 $\pm 2\cos\frac{k\pi}{n+1}\;(k=1,2,\dots,n)$（与对称反号等价，即 $2\cos\frac{k\pi}{n+1}$ 互为相反数成对出现）。"
        ),
    },
    "AA-P-0117": {
        "primary": (
            r"计算行列式"
            "\n"
            r"$$|A|=\begin{vmatrix} x_{1}+a_{1}b_{1} & x_{1}+a_{1}b_{2} & \cdots & x_{1}+a_{1}b_{n} \\ x_{2}+a_{2}b_{1} & x_{2}+a_{2}b_{2} & \cdots & x_{2}+a_{2}b_{n} \\ \vdots & \vdots & \ddots & \vdots \\ x_{n}+a_{n}b_{1} & x_{n}+a_{n}b_{2} & \cdots & x_{n}+a_{n}b_{n} \end{vmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 当 $n=1$ 时，$|A|=x_{1}+a_{1}b_{1}$；当 $n=2$ 时，"
            "\n"
            r"$$|A|=\begin{vmatrix} x_{1}+a_{1}b_{1} & x_{1}+a_{1}b_{2} \\ x_{2}+a_{2}b_{1} & x_{2}+a_{2}b_{2} \end{vmatrix}=\det\left[\begin{pmatrix} x_{1} & a_{1} \\ x_{2} & a_{2} \end{pmatrix}\begin{pmatrix} 1 & 1 \\ b_{1} & b_{2} \end{pmatrix}\right]=(x_{1}a_{2}-x_{2}a_{1})(b_{2}-b_{1});$$"
            "\n"
            r"当 $n\geq 3$ 时，由于"
            "\n"
            r"$$A=\begin{pmatrix} x_{1} & a_{1} \\ x_{2} & a_{2} \\ \vdots & \vdots \\ x_{n} & a_{n} \end{pmatrix}\begin{pmatrix} 1 & 1 & \cdots & 1 \\ b_{1} & b_{2} & \cdots & b_{n} \end{pmatrix},$$"
            "\n"
            r"故 $r(A)\leq 2<n$，从而 $|A|=0$。 $\square$"
        ),
    },
    "AA-P-0118": {
        "secondary": (
            r"**解答.** 当 $n=1$ 时，$|A|=\sin(\alpha_{1}+\beta_{1})$；当 $n=2$ 时，$|A|=\sin(\alpha_{1}+\beta_{1})\sin(\alpha_{2}+\beta_{2})-\sin(\alpha_{1}+\beta_{2})\sin(\alpha_{2}+\beta_{1})$；当 $n>2$ 时，由两角和正弦公式有"
            "\n"
            r"$$A=\begin{pmatrix} \sin\alpha_{1} & \cos\alpha_{1} \\ \sin\alpha_{2} & \cos\alpha_{2} \\ \vdots & \vdots \\ \sin\alpha_{n} & \cos\alpha_{n} \end{pmatrix}\begin{pmatrix} \cos\beta_{1} & \cos\beta_{2} & \cdots & \cos\beta_{n} \\ \sin\beta_{1} & \sin\beta_{2} & \cdots & \sin\beta_{n} \end{pmatrix},$$"
            "\n"
            r"所以 $r(A)\leq 2<n$，于是当 $n>2$ 时 $|A|=0$。 $\square$"
        ),
    },
    "AA-P-0119": {
        "secondary": (
            r"**解答.** 注意到"
            "\n"
            r"$$A=\begin{pmatrix} a_{1}^{2} & 2a_{1} & 1 \\ a_{2}^{2} & 2a_{2} & 1 \\ \vdots & \vdots & \vdots \\ a_{n}^{2} & 2a_{n} & 1 \end{pmatrix}\begin{pmatrix} 1 & 1 & \cdots & 1 \\ b_{1} & b_{2} & \cdots & b_{n} \\ b_{1}^{2} & b_{2}^{2} & \cdots & b_{n}^{2} \end{pmatrix},$$"
            "\n"
            r"当 $n\geq 4$ 时，$r(A)\leq 3<n$，故 $|A|=0$。 $\square$"
        ),
    },
    "AA-P-0126": {
        "secondary": (
            r"**解答.** $(1)$ 利用打洞原理，有"
            "\n"
            r"$$\begin{aligned} D_{n} &= \det\left[E_{n}+\begin{pmatrix} a_{1} & 1 \\ \vdots & \vdots \\ a_{n} & 1 \end{pmatrix}\begin{pmatrix} 1 & \cdots & 1 \\ x_{1} & \cdots & x_{n} \end{pmatrix}\right] = \det\left[E_{2}+\begin{pmatrix} 1 & \cdots & 1 \\ x_{1} & \cdots & x_{n} \end{pmatrix}\begin{pmatrix} a_{1} & 1 \\ \vdots & \vdots \\ a_{n} & 1 \end{pmatrix}\right] \\ &= \begin{vmatrix} 1+\displaystyle\sum_{i=1}^{n}a_{i} & n \\ \displaystyle\sum_{i=1}^{n}a_{i}x_{i} & 1+\displaystyle\sum_{i=1}^{n}x_{i} \end{vmatrix} = \left(1+\sum_{i=1}^{n}a_{i}\right)\left(1+\sum_{i=1}^{n}x_{i}\right)-n\sum_{i=1}^{n}a_{i}x_{i}. \end{aligned}$$"
            "\n\n"
            r"$(2)$ 同理利用打洞原理，有"
            "\n"
            r"$$\begin{aligned} D_{n} &= \det\left[-E_{n}+\begin{pmatrix} a_{1} & 1 \\ \vdots & \vdots \\ a_{n} & 1 \end{pmatrix}\begin{pmatrix} a_{1} & \cdots & a_{n} \\ 1 & \cdots & 1 \end{pmatrix}\right] = (-1)^{n}\det\left[E_{n}-\begin{pmatrix} a_{1} & 1 \\ \vdots & \vdots \\ a_{n} & 1 \end{pmatrix}\begin{pmatrix} a_{1} & \cdots & a_{n} \\ 1 & \cdots & 1 \end{pmatrix}\right] \\ &= (-1)^{n}\det\left[E_{2}-\begin{pmatrix} a_{1} & \cdots & a_{n} \\ 1 & \cdots & 1 \end{pmatrix}\begin{pmatrix} a_{1} & 1 \\ \vdots & \vdots \\ a_{n} & 1 \end{pmatrix}\right] = (-1)^{n}\begin{vmatrix} 1-\displaystyle\sum_{i=1}^{n}a_{i}^{2} & -\displaystyle\sum_{i=1}^{n}a_{i} \\ -\displaystyle\sum_{i=1}^{n}a_{i} & 1-n \end{vmatrix} \\ &= (-1)^{n}\left[(1-n)\left(1-\sum_{i=1}^{n}a_{i}^{2}\right)-\left(\sum_{i=1}^{n}a_{i}\right)^{2}\right]. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0128": {
        "primary": r"计算 $n$ 阶行列式" "\n" r"$$D=\left|\frac{1-\alpha_{i}^{n}\beta_{j}^{n}}{1-\alpha_{i}\beta_{j}}\right|_{n\times n}.$$",
        "secondary": (
            r"**解答.** 当 $\alpha_{i}\beta_{j}\neq 1$ 时（一般情形下由多项式连续性一致），利用 $\frac{1-x^{n}}{1-x}=1+x+\cdots+x^{n-1}$ 化为矩阵乘积的行列式："
            "\n"
            r"$$D=\begin{vmatrix} 1+\alpha_{1}\beta_{1}+\cdots+\alpha_{1}^{n-1}\beta_{1}^{n-1} & \cdots & 1+\alpha_{1}\beta_{n}+\cdots+\alpha_{1}^{n-1}\beta_{n}^{n-1} \\ \vdots & \ddots & \vdots \\ 1+\alpha_{n}\beta_{1}+\cdots+\alpha_{n}^{n-1}\beta_{1}^{n-1} & \cdots & 1+\alpha_{n}\beta_{n}+\cdots+\alpha_{n}^{n-1}\beta_{n}^{n-1} \end{vmatrix}=\det\left[\begin{pmatrix} 1 & \alpha_{1} & \cdots & \alpha_{1}^{n-1} \\ 1 & \alpha_{2} & \cdots & \alpha_{2}^{n-1} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & \alpha_{n} & \cdots & \alpha_{n}^{n-1} \end{pmatrix}\begin{pmatrix} 1 & 1 & \cdots & 1 \\ \beta_{1} & \beta_{2} & \cdots & \beta_{n} \\ \vdots & \vdots & \ddots & \vdots \\ \beta_{1}^{n-1} & \beta_{2}^{n-1} & \cdots & \beta_{n}^{n-1} \end{pmatrix}\right].$$"
            "\n"
            r"结合 Vandermonde 行列式即得"
            "\n"
            r"$$D=\prod_{1\leq j<i\leq n}[(\alpha_{i}-\alpha_{j})(\beta_{i}-\beta_{j})]. \quad \square$$"
        ),
    },
    "AA-P-0129": {
        "primary": (
            r"计算 $n$ 阶行列式"
            "\n"
            r"$$D=\begin{vmatrix} n & \sum_{i=1}^{n}a_{i} & \sum_{i=1}^{n}a_{i}^{2} & \cdots & \sum_{i=1}^{n}a_{i}^{n-1} \\ \sum_{i=1}^{n}a_{i} & \sum_{i=1}^{n}a_{i}^{2} & \sum_{i=1}^{n}a_{i}^{3} & \cdots & \sum_{i=1}^{n}a_{i}^{n} \\ \sum_{i=1}^{n}a_{i}^{2} & \sum_{i=1}^{n}a_{i}^{3} & \sum_{i=1}^{n}a_{i}^{4} & \cdots & \sum_{i=1}^{n}a_{i}^{n+1} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ \sum_{i=1}^{n}a_{i}^{n-1} & \sum_{i=1}^{n}a_{i}^{n} & \sum_{i=1}^{n}a_{i}^{n+1} & \cdots & \sum_{i=1}^{n}a_{i}^{2n-2} \end{vmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 利用矩阵乘法与 Vandermonde 行列式有"
            "\n"
            r"$$D=\det\left[\begin{pmatrix} 1 & 1 & \cdots & 1 \\ a_{1} & a_{2} & \cdots & a_{n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{1}^{n-1} & a_{2}^{n-1} & \cdots & a_{n}^{n-1} \end{pmatrix}\begin{pmatrix} 1 & a_{1} & \cdots & a_{1}^{n-1} \\ 1 & a_{2} & \cdots & a_{2}^{n-1} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & a_{n} & \cdots & a_{n}^{n-1} \end{pmatrix}\right]=\prod_{1\leq j<i\leq n}(a_{i}-a_{j})^{2}. \quad \square$$"
        ),
    },
    "AA-P-0130": {
        "secondary": (
            r"**解答.** 根据二项式定理，$(a_{r}+b_{s})^{n}=\sum_{k=0}^{n}C_{n}^{k}a_{r}^{n-k}b_{s}^{k}$，故"
            "\n"
            r"$$|A|=\det\left[\begin{pmatrix} a_{0}^{n} & C_{n}^{1}a_{0}^{n-1} & \cdots & C_{n}^{n} \\ a_{1}^{n} & C_{n}^{1}a_{1}^{n-1} & \cdots & C_{n}^{n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{n}^{n} & C_{n}^{1}a_{n}^{n-1} & \cdots & C_{n}^{n} \end{pmatrix}\begin{pmatrix} 1 & 1 & \cdots & 1 \\ b_{0} & b_{1} & \cdots & b_{n} \\ \vdots & \vdots & \ddots & \vdots \\ b_{0}^{n} & b_{1}^{n} & \cdots & b_{n}^{n} \end{pmatrix}\right]=(-1)^{\frac{n(n+1)}{2}}C_{n}^{1}C_{n}^{2}\cdots C_{n}^{n}\prod_{0\leq j<i\leq n}(a_{i}-a_{j})(b_{i}-b_{j}). \quad \square$$"
        ),
    },
    "AA-P-0131": {
        "secondary": (
            r"**解答.** 方法一：注意到第 $k+1$ 行各项可写为 $f_{k}(x)=x^{k}+a_{k,1}x^{k-1}+\cdots+a_{kk}$，因此可将矩阵按行表示为下三角矩阵乘以 Vandermonde 矩阵："
            "\n"
            r"$$D_{n}=\det\left[\begin{pmatrix} 1 & 0 & 0 & \cdots & 0 \\ a_{11} & 1 & 0 & \cdots & 0 \\ a_{22} & a_{21} & 1 & \cdots & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{n-1,n-1} & a_{n-1,n-2} & a_{n-1,n-3} & \cdots & 1 \end{pmatrix}\begin{pmatrix} 1 & 1 & \cdots & 1 \\ x_{1} & x_{2} & \cdots & x_{n} \\ x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \ddots & \vdots \\ x_{1}^{n-1} & x_{2}^{n-1} & \cdots & x_{n}^{n-1} \end{pmatrix}\right]=\prod_{1\leq j<i\leq n}(x_{i}-x_{j}).$$"
            "\n"
            r"方法二：利用例题 $2.2.5(2)$ 逐行用上方各行线性组合消去低次项亦立得。 $\square$"
        ),
    },
    "AA-P-0132": {
        "secondary": (
            r"**解答.** 注意到 $\cos 2\theta=2\cos^{2}\theta-1$，$\cos 3\theta=4\cos^{3}\theta-3\cos\theta$，将 $|A|$ 第 $1$ 行加到第 $3$ 行、第 $2$ 行的 $3$ 倍加到第 $4$ 行，结合 Vandermonde 行列式即得"
            "\n"
            r"$$|A|=\begin{vmatrix} 1 & 1 & 1 & 1 \\ \cos\theta_{1} & \cos\theta_{2} & \cos\theta_{3} & \cos\theta_{4} \\ 2\cos^{2}\theta_{1} & 2\cos^{2}\theta_{2} & 2\cos^{2}\theta_{3} & 2\cos^{2}\theta_{4} \\ 4\cos^{3}\theta_{1} & 4\cos^{3}\theta_{2} & 4\cos^{3}\theta_{3} & 4\cos^{3}\theta_{4} \end{vmatrix}=8\prod_{1\leq j<i\leq 4}(\cos\theta_{i}-\cos\theta_{j}). \quad \square$$"
            "\n\n"
            r"注. 一般地，由 De Moivre 公式可知 $\cos k\theta$ 为 $\cos\theta$ 的首项为 $2^{k-1}\cos^{k}\theta$ 的 $k$ 次多项式（$k\geq 1$），$\sin k\theta=(\sin\theta)\cdot g_{k-1}(\cos\theta)$ 且 $g_{k-1}$ 首项系数为 $2^{k-1}$，结合例题 $2.6.4$ 即得"
            "\n"
            r"$$\begin{vmatrix} 1 & 1 & \cdots & 1 \\ \cos\theta_{1} & \cos\theta_{2} & \cdots & \cos\theta_{n} \\ \cos 2\theta_{1} & \cos 2\theta_{2} & \cdots & \cos 2\theta_{n} \\ \vdots & \vdots & \ddots & \vdots \\ \cos(n-1)\theta_{1} & \cos(n-1)\theta_{2} & \cdots & \cos(n-1)\theta_{n} \end{vmatrix}=2^{\frac{1}{2}(n-1)(n-2)}\prod_{1\leq j<i\leq n}(\cos\theta_{i}-\cos\theta_{j}),$$"
            "\n"
            r"$$\begin{vmatrix} \sin\theta_{1} & \sin\theta_{2} & \cdots & \sin\theta_{n} \\ \sin 2\theta_{1} & \sin 2\theta_{2} & \cdots & \sin 2\theta_{n} \\ \vdots & \vdots & \ddots & \vdots \\ \sin n\theta_{1} & \sin n\theta_{2} & \cdots & \sin n\theta_{n} \end{vmatrix}=2^{\frac{1}{2}n(n-1)}\sin\theta_{1}\sin\theta_{2}\cdots\sin\theta_{n}\prod_{1\leq j<i\leq n}(\cos\theta_{i}-\cos\theta_{j}).$$"
        ),
    },
    "AA-P-0133": {
        "secondary": (
            r"**解答.** 构造 $(n+1)$ 阶 Vandermonde 行列式"
            "\n"
            r"$$D_{n+1}=\begin{vmatrix} 1 & 1 & \cdots & 1 & 1 \\ x_{1} & x_{2} & \cdots & x_{n} & x \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ x_{1}^{k-1} & x_{2}^{k-1} & \cdots & x_{n}^{k-1} & x^{k-1} \\ x_{1}^{k} & x_{2}^{k} & \cdots & x_{n}^{k} & x^{k} \\ x_{1}^{k+1} & x_{2}^{k+1} & \cdots & x_{n}^{k+1} & x^{k+1} \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} & x^{n} \end{vmatrix}=(x-x_{1})(x-x_{2})\cdots(x-x_{n})\prod_{1\leq j<i\leq n}(x_{i}-x_{j}).$$"
            "\n"
            r"将 $D_{n+1}$ 按最后一列展开，$x^{k}$ 的系数为 $(-1)^{(k+1)+(n+1)}D_{n}=(-1)^{n-k}D_{n}$；另一方面由右端 Vieta 展开知 $x^{k}$ 的系数为"
            "\n"
            r"$$(-1)^{n-k}\left(\sum_{1\leq i_{1}<i_{2}<\cdots<i_{n-k}\leq n}x_{i_{1}}x_{i_{2}}\cdots x_{i_{n-k}}\right)\prod_{1\leq j<i\leq n}(x_{i}-x_{j}),$$"
            "\n"
            r"对比系数即得"
            "\n"
            r"$$D_{n}=\left(\sum_{1\leq i_{1}<i_{2}<\cdots<i_{n-k}\leq n}x_{i_{1}}x_{i_{2}}\cdots x_{i_{n-k}}\right)\prod_{1\leq j<i\leq n}(x_{i}-x_{j}). \quad \square$$"
        ),
    },
    "AA-P-0134": {
        "primary": (
            r"已知 $n\geq 2$，计算行列式"
            "\n"
            r"$$D_{n}=\begin{vmatrix} a+x_{1} & a+x_{2} & \cdots & a+x_{n} \\ a+x_{1}^{2} & a+x_{2}^{2} & \cdots & a+x_{n}^{2} \\ \vdots & \vdots & \ddots & \vdots \\ a+x_{1}^{n} & a+x_{2}^{n} & \cdots & a+x_{n}^{n} \end{vmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 利用加边法与拆分法，结合 Vandermonde 行列式有"
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} 1 & a & a & \cdots & a \\ 0 & a+x_{1} & a+x_{2} & \cdots & a+x_{n} \\ 0 & a+x_{1}^{2} & a+x_{2}^{2} & \cdots & a+x_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & a+x_{1}^{n} & a+x_{2}^{n} & \cdots & a+x_{n}^{n} \end{vmatrix} = \begin{vmatrix} 1 & a & a & \cdots & a \\ -1 & x_{1} & x_{2} & \cdots & x_{n} \\ -1 & x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ -1 & x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} \end{vmatrix} \\ &= \begin{vmatrix} -a & a & a & \cdots & a \\ -1 & x_{1} & x_{2} & \cdots & x_{n} \\ -1 & x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ -1 & x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} \end{vmatrix} + \begin{vmatrix} 1+a & a & a & \cdots & a \\ 0 & x_{1} & x_{2} & \cdots & x_{n} \\ 0 & x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} \end{vmatrix} \\ &= -a\begin{vmatrix} 1 & 1 & \cdots & 1 \\ 1 & x_{1} & \cdots & x_{n} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & x_{1}^{n} & \cdots & x_{n}^{n} \end{vmatrix} + (1+a)\begin{vmatrix} x_{1} & x_{2} & \cdots & x_{n} \\ x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \ddots & \vdots \\ x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} \end{vmatrix} \\ &= \left[(1+a)\prod_{k=1}^{n}x_{k}-a\prod_{k=1}^{n}(x_{k}-1)\right]\prod_{1\leq j<i\leq n}(x_{i}-x_{j}). \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0135": {
        "secondary": (
            r"**解答.** 利用加边法（按首列向下依次将上一行加到下一行）再按首列拆分，结合 Vandermonde 行列式有"
            "\n"
            r"$$\begin{aligned} D_{n} &= -\begin{vmatrix} 0 & 1 & 1 & \cdots & 1 \\ -1 & x_{1}(x_{1}-1) & x_{2}(x_{2}-1) & \cdots & x_{n}(x_{n}-1) \\ 0 & x_{1}^{2}(x_{1}-1) & x_{2}^{2}(x_{2}-1) & \cdots & x_{n}^{2}(x_{n}-1) \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & x_{1}^{n-1}(x_{1}-1) & x_{2}^{n-1}(x_{2}-1) & \cdots & x_{n}^{n-1}(x_{n}-1) \end{vmatrix} \\ &= -\begin{vmatrix} 0 & 1 & 1 & \cdots & 1 \\ -1 & x_{1}^{2}-x_{1} & x_{2}^{2}-x_{2} & \cdots & x_{n}^{2}-x_{n} \\ -1 & x_{1}^{3}-x_{1} & x_{2}^{3}-x_{2} & \cdots & x_{n}^{3}-x_{n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ -1 & x_{1}^{n}-x_{1} & x_{2}^{n}-x_{2} & \cdots & x_{n}^{n}-x_{n} \end{vmatrix} \quad (\text{或由首行加减消去 }-1) \\ &= \begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ 1 & x_{1} & x_{2} & \cdots & x_{n} \\ 1 & x_{1}^{2} & x_{2}^{2} & \cdots & x_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 1 & x_{1}^{n} & x_{2}^{n} & \cdots & x_{n}^{n} \end{vmatrix} \text{与拆分项整理即得 } \left[\prod_{k=1}^{n}x_{k}-\prod_{k=1}^{n}(x_{k}-1)\right]\prod_{1\leq j<i\leq n}(x_{i}-x_{j}) \end{aligned}$$"
            "\n"
            r"（具体亦可直接把 $D_{n}$ 第 1 行拆分为 $(x_{1},\dots,x_{n})-(x_{1}-1,\dots,x_{n}-1)$：前项由后 $n-1$ 行提取 $(x_{k}-1)$ 后等价于 $\prod_{k=1}^{n}x_{k}\cdot\prod(x_{i}-x_{j})$，后项提取公因式即 $-\prod_{k=1}^{n}(x_{k}-1)\prod(x_{i}-x_{j})$）。 $\square$"
        ),
    },
    "AA-P-0136": {
        "secondary": (
            r"**解答.** 由加边法（再把第 $1$ 行的 $2,3,\dots,n$ 倍分别加到第 $2,3,\dots,n$ 行）结合 Vandermonde 行列式可知"
            "\n"
            r"$$\begin{aligned} D &= \begin{vmatrix} 1 & 1 & 1 & \cdots & 1 & 1 \\ 0 & 2^{n}-2 & 2^{n-1}-2 & \cdots & 2^{3}-2 & 2^{2}-2 \\ 0 & 3^{n}-3 & 3^{n-1}-3 & \cdots & 3^{3}-3 & 3^{2}-3 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & n^{n}-n & n^{n-1}-n & \cdots & n^{3}-n & n^{2}-n \end{vmatrix} = \begin{vmatrix} 1 & 1 & 1 & \cdots & 1 & 1 \\ 2 & 2^{n} & 2^{n-1} & \cdots & 2^{3} & 2^{2} \\ 3 & 3^{n} & 3^{n-1} & \cdots & 3^{3} & 3^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ n & n^{n} & n^{n-1} & \cdots & n^{3} & n^{2} \end{vmatrix} \\ &= n!\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 & 1 \\ 1 & 2^{n-1} & 2^{n-2} & \cdots & 2^{2} & 2 \\ 1 & 3^{n-1} & 3^{n-2} & \cdots & 3^{2} & 3 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 1 & n^{n-1} & n^{n-2} & \cdots & n^{2} & n \end{vmatrix} = (-1)^{\frac{(n-2)(n-1)}{2}}n!\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 & 1 \\ 1 & 2 & 2^{2} & \cdots & 2^{n-2} & 2^{n-1} \\ 1 & 3 & 3^{2} & \cdots & 3^{n-2} & 3^{n-1} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 1 & n & n^{2} & \cdots & n^{n-2} & n^{n-1} \end{vmatrix} \\ &= (-1)^{\frac{(n-2)(n-1)}{2}}1!\,2!\cdots n!. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0137": {
        "secondary": (
            r"**解答.** 系数行列式为 $D=\begin{vmatrix} 1 & 2 & \cdots & n \\ 1 & 2^{2} & \cdots & n^{2} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & 2^{n} & \cdots & n^{n} \end{vmatrix}=n!\begin{vmatrix} 1 & 1 & \cdots & 1 \\ 1 & 2 & \cdots & n \\ \vdots & \vdots & \ddots & \vdots \\ 1 & 2^{n-1} & \cdots & n^{n-1} \end{vmatrix}=1!\,2!\cdots n!$。"
            r"对任意 $k=1,2,\dots,n$，将第 $k$ 列换为 $(n+1,(n+1)^{2},\dots,(n+1)^{n})^{T}$ 得"
            "\n"
            r"$$D_{k}=\begin{vmatrix} 1 & \cdots & k-1 & n+1 & k+1 & \cdots & n \\ 1 & \cdots & (k-1)^{2} & (n+1)^{2} & (k+1)^{2} & \cdots & n^{2} \\ \vdots & \ddots & \vdots & \vdots & \vdots & \ddots & \vdots \\ 1 & \cdots & (k-1)^{n} & (n+1)^{n} & (k+1)^{n} & \cdots & n^{n} \end{vmatrix}=\frac{(n+1)!}{k}\begin{vmatrix} 1 & \cdots & 1 & 1 & 1 & \cdots & 1 \\ 1 & \cdots & k-1 & n+1 & k+1 & \cdots & n \\ \vdots & \ddots & \vdots & \vdots & \vdots & \ddots & \vdots \\ 1 & \cdots & (k-1)^{n-1} & (n+1)^{n-1} & (k+1)^{n-1} & \cdots & n^{n-1} \end{vmatrix}.$$"
            "\n"
            r"由 Cramer 法则并约去相同 Vandermonde 因子（仅涉及第 $k$ 列的差商）："
            "\n"
            r"$$x_{k}=\frac{D_{k}}{D}=\frac{n+1}{k}\cdot\frac{n(n-1)\cdots(n-k+2)\cdot(k-n)(k+1-n)\cdots(-1)}{(k-1)!(n-k)!}=\frac{n+1}{k}\cdot\frac{(-1)^{n-k}n!}{(k-1)!(n-k+1)!}=(-1)^{n-k}C_{n+1}^{k}. \quad \square$$"
        ),
    },
    "AA-P-0139": {
        "secondary": (
            r"**解答.** 由于 $0,1,\dots ,m+1$ 是 $m+2$ 个互异的数，由命题 $2.6.1$ 知存在次数小于等于 $m+1$ 的多项式 $F(x)$ 使得"
            "\n"
            r"$$\begin{cases} F(0)=0, \\ F(k)=\displaystyle\sum_{i=0}^{k-1} f(i), & k=1,2,\dots ,m+1. \end{cases}$$"
            "\n"
            r"这说明对任意 $k=0,1,2,\dots ,m$ 都有 $F(k+1)-F(k)=f(k)$，从而 $F(x+1)-F(x)-f(x)$ 是次数不超过 $m$ 的多项式或零多项式（因差分降次：$\partial(F(x+1)-F(x))\leq m$），又它有 $m+1$ 个互异根 $0,1,\dots,m$，所以必为零多项式，即 $F(x+1)-F(x)=f(x)$。于是结合 $F(0)=0$，对任意正整数 $n\geq 1$ 皆有"
            "\n"
            r"$$F(n)=F(0)+\sum_{k=0}^{n-1}(F(k+1)-F(k))=f(0)+f(1)+\cdots+f(n-1). \quad \square$$"
        ),
    },
    "AA-P-0140": {
        "primary": (
            r"证明（Cauchy 行列式）：当 $n\geq 2$ 且 $a_{i}+b_{j}\neq 0$ 时，有"
            "\n"
            r"$$D_{n}=\begin{vmatrix} \frac{1}{a_{1}+b_{1}} & \frac{1}{a_{1}+b_{2}} & \cdots & \frac{1}{a_{1}+b_{n}} \\ \frac{1}{a_{2}+b_{1}} & \frac{1}{a_{2}+b_{2}} & \cdots & \frac{1}{a_{2}+b_{n}} \\ \vdots & \vdots & \ddots & \vdots \\ \frac{1}{a_{n}+b_{1}} & \frac{1}{a_{n}+b_{2}} & \cdots & \frac{1}{a_{n}+b_{n}} \end{vmatrix}=\frac{\prod_{1\leq j<i\leq n}(a_{i}-a_{j})(b_{i}-b_{j})}{\prod_{i,j=1}^{n}(a_{i}+b_{j})}.$$"
        ),
        "secondary": (
            r"**解答.** 数学归纳法。当 $n=2$ 时，"
            "\n"
            r"$$D_{2}=\begin{vmatrix} \frac{1}{a_{1}+b_{1}} & \frac{1}{a_{1}+b_{2}} \\ \frac{1}{a_{2}+b_{1}} & \frac{1}{a_{2}+b_{2}} \end{vmatrix}=\frac{(a_{2}-a_{1})(b_{2}-b_{1})}{(a_{1}+b_{1})(a_{2}+b_{2})(a_{1}+b_{2})(a_{2}+b_{1})},$$"
            "\n"
            r"命题成立。假设命题对 $n-1$ 阶成立，考虑 $n$ 阶情形：将 $D_{n}$ 最后一列的 $(-1)$ 倍加到前 $n-1$ 列，再按最后一行展开（先将最后一行 $(-1)$ 倍加到前 $n-1$ 行）："
            "\n"
            r"$$\begin{aligned} D_{n} &= \begin{vmatrix} \frac{b_{n}-b_{1}}{(a_{1}+b_{1})(a_{1}+b_{n})} & \cdots & \frac{b_{n}-b_{n-1}}{(a_{1}+b_{n-1})(a_{1}+b_{n})} & \frac{1}{a_{1}+b_{n}} \\ \vdots & \ddots & \vdots & \vdots \\ \frac{b_{n}-b_{1}}{(a_{n-1}+b_{1})(a_{n-1}+b_{n})} & \cdots & \frac{b_{n}-b_{n-1}}{(a_{n-1}+b_{n-1})(a_{n-1}+b_{n})} & \frac{1}{a_{n-1}+b_{n}} \\ \frac{b_{n}-b_{1}}{(a_{n}+b_{1})(a_{n}+b_{n})} & \cdots & \frac{b_{n}-b_{n-1}}{(a_{n}+b_{n-1})(a_{n}+b_{n})} & \frac{1}{a_{n}+b_{n}} \end{vmatrix} \\ &= \frac{\prod_{j=1}^{n-1}(b_{n}-b_{j})}{\prod_{i=1}^{n}(a_{i}+b_{n})}\begin{vmatrix} \frac{a_{n}-a_{1}}{(a_{1}+b_{1})(a_{n}+b_{1})} & \cdots & \frac{a_{n}-a_{n-1}}{(a_{1}+b_{n-1})(a_{n}+b_{n-1})} & 0 \\ \vdots & \ddots & \vdots & \vdots \\ \frac{a_{n}-a_{n-1}}{(a_{n-1}+b_{1})(a_{n}+b_{1})} & \cdots & \frac{a_{n}-a_{n-1}}{(a_{n-1}+b_{n-1})(a_{n}+b_{n-1})} & 0 \\ \frac{1}{a_{n}+b_{1}} & \cdots & \frac{1}{a_{n}+b_{n-1}} & 1 \end{vmatrix} \end{aligned}$$"
            "\n"
            r"（注：第 2 步系将新矩阵最后一行 $\frac{1}{a_{n}+b_{n}}\cdot(a_{n}+b_{n})=1$，先提公因式 $\frac{b_{n}-b_{j}}{a_{n}+b_{n}}$ 与各行 $\frac{1}{a_{i}+b_{n}}$ 后，再用最后一行减去前面各行得到零，按最后一列展开即化为 $n-1$ 阶 Cauchy 行列式），由归纳假设："
            "\n"
            r"$$D_{n}=\frac{\prod_{j=1}^{n-1}(b_{n}-b_{j})(a_{n}-a_{j})}{\prod_{i=1}^{n}(a_{i}+b_{n})\prod_{j=1}^{n-1}(a_{n}+b_{j})}\cdot D_{n-1}=\frac{\prod_{1\leq j<i\leq n}(a_{i}-a_{j})(b_{i}-b_{j})}{\prod_{i,j=1}^{n}(a_{i}+b_{j})}. \quad \square$$"
        ),
    },
    "AA-P-0141": {
        "secondary": (
            r"**解答.** $(1)$ 注意到"
            "\n"
            r"$$\begin{pmatrix} A & B \\ C & D \end{pmatrix}\begin{pmatrix} E & O \\ -B^{-1}A & E \end{pmatrix}=\begin{pmatrix} O & B \\ C-DB^{-1}A & D \end{pmatrix},$$"
            "\n"
            r"两端取行列式，由定理 $2.7.1(2)$（其中 $B$ 为 $n$ 阶矩阵、$C-DB^{-1}A$ 为 $m$ 阶？注：题中 $B,C$ 分别为 $m$ 阶、$n$ 阶，即按行块高 $m$ 宽 $m+n$、块列宽 $n,m$ 分块，前 $m$ 行与后 $m$ 列交换跨 $mn$ 步）即得"
            "\n"
            r"$$\begin{vmatrix} A & B \\ C & D \end{vmatrix}=\begin{vmatrix} O & B \\ C-DB^{-1}A & D \end{vmatrix}=(-1)^{mn}|B|\cdot|C-DB^{-1}A|.$$"
            "\n\n"
            r"$(2)$ 同理，注意到"
            "\n"
            r"$$\begin{pmatrix} E & -AC^{-1} \\ O & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}=\begin{pmatrix} O & B-AC^{-1}D \\ C & D \end{pmatrix},$$"
            "\n"
            r"两端取行列式即得 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=\begin{vmatrix} O & B-AC^{-1}D \\ C & D \end{vmatrix}=(-1)^{mn}|C|\cdot|B-AC^{-1}D|$。 $\square$"
        ),
    },
    "AA-P-0144": {
        "primary": r"已知三阶矩阵 $A$ 的特征值为 $1,1,-2$，求 $A^{3}-3A+4E$ 的行列式、$A^{2}-A^{-2}$ 的行列式以及 $-A^{3}+A+2A^{*}$ 的行列式。",
    },
    "AA-P-0148": {
        "secondary": r"**解答.** 设 $A$ 的三个特征值为 $x,y,z$，由 $|E+A|=1,\; |E-A|=1,\; |2E-A|=2$ 可知 $(1+x)(1+y)(1+z)=1,\; (1-x)(1-y)(1-z)=1,\; (2-x)(2-y)(2-z)=2$。将其视为关于 $\sigma_{1}=x+y+z,\; \sigma_{2}=xy+yz+zx,\; \sigma_{3}=xyz$ 的线性方程组，解得 $\sigma_{1}=2,\; \sigma_{2}=0,\; \sigma_{3}=-2$。因此 $|3E-A|=(3-x)(3-y)(3-z)=27-9\sigma_{1}+3\sigma_{2}-\sigma_{3}=11$。 $\square$",
    },
    "AA-P-0150": {
        "primary": (
            r"设有四阶行列式"
            "\n"
            r"$$|A|=\begin{vmatrix} 1 & 3 & 2 & 4 \\ 9 & 11 & -8 & 12 \\ 0 & 1 & -1 & 2 \\ 2 & 1 & 1 & 3 \end{vmatrix},$$"
            "\n"
            r"求 $A_{21}-2A_{22}+3A_{23}-4A_{24}$。"
        ),
        "secondary": (
            r"**解答.** 根据行列式按行展开性质，把原行列式第 $2$ 行替换为 $(1,-2,3,-4)$ 即得"
            "\n"
            r"$$\begin{aligned} A_{21}-2A_{22}+3A_{23}-4A_{24} &= \begin{vmatrix} 1 & 3 & 2 & 4 \\ 1 & -2 & 3 & -4 \\ 0 & 1 & -1 & 2 \\ 2 & 1 & 1 & 3 \end{vmatrix} = \begin{vmatrix} 1 & 3 & 2 & 4 \\ 0 & -5 & 1 & -8 \\ 0 & 1 & -1 & 2 \\ 0 & -5 & -3 & -5 \end{vmatrix} \\ &= -\begin{vmatrix} 1 & 3 & 2 & 4 \\ 0 & 1 & -1 & 2 \\ 0 & 0 & -4 & 2 \\ 0 & 0 & -8 & 5 \end{vmatrix} = -\begin{vmatrix} 1 & 3 & 2 & 4 \\ 0 & 1 & -1 & 2 \\ 0 & 0 & -4 & 2 \\ 0 & 0 & 0 & 1 \end{vmatrix}=4. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0151": {
        "primary": (
            r"设行列式"
            "\n"
            r"$$D=\begin{vmatrix} a_{11} & a_{12} & \cdots & a_{1n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{n-1,1} & a_{n-1,2} & \cdots & a_{n-1,n} \\ 1 & 1 & \cdots & 1 \end{vmatrix},$$"
            "\n"
            r"$D_{i}$ 是用 $(x_{1},x_{2},\dots ,x_{n-1},1)^{T}$ 替换掉 $D$ 的第 $i$ 列后得到的行列式，证明：$D_{1}+D_{2}+\cdots +D_{n}=D$。"
        ),
    },
    "AA-P-0154": {
        "primary": r"已知 $A=(a_{ij})$ 是一个四阶实方阵，满足 $A_{ij}=-a_{ij}\;(i,j=1,2,3,4)$，且 $a_{11}\neq 0$，证明：$|A|=-1$。",
        "secondary": (
            r"**解答.** 由 $A_{ij}=-a_{ij}$ 可知 $A^{*}=-A^{T}$。按第一行展开有 "
            r"$|A|=\sum_{j=1}^{4}a_{1j}A_{1j}=-\sum_{j=1}^{4}a_{1j}^{2}$；"
            r"因 $A$ 为实方阵且 $a_{11}\neq 0$，故 $|A|\leq -a_{11}^{2}<0$。"
            r"另一方面，对 $A^{*}=-A^{T}$ 两边取行列式，由 $4$ 阶方阵性质得 "
            r"$|A|^{3}=|A^{*}|=(-1)^{4}|A^{T}|=|A|$，即 $|A|(|A|^{2}-1)=0$。"
            r"结合 $|A|<0$ 立得 $|A|=-1$。 $\square$"
        ),
    },
}

AA_ENTRY_FIXES.update({
    # ======================== Chapter 3: 线性方程组与矩阵秩 ========================
    "AA-K-0048": {
        "secondary": (
            r"(2) 如果 $\alpha_{1},\alpha_{2},\dots ,\alpha_{n}$ 不线性相关，则称 $\alpha_{1},\alpha_{2},\dots ,\alpha_{n}$ 是线性无关的，即若"
            "\n"
            r"$$k_{1}\alpha_{1}+k_{2}\alpha_{2}+\cdots +k_{n}\alpha_{n}=0 \implies k_{1}=k_{2}=\cdots =k_{n}=0.$$"
        ),
    },
    "AA-K-0049": {
        "primary": (
            r"设 $\mathcal{A}$ 是线性空间 $V$ 上的线性变换，如果 $\mathcal{A}^{k-1}\xi \neq 0$，但 $\mathcal{A}^{k}\xi =0$，则 $\xi,\mathcal{A}\xi,\dots,\mathcal{A}^{k-1}\xi$ 线性无关。"
            "\n\n---\n\n**【附：直接推论】**\n\n- **推论 3.1.1**：设多项式 $f(x),g(x)$ 互素，若矩阵 $A$ 满足 $f(A)=O$，则 $g(A)$ 可逆。"
        ),
        "secondary": (
            r"**解答.** 反证法：假设 $\xi ,\mathcal{A}\xi ,\dots ,\mathcal{A}^{k-1}\xi$ 线性相关，则存在不全为 $0$ 的 $l_{0},l_{1},\dots ,l_{k-1}$ 使得"
            "\n"
            r"$$l_{0}\xi +l_{1}\mathcal{A}\xi +\cdots +l_{k-1}\mathcal{A}^{k-1}\xi =0.$$"
            "\n"
            r"从左往右设第 $1$ 个非零系数为 $l_{i}$，则"
            "\n"
            r"$$l_{i}\mathcal{A}^{i}\xi +l_{i+1}\mathcal{A}^{i+1}\xi +\cdots +l_{k-1}\mathcal{A}^{k-1}\xi =0.$$"
            "\n"
            r"两边同时作用 $\mathcal{A}^{k-i-1}$，结合 $\mathcal{A}^{k}\xi =\mathcal{A}^{k+1}\xi =\cdots =0$ 得 $l_{i}\mathcal{A}^{k-1}\xi =0$。"
            r"又已知 $\mathcal{A}^{k-1}\xi \neq 0$，于是 $l_{i}=0$，矛盾！故 $\xi ,\mathcal{A}\xi ,\dots ,\mathcal{A}^{k-1}\xi$ 线性无关。 $\square$"
            "\n\n"
            r"（总结：线性相关/无关的 6 个等价刻画分别是线性组合、线性表出、矩阵的秩、行列式、表出唯一性与整体/部分关系，详见本节讲义。）"
        ),
    },
    "AA-K-0051": {
        "primary": r"在线性相关性中，最基础的定理是“源泉定理”（定理 3.2.2）：若向量组中数量较多的一组可以被数量较少的一组线性表出，则较多的一组必线性相关。理清“先来后到”的因果链即可迎刃而解。",
    },
    "AA-K-0053": {
        "primary": r"设向量组 $\alpha_{1},\alpha_{2},\dots ,\alpha_{r}$ 可以被 $\beta_{1},\beta_{2},\dots ,\beta_{s}$ 线性表出，且 $r>s$，则 $\alpha_{1},\alpha_{2},\dots ,\alpha_{r}$ 线性相关。",
        "secondary": (
            r"**解答.** 不妨设 $\alpha_{j}=\sum_{i=1}^{s} a_{ij}\beta_{i}\;(j=1,\dots,r)$，则"
            "\n"
            r"$$\sum_{j=1}^{r} x_{j}\alpha_{j}=\sum_{j=1}^{r} x_{j}\sum_{i=1}^{s} a_{ij}\beta_{i}=\sum_{i=1}^{s}\left(\sum_{j=1}^{r} a_{ij}x_{j}\right)\beta_{i}. \tag{3.2}$$"
            "\n"
            r"考虑齐次线性方程组 $\sum_{j=1}^{r} a_{ij}x_{j}=0\;(i=1,2,\dots ,s)$。因方程个数 $s$ 小于未知量个数 $r$，故存在非零解 $(k_{1},k_{2},\dots ,k_{r})^{T}$，代入 $(3.2)$ 得 $\sum_{j=1}^{r} k_{j}\alpha_{j}=0$，因此 $\alpha_{1},\alpha_{2},\dots ,\alpha_{r}$ 线性相关。 $\square$"
        ),
    },
    "AA-K-0068": {
        "secondary": (
            r"**解答.** $(1)$ 必要性：由题意可知 $Ax=a$ 与 $\begin{pmatrix} A \\ B \end{pmatrix}x=\begin{pmatrix} a \\ b \end{pmatrix}$ 同解，从而它们的增广矩阵的秩相同，即"
            "\n"
            r"$$r(A,a)=r\begin{pmatrix} A & a \\ B & b \end{pmatrix}.$$"
            "\n"
            r"结合命题 $3.2.6$ 可知 $(A,a)$ 与 $\begin{pmatrix} A & a \\ B & b \end{pmatrix}$ 的行向量组等价，从而 $(B,b)$ 的每一个行向量都可以由 $(A,a)$ 的行向量线性表出。\n\n"
            r"充分性可由必要性之逆推同样得到。\n\n"
            r"$(2)$ 证明由 $(1)$ 双向应用直接得出。 $\square$"
        ),
    },
    "AA-K-0075": {
        "secondary": (
            r"**解答.** 设 $A$ 的前 $r$ 行非零，则 $r(A)=r$。设 $A$ 的主元为 $a_{1k_{1}},a_{2k_{2}},\dots ,a_{rk_{r}}\;(k_{1}<k_{2}<\cdots <k_{r})$，第 $1,\dots,r$ 行与第 $k_{1},\dots,k_{r}$ 列交叉处的 $r$ 阶子式为上三角形，行列式值 $a_{1k_{1}}a_{2k_{2}}\cdots a_{rk_{r}}\neq 0$，故第 $k_{1},\dots,k_{r}$ 列线性无关且个数等于 $r(A)=r$，即为主元所在列构成 $A$ 列向量组的极大线性无关组。 $\square$"
            "\n\n"
            r"例如阶梯形矩阵 $A=\begin{pmatrix} 1 & 1 & 3 & 1 \\ 0 & 2 & -1 & 4 \\ 0 & 0 & 0 & 5 \\ 0 & 0 & 0 & 0 \end{pmatrix}$ 的主元在第 $1,2,4$ 列，第 $1,2,4$ 列构成列向量组的一个极大线性无关组（第 $1,3,4$ 列亦是，因极大线性无关组不唯一）。"
        ),
    },
    "AA-K-0081": {
        "primary": (
            r"设 $A,B$ 分别为 $s\times n$ 与 $n\times m$ 矩阵：\n"
            r"(1) 若 $r(AB)=r(A)$，则 $AB$ 与 $A$ 的列向量组等价，因此存在 $m\times n$ 矩阵 $C$，使得 $ABC=A$；\n"
            r"(2) 若 $r(AB)=r(B)$，则 $AB$ 与 $B$ 的行向量组等价，因此存在 $n\times s$ 矩阵 $C$，使得 $CAB=B$。"
        ),
    },
    "AA-K-0082": {
        "secondary": (
            r"**解答.** $(1)$ 反证法：设 $|A|=0$，则 $Ax=0$ 有非零解 $x_{0}=(x_{1},x_{2},\dots ,x_{n})^{T}$，取 $|x_{k}|=\max_{1\leq j\leq n}|x_{j}|>0$。由第 $k$ 个方程 $\sum_{j=1}^{n} a_{kj}x_{j}=0$ 得"
            "\n"
            r"$$|a_{kk}||x_{k}|=\left|-\sum_{j\neq k}a_{kj}x_{j}\right|\leq \sum_{j\neq k}|a_{kj}||x_{j}|\leq |x_{k}|\sum_{j\neq k}|a_{kj}|.$$"
            "\n"
            r"约去 $|x_{k}|>0$ 得 $|a_{kk}|\leq \sum_{j\neq k}|a_{kj}|$，与已知严格对角占优矛盾！故 $|A|\neq 0$。"
            "\n\n"
            r"$(2)$ 构造实函数"
            "\n"
            r"$$f(t)=\begin{vmatrix} a_{11} & ta_{12} & ta_{13} & \cdots & ta_{1n} \\ ta_{21} & a_{22} & ta_{23} & \cdots & ta_{2n} \\ ta_{31} & ta_{32} & a_{33} & \cdots & ta_{3n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ ta_{n1} & ta_{n2} & ta_{n3} & \cdots & a_{nn} \end{vmatrix}.$$"
            "\n"
            r"显然 $f(t)$ 为实系数多项式（连续函数），且 $f(0)=a_{11}a_{22}\cdots a_{nn}>0$。"
            r"当 $t\in[0,1]$ 时，仍有 $a_{ii}>\sum_{j\neq i}|a_{ij}|\geq \sum_{j\neq i}|ta_{ij}|$，由 $(1)$ 知 $f(t)\neq 0\;(\forall t\in[0,1])$，由介值定理即得 $f(1)>0$，即 $|A|>0$。 $\square$"
        ),
    },
    "AA-K-0084": {
        "primary": r"利用可逆矩阵的扰动与多项式恒等性处理伴随矩阵的常见恒等式（参见定理 3.7.1）。",
    },
    "AA-K-0086": {
        "secondary": (
            r"**解答.** 当 $A,B$ 都可逆时，$(AB)^{*}=|AB|(AB)^{-1}=|A||B|B^{-1}A^{-1}=|B|B^{-1}|A|A^{-1}=B^{*}A^{*}$。"
            r"当 $A,B$ 不全可逆时，由定理 $3.6.1$ 知存在 $M>0$ 使对任意 $t>M$，$tE+A$ 与 $tE+B$ 均严格对角占优而可逆，从而 $((tE+A)(tE+B))^{*}=(tE+B)^{*}(tE+A)^{*}$。"
            r"两端各元素皆为关于 $t$ 的多项式且在 $t>M$ 时相等，故恒等，令 $t=0$ 即得 $(AB)^{*}=B^{*}A^{*}$。 $\square$"
        ),
    },
    "AA-P-0159": {
        "secondary": (
            r"**解答.** 必要性：因 $\alpha_{1},\alpha_{2},\dots ,\alpha_{n}$ 线性相关，存在不全为 $0$ 的 $k_{1},\dots ,k_{n}$ 使 $\sum_{j=1}^{n} k_{j}\alpha_{j}=0$。从右往左设第 $1$ 个非零系数为 $k_{i}$，因 $\alpha_{1}\neq 0$ 必有 $i\geq 2$，于是"
            "\n"
            r"$$\alpha_{i}=-\frac{1}{k_{i}}(k_{1}\alpha_{1}+k_{2}\alpha_{2}+\cdots +k_{i-1}\alpha_{i-1}),$$"
            "\n"
            r"即 $\alpha_{i}$ 可由 $\alpha_{1},\dots ,\alpha_{i-1}$ 线性表出。充分性显然。 $\square$"
        ),
    },
    "AA-P-0160": {
        "primary": (
            r"已知 $f_{1}(x),f_{2}(x),\dots ,f_{n}(x)$ 是闭区间 $[a,b]$ 上的实函数，且在实数域上线性无关。证明：在 $[a,b]$ 中存在点 $a_{1},a_{2},\dots ,a_{n}$ 使得"
            "\n"
            r"$$\det\bigl(f_{i}(a_{j})\bigr)_{n\times n}\neq 0.$$"
        ),
        "secondary": (
            r"**解答.** 数学归纳法。当 $n=1$ 时，$f_{1}(x)\not\equiv 0$，故存在 $a_{1}\in[a,b]$ 使 $f_{1}(a_{1})\neq 0$。"
            r"设结论对 $n-1$ 成立，考虑 $n$ 个线性无关函数 $f_{1},\dots ,f_{n}$：前 $n-1$ 个函数亦线性无关，故存在 $a_{1},a_{2},\dots ,a_{n-1}\in[a,b]$ 使"
            "\n"
            r"$$\Delta=\det\bigl(f_{i}(a_{j})\bigr)_{(n-1)\times(n-1)}\neq 0.$$"
            "\n"
            r"构造行列式函数"
            "\n"
            r"$$D(x)=\begin{vmatrix} f_{1}(a_{1}) & \cdots & f_{1}(a_{n-1}) & f_{1}(x) \\ \vdots & \ddots & \vdots & \vdots \\ f_{n-1}(a_{1}) & \cdots & f_{n-1}(a_{n-1}) & f_{n-1}(x) \\ f_{n}(a_{1}) & \cdots & f_{n}(a_{n-1}) & f_{n}(x) \end{vmatrix}=\begin{vmatrix} A_{n-1} & \alpha(x) \\ \beta^{T} & f_{n}(x) \end{vmatrix},$$"
            "\n"
            r"记 $\beta^{T}A_{n-1}^{-1}=(k_{1},k_{2},\dots ,k_{n-1})$，由打洞原理得"
            "\n"
            r"$$D(x)=|A_{n-1}|\bigl(f_{n}(x)-\beta^{T}A_{n-1}^{-1}\alpha(x)\bigr)=\Delta\left(f_{n}(x)-\sum_{i=1}^{n-1} k_{i}f_{i}(x)\right).$$"
            "\n"
            r"因 $f_{1},\dots ,f_{n}$ 线性无关，故 $f_{n}(x)-\sum_{i=1}^{n-1}k_{i}f_{i}(x)\not\equiv 0$，于是存在 $a_{n}\in[a,b]$ 使 $D(a_{n})\neq 0$，即 $\det(f_{i}(a_{j}))_{n\times n}\neq 0$。 $\square$"
        ),
    },
    "AA-P-0167": {
        "primary": (
            r"已知 $A$ 是 $n$ 阶对称矩阵，$\beta$ 为 $n$ 维非零列向量，$B=\begin{pmatrix} A & \beta \\ \beta^{T} & 0 \end{pmatrix}$，证明：\n"
            r"(1) 若 $r(A)=n$，则 $B$ 可逆的充要条件为 $\beta^{T}A^{-1}\beta \neq 0$；\n"
            r"(2) 若 $r(A)=r$，则 $r(B)=r$ 的充要条件为方程组 $\begin{cases} Ax=\beta, \\ \beta^{T}x=0 \end{cases}$ 有解；\n"
            r"(3) 若 $r(A)=n-1$，则 $B$ 可逆的充要条件为 $Ax=\beta$ 无解。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 由于 $r(A)=n$，$A$ 可逆，由打洞原理 $|B|=|A|(0-\beta^{T}A^{-1}\beta)=-|A|(\beta^{T}A^{-1}\beta)$，从而 $B$ 可逆 $\iff \beta^{T}A^{-1}\beta \neq 0$。\n\n"
            r"$(2)$ 必要性：因 $r=r(A)\leq r(A,\beta)\leq r(B)=r$，结合 $A^{T}=A$ 知 $r\begin{pmatrix} A & \beta \\ \beta^{T} & 0 \end{pmatrix}=r(A,\beta)=r\begin{pmatrix} A \\ \beta^{T} \end{pmatrix}$，于是由定理 $3.3.1$ 知 $\begin{pmatrix} A \\ \beta^{T} \end{pmatrix}x=\begin{pmatrix} \beta \\ 0 \end{pmatrix}$ 有解，即 $\begin{cases} Ax=\beta, \\ \beta^{T}x=0 \end{cases}$ 有解。\n"
            r"充分性：由 $\begin{cases} Ax=\beta, \\ \beta^{T}x=0 \end{cases}$ 有解知 $Ax=\beta$ 有解，即 $r(A,\beta)=r(A)$；同时 $\begin{pmatrix} A \\ \beta^{T} \end{pmatrix}x=\begin{pmatrix} \beta \\ 0 \end{pmatrix}$ 有解知 $r(B)=r\begin{pmatrix} A \\ \beta^{T} \end{pmatrix}=r(A,\beta)=r(A)=r$。\n\n"
            r"$(3)$ 必要性：若 $B$ 可逆，则 $r(B)=n+1$，从而行满秩且 $r(A,\beta)\geq n$（因去掉最后一行后秩为 $n$），又 $r(A)=n-1$，故 $r(A,\beta)=r(A)+1$，即 $Ax=\beta$ 无解。\n"
            r"充分性：若 $Ax=\beta$ 无解且 $r(A)=n-1$，则 $r(A,\beta)=n$，故 $r(B)\geq r(A,\beta)=n$。若 $r(B)=n$，则 $r\begin{pmatrix} A & \beta \\ \beta^{T} & 0 \end{pmatrix}=r(A,\beta)=r\begin{pmatrix} A \\ \beta^{T} \end{pmatrix}$，由 $(2)$ 知方程组 $Ax=\beta$ 必有解，与假设矛盾！故必有 $r(B)=n+1$，即 $B$ 可逆。 $\square$"
        ),
    },
    "AA-P-0170": {
        "secondary": (
            r"**解答.** 对任意的 $b_{s\times 1}$，方程组 $Ax=b$ 都有解，说明 $A$ 的列向量组可线性表出任意 $s$ 维向量 $b$，从而 $r(A)\geq s$，又 $r(A)\leq s$，故 $r(A)=s$。反之，若 $r(A)=s$，则对任意 $b$ 皆有 $s=r(A)\leq r(A,b)\leq s$，从而 $r(A)=r(A,b)$，$Ax=b$ 必有解。 $\square$"
        ),
    },
    "AA-P-0176": {
        "primary": r"求向量组 $\alpha_{1}=(1,-1,2,4)^{T},\; \alpha_{2}=(0,3,1,2)^{T},\; \alpha_{3}=(3,0,7,14)^{T},\; \alpha_{4}=(1,-1,2,0)^{T},\; \alpha_{5}=(2,1,5,6)^{T}$ 的极大线性无关组。",
        "secondary": (
            r"**解答.** 以 $\alpha_{1},\dots,\alpha_{5}$ 为列作矩阵 $A$ 并作初等行变换化为行阶梯形："
            "\n"
            r"$$A=\begin{pmatrix} 1 & 0 & 3 & 1 & 2 \\ -1 & 3 & 0 & -1 & 1 \\ 2 & 1 & 7 & 2 & 5 \\ 4 & 2 & 14 & 0 & 6 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 3 & 1 & 2 \\ 0 & 3 & 3 & 0 & 3 \\ 0 & 1 & 1 & 0 & 1 \\ 0 & 2 & 2 & -4 & -2 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 3 & 1 & 2 \\ 0 & 1 & 1 & 0 & 1 \\ 0 & 0 & 0 & 1 & 1 \\ 0 & 0 & 0 & 0 & 0 \end{pmatrix}=B.$$"
            "\n"
            r"阶梯形主元在第 $1,2,4$ 列，故 $\alpha_{1},\alpha_{2},\alpha_{4}$ 是一个极大线性无关组。"
            r"若将 $A$ 的第 $2,3$ 列对换得 $A_{1}$，对 $A_{1}$ 施以同样行变换所得阶梯形 $B_{1}$ 主元仍在第 $1,2,4$ 列，因此 $\alpha_{1},\alpha_{3},\alpha_{4}$ 也是极大线性无关组（同理 $\alpha_{1},\alpha_{2},\alpha_{5}$ 与 $\alpha_{1},\alpha_{3},\alpha_{5}$ 也均是极大线性无关组）。 $\square$"
        ),
    },
    "AA-P-0183": {
        "primary": r"已知 $A$ 为 $n$ 阶实矩阵，证明：$A$ 的前 $r$ 个列向量是 $A$ 的列向量组的极大线性无关组的充要条件是 $A^{T}A$ 的前 $r$ 个列向量是 $A^{T}A$ 的列向量组的极大线性无关组（其中 $r=r(A)$）。",
    },
    "AA-P-0186": {
        "secondary": (
            r"**解答.** $(1)$ 利用 $A$ 可逆时打洞原理得 $|A|(1-\beta^{T}A^{-1}\alpha)=|A|-\beta^{T}A^{*}\alpha$，再由 $tE+A$ 多项式延拓至不可逆情形即证。\n\n"
            r"$(2)$ 当 $A$ 可逆时，由打洞原理 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|A||D-CA^{-1}B|=|AD-ACA^{-1}B|=|AD-CAA^{-1}B|=|AD-CB|$；当 $A$ 不可逆时，取 $t>M$ 使 $tE+A$ 可逆且 $(tE+A)C=C(tE+A)$，由多项式恒等性令 $t=0$ 即得。\n\n"
            r"$(3)$ 当 $D$ 可逆时，$\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|D||A-BD^{-1}C|=|A-BD^{-1}C||D^{T}|=|AD^{T}-BD^{-1}CD^{T}|=|AD^{T}-BD^{-1}DC^{T}|=|AD^{T}-BC^{T}|$。"
            r"当 $D$ 不可逆时，设 $C=P\operatorname{diag}(E_{r},O)Q$（$P,Q$ 可逆），取可逆矩阵 $M=P(Q^{-1})^{T}$，则 $CM^{T}=P\operatorname{diag}(E_{r},O)P^{T}$ 对称，即 $CM^{T}=MC^{T}$，于是对任意 $t\in\mathbb{R}$ 有 $C(tM+D)^{T}=(tM+D)C^{T}$。当 $t$ 充分大时 $tM+D$ 可逆，有"
            "\n"
            r"$$\begin{vmatrix} A & B \\ C & tM+D \end{vmatrix}=\left|A(tM+D)^{T}-BC^{T}\right|,$$"
            "\n"
            r"两端均为 $t$ 的多项式且对充分大的 $t$ 恒等，令 $t=0$ 即得 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|AD^{T}-BC^{T}|$。 $\square$"
        ),
    },
    "AA-P-0193": {
        "secondary": (
            r"**解答.** 由于 $r(A^{*})=1$，故 $r(A)=n-1=2$。$A^{*}$ 的列向量均为 $Ax=0$ 的解，即 $A$ 的每行元素与 $(1,2,3)^{T}$ 正交，可设"
            "\n"
            r"$$A=\begin{pmatrix} -2a-3b & a & b \\ -2c-3d & c & d \\ -2e-3f & e & f \end{pmatrix}.$$"
            "\n"
            r"又 $(A^{*})^{T}$ 的列向量均为 $A^{T}x=0$ 的解，即 $A$ 每列元素之和为 $0$。取 $(a,b)=(1,0),\; (c,d)=(0,1),\; (e,f)=(-1,-1)$，得"
            "\n"
            r"$$A=\begin{pmatrix} -2 & 1 & 0 \\ -3 & 0 & 1 \\ 5 & -1 & -1 \end{pmatrix}.$$"
            "\n"
            r"直接验证可知其伴随矩阵恰为 $\begin{pmatrix} 1 & 1 & 1 \\ 2 & 2 & 2 \\ 3 & 3 & 3 \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-P-0199": {
        "secondary": (
            r"**解答.** 构造 $n$ 阶矩阵"
            "\n"
            r"$$M=\begin{pmatrix} 1 & 1 & \cdots & 1 \\ a_{11} & a_{12} & \cdots & a_{1n} \\ a_{21} & a_{22} & \cdots & a_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{n-1,1} & a_{n-1,2} & \cdots & a_{n-1,n} \end{pmatrix},$$"
            "\n"
            r"将 $|M|$ 按第 $1$ 行展开得 $|M|=M_{1}-M_{2}+\cdots+(-1)^{n-1}M_{n}=-\sum_{i=1}^{n}(-1)^{i}M_{i}$。\n\n"
            r"$(1)$ $\sum_{i=1}^{n}(-1)^{i}M_{i}=0 \iff |M|=0 \iff r(M)\leq n-1$。把 $M$ 各列加到第 $1$ 列，由已知 $a_{i1}+\cdots+a_{in}=0$ 得"
            "\n"
            r"$$M \to \begin{pmatrix} n & 1 & \cdots & 1 \\ 0 & a_{12} & \cdots & a_{1n} \\ 0 & a_{22} & \cdots & a_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ 0 & a_{n-1,2} & \cdots & a_{n-1,n} \end{pmatrix}=N.$$"
            "\n"
            r"显然第 $1$ 行不可由后 $n-1$ 行线性表出，故 $r(M)\leq n-1 \iff r(A)\leq n-2$，即 $A$ 的行向量组的转置不是基础解系。\n\n"
            r"$(2)$ 当 $\sum_{i=1}^{n}(-1)^{i}M_{i}=1$ 时，$|M|=-1$，故 $M^{-1}=\frac{M^{*}}{|M|}=-M^{*}$。又"
            "\n"
            r"$$M\begin{pmatrix} 1 \\ 1 \\ \vdots \\ 1 \end{pmatrix}=\begin{pmatrix} n \\ 0 \\ \vdots \\ 0 \end{pmatrix}\Longleftrightarrow M^{-1}\begin{pmatrix} n \\ 0 \\ \vdots \\ 0 \end{pmatrix}=\begin{pmatrix} 1 \\ 1 \\ \vdots \\ 1 \end{pmatrix}\Longleftrightarrow M^{*}\begin{pmatrix} n \\ 0 \\ \vdots \\ 0 \end{pmatrix}=\begin{pmatrix} -1 \\ -1 \\ \vdots \\ -1 \end{pmatrix},$$"
            "\n"
            r"记 $M$ 第 $1$ 行第 $i$ 列余子式与代数余子式分别为 $M_{i}$ 与 $\widetilde{M}_{1i}=(-1)^{1+i}M_{i}$，则上式给出 $n\widetilde{M}_{1i}=-1\;(i=1,2,\dots,n)$，即 $(-1)^{1+i}M_{i}=-\frac{1}{n}$，从而 $M_{i}=\frac{(-1)^{i}}{n}\;(i=1,2,\dots,n)$。 $\square$"
        ),
    },
    "AA-P-0201": {
        "primary": (
            r"设矩阵 $A=\begin{pmatrix} 1 & -1 & -1 \\ 4 & t & 1 \\ -2 & 2 & t \end{pmatrix},\; b=\begin{pmatrix} 1 \\ 2 \\ -t \end{pmatrix}$，讨论线性方程组 $Ax=b$ 的解的情况，并在有解时求出通解。"
        ),
        "secondary": (
            r"**解答.** 对增广矩阵 $(A,b)$ 作初等行变换化为阶梯形："
            "\n"
            r"$$(A,b)=\begin{pmatrix} 1 & -1 & -1 & 1 \\ 4 & t & 1 & 2 \\ -2 & 2 & t & -t \end{pmatrix}\to\begin{pmatrix} 1 & -1 & -1 & 1 \\ 0 & t+4 & 5 & -2 \\ 0 & 0 & t-2 & -t+2 \end{pmatrix}.$$"
            "\n"
            r"由此可知 $|A|=(t+4)(t-2)$，于是：\n"
            r"① 当 $t\neq 2$ 且 $t\neq -4$ 时，方程组有唯一解：由最后一行得 $x_{3}=-1$，代入 $(t+4)x_{2}+5(-1)=-2$ 得 $x_{2}=\dfrac{3}{t+4}$，进而 $x_{1}=1+x_{2}+x_{3}=\dfrac{3}{t+4}$，即 $x=\left(\dfrac{3}{t+4},\,\dfrac{3}{t+4},\,-1\right)^{T}$。\n"
            r"② 当 $t=2$ 时，$(A,b)\to\begin{pmatrix} 1 & -1 & -1 & 1 \\ 0 & 6 & 5 & -2 \\ 0 & 0 & 0 & 0 \end{pmatrix}$，方程组有无穷多组解，通解为"
            "\n"
            r"$$\begin{cases} x_{1}=\dfrac{1}{6}x_{3}+\dfrac{2}{3}, \\ x_{2}=-\dfrac{5}{6}x_{3}-\dfrac{1}{3}, \\ x_{3}=x_{3} \quad (\text{自由未知量}). \end{cases}$$"
            "\n"
            r"③ 当 $t=-4$ 时，"
            "\n"
            r"$$(A,b)\to\begin{pmatrix} 1 & -1 & -1 & 1 \\ 0 & 0 & 5 & -2 \\ 0 & 0 & -6 & 6 \end{pmatrix}\to\begin{pmatrix} 1 & -1 & -1 & 1 \\ 0 & 0 & 5 & -2 \\ 0 & 0 & 0 & \frac{18}{5} \end{pmatrix},$$"
            "\n"
            r"此时 $r(A)=2<3=r(A,b)$，方程组无解。 $\square$"
        ),
    },

    # ======================== Chapter 4: 矩阵及其运算 ========================
    "AA-K-0110": {
        "primary": (
            r"设 $A$ 是一个 $s\times n$ 矩阵，将其按列与按行分别分块为 $A=(\alpha_{1},\alpha_{2},\dots,\alpha_{n})=\begin{pmatrix} \beta_{1}^{T} \\ \beta_{2}^{T} \\ \vdots \\ \beta_{s}^{T} \end{pmatrix}$，则"
            "\n"
            r"$$(\alpha_{1},\alpha_{2},\dots,\alpha_{n})\begin{pmatrix} d_{1} & & & \\ & d_{2} & & \\ & & \ddots & \\ & & & d_{n} \end{pmatrix}=(d_{1}\alpha_{1},\, d_{2}\alpha_{2},\,\dots,\, d_{n}\alpha_{n}),$$"
            "\n"
            r"$$\begin{pmatrix} d_{1} & & & \\ & d_{2} & & \\ & & \ddots & \\ & & & d_{s} \end{pmatrix}\begin{pmatrix} \beta_{1}^{T} \\ \beta_{2}^{T} \\ \vdots \\ \beta_{s}^{T} \end{pmatrix}=\begin{pmatrix} d_{1}\beta_{1}^{T} \\ d_{2}\beta_{2}^{T} \\ \vdots \\ d_{s}\beta_{s}^{T} \end{pmatrix}.$$"
            "\n"
            r"即：$A$ 右乘对角阵 $\operatorname{diag}\{d_{1},\dots,d_{n}\}$ 相当于将第 $i$ 列乘以 $d_{i}$；左乘对角阵 $\operatorname{diag}\{d_{1},\dots,d_{s}\}$ 相当于将第 $i$ 行乘以 $d_{i}$。"
        ),
    },
    "AA-K-0120": {
        "primary": r"$A$ 是 $n$ 阶实矩阵，则 $A$ 正交的充要条件是 $A$ 的列（行）向量全体构成 $\mathbb{R}^{n}$ 的一组标准正交基。",
        "secondary": (
            r"**解答.** 设 $A=(\alpha_{1},\dots,\alpha_{n})$，则 $A^{T}A=E_{n}$ 等价于"
            "\n"
            r"$$\begin{pmatrix} \alpha_{1}^{T} \\ \vdots \\ \alpha_{n}^{T} \end{pmatrix}(\alpha_{1},\dots,\alpha_{n})=\begin{pmatrix} \alpha_{1}^{T}\alpha_{1} & \cdots & \alpha_{1}^{T}\alpha_{n} \\ \vdots & \ddots & \vdots \\ \alpha_{n}^{T}\alpha_{1} & \cdots & \alpha_{n}^{T}\alpha_{n} \end{pmatrix}=E_{n},$$"
            "\n"
            r"即 $\alpha_{i}^{T}\alpha_{j}=(\alpha_{i},\alpha_{j})=\delta_{ij}$，等价于 $A$ 的列向量全体构成 $\mathbb{R}^{n}$ 的一组标准正交基（对 $A^{T}$ 同理得行向量结论）。 $\square$"
        ),
    },
    "AA-K-0125": {
        "primary": r"回顾例题 $2.5.7$（秩 $1$ 矩阵可表为 $A=\alpha\beta^{T}$ 且满足 $A^{k}=(\operatorname{tr}(A))^{k-1}A$），可得如下秩 $1$ 矩阵与可交换矩阵结论。",
    },
    "AA-K-0127": {
        "primary": (
            r"对于两个同阶方阵 $A,B$，若 $AB=BA$ 则称 $A$ 与 $B$ 可交换。令基本循环移位阵"
            "\n"
            r"$$I=E_{12}+E_{23}+\cdots +E_{n-1,n}+E_{n1}=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 & 0 \\ 0 & 0 & 1 & \cdots & 0 & 0 \\ 0 & 0 & 0 & \cdots & 0 & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 0 & 1 \\ 1 & 0 & 0 & \cdots & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"将 $n$ 阶矩阵 $A$ 记作列向量组 $(\alpha_{1},\dots,\alpha_{n})$ 与行向量组 $(\beta_{1}^{T},\dots,\beta_{n}^{T})^{T}$，则 $AI=(\alpha_{n},\alpha_{1},\dots,\alpha_{n-1})$，$IA=(\beta_{2}^{T},\dots,\beta_{n}^{T},\beta_{1}^{T})^{T}$。"
        ),
    },
    "AA-K-0130": {
        "secondary": (
            r"**解答.** 充分性显然。必要性：当 $A$ 列满秩时，$r(A)=n$，故存在 $m$ 阶可逆阵 $P_{1}$ 使 $P_{1}A=\begin{pmatrix} A_{1} \\ O \end{pmatrix}$，其中 $A_{1}$ 为 $n$ 阶可逆阵。于是"
            "\n"
            r"$$P_{1}A=\begin{pmatrix} A_{1} & O \\ O & E_{m-n} \end{pmatrix}\begin{pmatrix} E_{n} \\ O \end{pmatrix}\implies A=P\begin{pmatrix} E_{n} \\ O \end{pmatrix},$$"
            "\n"
            r"其中 $P=P_{1}^{-1}\begin{pmatrix} A_{1} & O \\ O & E_{m-n} \end{pmatrix}$ 可逆。当 $A$ 行满秩时，对 $A^{T}$ 应用列满秩结论即得 $A=(E_{m},O)Q$（$Q$ 可逆）。 $\square$"
            "\n\n"
            r"注. 列满秩矩阵可仅用初等行变换化为标准形；行满秩矩阵可仅用初等列变换化为标准形；可逆方阵可仅用行变换或仅用列变换化为单位阵 $E$。"
        ),
    },
    "AA-K-0077": {
        "secondary": (
            r"2."
            "\n"
            r"$$AB=A(\delta_{1},\delta_{2},\dots,\delta_{m})=(A\delta_{1},A\delta_{2},\dots,A\delta_{m}).$$"
            "\n"
            r"3."
            "\n"
            r"$$AB=(\beta_{1},\beta_{2},\dots,\beta_{n})\begin{pmatrix} \gamma_{1}^{T} \\ \gamma_{2}^{T} \\ \vdots \\ \gamma_{n}^{T} \end{pmatrix}=\beta_{1}\gamma_{1}^{T}+\beta_{2}\gamma_{2}^{T}+\cdots+\beta_{n}\gamma_{n}^{T}.$$"
            "\n"
            r"4."
            "\n"
            r"$$AB=\begin{pmatrix} \alpha_{1}^{T} \\ \alpha_{2}^{T} \\ \vdots \\ \alpha_{s}^{T} \end{pmatrix}(\delta_{1},\delta_{2},\dots,\delta_{m})=\begin{pmatrix} \alpha_{1}^{T}\delta_{1} & \alpha_{1}^{T}\delta_{2} & \cdots & \alpha_{1}^{T}\delta_{m} \\ \alpha_{2}^{T}\delta_{1} & \alpha_{2}^{T}\delta_{2} & \cdots & \alpha_{2}^{T}\delta_{m} \\ \vdots & \vdots & \ddots & \vdots \\ \alpha_{s}^{T}\delta_{1} & \alpha_{s}^{T}\delta_{2} & \cdots & \alpha_{s}^{T}\delta_{m} \end{pmatrix}.$$"
            "\n"
            r"5."
            "\n"
            r"$$AB=\begin{pmatrix} a_{11} & a_{12} & \cdots & a_{1n} \\ a_{21} & a_{22} & \cdots & a_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ a_{s1} & a_{s2} & \cdots & a_{sn} \end{pmatrix}\begin{pmatrix} \gamma_{1}^{T} \\ \gamma_{2}^{T} \\ \vdots \\ \gamma_{n}^{T} \end{pmatrix}=\begin{pmatrix} \sum_{i=1}^{n}a_{1i}\gamma_{i}^{T} \\ \sum_{i=1}^{n}a_{2i}\gamma_{i}^{T} \\ \vdots \\ \sum_{i=1}^{n}a_{si}\gamma_{i}^{T} \end{pmatrix}.$$"
            "\n"
            r"6."
            "\n"
            r"$$AB=(\beta_{1},\beta_{2},\dots,\beta_{n})\begin{pmatrix} b_{11} & b_{12} & \cdots & b_{1m} \\ b_{21} & b_{22} & \cdots & b_{2m} \\ \vdots & \vdots & \ddots & \vdots \\ b_{n1} & b_{n2} & \cdots & b_{nm} \end{pmatrix}=\left(\sum_{i=1}^{n}b_{i1}\beta_{i},\;\sum_{i=1}^{n}b_{i2}\beta_{i},\;\dots,\;\sum_{i=1}^{n}b_{im}\beta_{i}\right).$$"
            "\n"
            r"7. 若 $A=\begin{pmatrix} A_{1} \\ A_{2} \end{pmatrix}$，则 $AB=\begin{pmatrix} A_{1}B \\ A_{2}B \end{pmatrix}$。"
            "\n"
            r"8. 若 $B=(B_{1},B_{2})$，则 $AB=(AB_{1},AB_{2})$。"
            "\n\n"
            r"对于三个矩阵相乘，设 $A$ 是 $s\times n$ 矩阵，$B=(b_{ij})$ 是 $n\times m$ 矩阵，$C$ 是 $m\times t$ 矩阵，且 $A$ 的行向量为 $\alpha_{1}^{T},\dots,\alpha_{s}^{T}$、列向量为 $\beta_{1},\dots,\beta_{n}$，$C$ 的行向量为 $\gamma_{1}^{T},\dots,\gamma_{m}^{T}$、列向量为 $\delta_{1},\dots,\delta_{t}$，则："
            "\n"
            r"1."
            "\n"
            r"$$ABC=\begin{pmatrix} \alpha_{1}^{T} \\ \alpha_{2}^{T} \\ \vdots \\ \alpha_{s}^{T} \end{pmatrix}B(\delta_{1},\delta_{2},\dots,\delta_{t})=\begin{pmatrix} \alpha_{1}^{T}B\delta_{1} & \alpha_{1}^{T}B\delta_{2} & \cdots & \alpha_{1}^{T}B\delta_{t} \\ \alpha_{2}^{T}B\delta_{1} & \alpha_{2}^{T}B\delta_{2} & \cdots & \alpha_{2}^{T}B\delta_{t} \\ \vdots & \vdots & \ddots & \vdots \\ \alpha_{s}^{T}B\delta_{1} & \alpha_{s}^{T}B\delta_{2} & \cdots & \alpha_{s}^{T}B\delta_{t} \end{pmatrix}.$$"
            "\n"
            r"2."
            "\n"
            r"$$ABC=(\beta_{1},\beta_{2},\dots,\beta_{n})\begin{pmatrix} b_{11} & b_{12} & \cdots & b_{1m} \\ b_{21} & b_{22} & \cdots & b_{2m} \\ \vdots & \vdots & \ddots & \vdots \\ b_{n1} & b_{n2} & \cdots & b_{nm} \end{pmatrix}\begin{pmatrix} \gamma_{1}^{T} \\ \gamma_{2}^{T} \\ \vdots \\ \gamma_{m}^{T} \end{pmatrix}=\sum_{i=1}^{n}\sum_{j=1}^{m}b_{ij}\beta_{i}\gamma_{j}^{T}.$$"
        ),
    },
    "AA-K-0131": {
        "primary": (
            r"虽然矩阵没有除法运算，但如果将 $(E-A)^{-1}$ 形式地写为 $\frac{E}{E-A}$ 并类比幂级数展开 $\frac{1}{1-x}=1+\sum_{n=1}^{\infty}x^{n}\;(x\in(-1,1))$，可以猜出"
            "\n"
            r"$$(E-A)^{-1}=E+A+A^{2}+\cdots \tag{4.1}$$"
            "\n"
            r"（当 $A$ 幂零或谱半径小于 $1$ 时成立）。但严格来说矩阵没有“分式除法”，切忌在答题纸上直接书写矩阵分式！"
        ),
    },
    "AA-K-0136": {
        "primary": (
            r"对分块矩阵作初等变换同样对应左乘（行变换）或右乘（列变换）广义初等矩阵，但乘法顺序必须严格区分，例如第三类分块行变换："
            "\n"
            r"$$\begin{pmatrix} E_{m} & O \\ P & E_{n} \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}=\begin{pmatrix} A & B \\ C+PA & D+PB \end{pmatrix},$$"
            "\n"
            r"要求 $PA$ 与 $PB$ 有意义，绝不能写成 $AP$ 或 $BP$。"
        ),
        "secondary": (
            r"同理，右乘广义初等矩阵对应分块列变换："
            "\n"
            r"$$\begin{pmatrix} A & B \\ C & D \end{pmatrix}\begin{pmatrix} E_{m} & Q \\ O & E_{n} \end{pmatrix}=\begin{pmatrix} A & B+AQ \\ C & D+CQ \end{pmatrix}.$$"
            "\n"
            r"**打洞原理（Schur 补消元）**：\n"
            r"1. 当 $A$ 可逆时，$\begin{pmatrix} E & O \\ -CA^{-1} & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}\begin{pmatrix} E & -A^{-1}B \\ O & E \end{pmatrix}=\begin{pmatrix} A & O \\ O & D-CA^{-1}B \end{pmatrix}$；\n"
            r"当 $D$ 可逆时，$\begin{pmatrix} E & -BD^{-1} \\ O & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}\begin{pmatrix} E & O \\ -D^{-1}C & E \end{pmatrix}=\begin{pmatrix} A-BD^{-1}C & O \\ O & D \end{pmatrix}$。\n"
            r"从而 $\begin{vmatrix} A & B \\ C & D \end{vmatrix}=|A||D-CA^{-1}B|=|D||A-BD^{-1}C|$。\n"
            r"2. 特别地，对于对称矩阵 $\begin{pmatrix} A & B \\ B^{T} & D \end{pmatrix}$，若 $A$ 可逆，有合同变换"
            "\n"
            r"$$\begin{pmatrix} E & -A^{-1}B \\ O & E \end{pmatrix}^{T}\begin{pmatrix} A & B \\ B^{T} & D \end{pmatrix}\begin{pmatrix} E & -A^{-1}B \\ O & E \end{pmatrix}=\begin{pmatrix} A & O \\ O & D-B^{T}A^{-1}B \end{pmatrix}.$$"
            "\n"
            r"3. 对加边矩阵 $A=\begin{pmatrix} A_{1} & \alpha \\ \beta^{T} & a_{nn} \end{pmatrix}$（$A_{1}$ 可逆），有"
            "\n"
            r"$$\begin{pmatrix} E_{n-1} & O \\ -\beta^{T}A_{1}^{-1} & 1 \end{pmatrix}\begin{pmatrix} A_{1} & \alpha \\ \beta^{T} & a_{nn} \end{pmatrix}=\begin{pmatrix} A_{1} & \alpha \\ O^{T} & a_{nn}-\beta^{T}A_{1}^{-1}\alpha \end{pmatrix}.$$"
        ),
    },
    "AA-K-0141": {
        "primary": r"矩阵秩不等式是考研代数重点：除线性方程组法（3.3 节）和直和法（3.13 节）外，本节利用分块矩阵广义初等变换（打洞法）统一证明一类经典秩等式与秩不等式。",
    },
    "AA-K-0143": {
        "primary": r"已知 $A,B,C$ 分别是 $s\times m,\; m\times n,\; n\times k$ 矩阵，证明 Frobenius 秩不等式：$r(ABC)+r(B)\geq r(AB)+r(BC)$。",
    },
    "AA-K-0147": {
        "primary": r"一个 $n$ 阶方阵 $A=(a_{ij})$ 的主对角线元素之和称为 $A$ 的迹，记为 $\operatorname{tr}(A)=\sum_{i=1}^{n}a_{ii}$，其基本性质见下方定理 $4.7.1$。",
    },
    "AA-K-0153": {
        "primary": r"设 $A$ 是数域 $P$ 上的 $n\;(n\geq 2)$ 阶矩阵，证明：$A$ 为数量矩阵的充要条件是对任意的 $\alpha\in P^{n}$，向量 $\alpha$ 与 $A\alpha$ 线性相关。",
    },
    "AA-P-0249": {
        "secondary": (
            r"**解答.** 第三类初等矩阵的逆仍为第三类初等矩阵，故等价于证明 $A$ 可经一系列第三类初等变换化为 $E$。\n"
            r"若 $c\neq 0$，由 $ad-bc=1 \implies bc-ad=-1$，依次作第三类行/列变换："
            "\n"
            r"$$\begin{pmatrix} a & b \\ c & d \end{pmatrix}\xrightarrow{r_{1}+\frac{1-a}{c}r_{2}}\begin{pmatrix} 1 & b+d\frac{1-a}{c} \\ c & d \end{pmatrix}=\begin{pmatrix} 1 & \frac{d-1}{c} \\ c & d \end{pmatrix}\xrightarrow{r_{2}-cr_{1}}\begin{pmatrix} 1 & \frac{d-1}{c} \\ 0 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}.$$"
            "\n"
            r"若 $c=0$，由 $|A|=ad=1$ 知 $a\neq 0$，先将第 $1$ 行加到第 $2$ 行即化为 $c'=a\neq 0$ 的情形。 $\square$"
        ),
    },
    "AA-P-0250": {
        "primary": (
            r"设 $A$ 是行列式为 $1$ 的 $n$ 阶正交矩阵，其特征多项式为 $f(x)=a_{0}x^{n}+a_{1}x^{n-1}+\cdots+a_{n}$，证明特征多项式系数具有回文反对称关系 $a_{i}=(-1)^{n}a_{n-i}\;(i=0,1,\dots,n)$。"
        ),
        "secondary": (
            r"**解答.** 当 $x\neq 0$ 时，利用 $|A|=1$ 与 $A^{-1}=A^{T}$ 有"
            "\n"
            r"$$\begin{aligned} f(x) &= |xE-A|=|A|\,|xA^{-1}-E|=|xA^{T}-E|=|xA-E| \\ &= (-1)^{n}x^{n}\left|\frac{1}{x}E-A\right|=(-1)^{n}x^{n}f\left(\frac{1}{x}\right) \\ &= (-1)^{n}x^{n}\left(\frac{a_{0}}{x^{n}}+\frac{a_{1}}{x^{n-1}}+\cdots+a_{n}\right)=(-1)^{n}(a_{n}x^{n}+a_{n-1}x^{n-1}+\cdots+a_{0}). \end{aligned}$$"
            "\n"
            r"因两多项式在 $x\neq 0$ 时恒等，故多项式恒等，对比系数即得 $a_{i}=(-1)^{n}a_{n-i}\;(i=0,1,\dots,n)$。 $\square$"
            "\n\n"
            r"**特例**：当 $n=3$ 时，$A$ 的特征多项式必形如 $x^{3}-ax^{2}+ax-1\;(a\in\mathbb{R})$。"
        ),
    },
    "AA-P-0252": {
        "primary": (
            r"已知 $i_{1}i_{2}\cdots i_{n}$ 是 $1,2,\dots,n$ 的一个排列，$A=\operatorname{diag}\{\lambda_{1},\dots,\lambda_{n}\},\; B=\operatorname{diag}\{\lambda_{i_{1}},\dots,\lambda_{i_{n}}\}$，证明：$A$ 正交相似于 $B$。"
            "\n\n"
            r"注：取反对角置换阵 $K=(\varepsilon_{n},\varepsilon_{n-1},\dots,\varepsilon_{1})$（满足 $K=K^{T}=K^{-1}$），则 $K^{-1}JK=J^{T}$，由此结合 Jordan 标准形可证任意方阵 $A$ 与其转置 $A^{T}$ 相似。"
        ),
        "secondary": (
            r"**解答.** 令置换矩阵 $P=(\varepsilon_{i_{1}},\varepsilon_{i_{2}},\dots,\varepsilon_{i_{n}})$，易知 $P$ 的各列为单位标准正交基的重新排列，故 $P$ 为正交矩阵；且直接按列验证有 $AP=(\lambda_{i_{1}}\varepsilon_{i_{1}},\dots,\lambda_{i_{n}}\varepsilon_{i_{n}})=PB$，从而 $P^{T}AP=P^{-1}AP=B$，即 $A$ 正交相似于 $B$。 $\square$"
        ),
    },
    "AA-P-0257": {
        "secondary": (
            r"**解答.** $(1)$ 设 $B=(b_{ij})_{3\times 3}$ 与 $A$ 可交换，即 $(A-E)B=B(A-E)$："
            "\n"
            r"$$\begin{pmatrix} 0 & 0 & 1 \\ 0 & 1 & 0 \\ 1 & 0 & 0 \end{pmatrix}\begin{pmatrix} b_{11} & b_{12} & b_{13} \\ b_{21} & b_{22} & b_{23} \\ b_{31} & b_{32} & b_{33} \end{pmatrix}=\begin{pmatrix} b_{11} & b_{12} & b_{13} \\ b_{21} & b_{22} & b_{23} \\ b_{31} & b_{32} & b_{33} \end{pmatrix}\begin{pmatrix} 0 & 0 & 1 \\ 0 & 1 & 0 \\ 1 & 0 & 0 \end{pmatrix}\Longrightarrow\begin{pmatrix} b_{31} & b_{32} & b_{33} \\ b_{21} & b_{22} & b_{23} \\ b_{11} & b_{12} & b_{13} \end{pmatrix}=\begin{pmatrix} b_{13} & b_{12} & b_{11} \\ b_{23} & b_{22} & b_{21} \\ b_{33} & b_{32} & b_{31} \end{pmatrix}.$$"
            "\n"
            r"由此得 $b_{13}=b_{31},\; b_{32}=b_{12},\; b_{33}=b_{11},\; b_{21}=b_{23}$，所以"
            "\n"
            r"$$B=\begin{pmatrix} b_{11} & b_{12} & b_{13} \\ b_{21} & b_{22} & b_{21} \\ b_{13} & b_{12} & b_{11} \end{pmatrix},$$"
            "\n"
            r"其中 $b_{11},b_{12},b_{13},b_{21},b_{22}$ 为任意常数。\n\n"
            r"$(2)$ 由 $(A-E)B=A^{2}-E=(A-E)(A+E)$，又 $|A-E|=\begin{vmatrix} 0 & 0 & 1 \\ 0 & 1 & 0 \\ 1 & 0 & 0 \end{vmatrix}=-1\neq 0$，故 $A-E$ 可逆，两边左乘 $(A-E)^{-1}$ 得"
            "\n"
            r"$$B=A+E=\begin{pmatrix} 2 & 0 & 1 \\ 0 & 3 & 0 \\ 1 & 0 & 2 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0258": {
        "secondary": (
            r"**解答.** 设 $B=(b_{ij})_{3\times 3}$ 与 $A$ 可交换，等价于 $(A-E)B=B(A-E)$，即"
            "\n"
            r"$$\begin{pmatrix} 0 & 0 & 0 \\ 2b_{31} & 2b_{32} & 2b_{33} \\ 3b_{11}+b_{21}+b_{31} & 3b_{12}+b_{22}+b_{32} & 3b_{13}+b_{23}+b_{33} \end{pmatrix}=\begin{pmatrix} 3b_{13} & b_{13} & 2b_{12}+b_{13} \\ 3b_{23} & b_{23} & 2b_{22}+b_{23} \\ 3b_{33} & b_{33} & 2b_{32}+b_{33} \end{pmatrix}.$$"
            "\n"
            r"比较对应元素解得 $b_{12}=b_{13}=0,\; b_{22}=b_{33}-b_{32},\; b_{23}=2b_{32},\; b_{31}=3b_{32},\; b_{11}=b_{33}-b_{32}-\frac{1}{3}b_{21}$（$b_{21},b_{32},b_{33}$ 为自由常数），因此"
            "\n"
            r"$$B=\begin{pmatrix} b_{33}-b_{32}-\frac{1}{3}b_{21} & 0 & 0 \\ b_{21} & b_{33}-b_{32} & 2b_{32} \\ 3b_{32} & b_{32} & b_{33} \end{pmatrix}. \quad \square$$"
            "\n\n"
            r"注. 中心化子空间 $C(A)$ 为 $3$ 维子空间，其一组基为"
            "\n"
            r"$$A_{1}=\begin{pmatrix} -\frac{1}{3} & 0 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 0 \end{pmatrix},\quad A_{2}=\begin{pmatrix} -1 & 0 & 0 \\ 0 & -1 & 2 \\ 3 & 1 & 0 \end{pmatrix},\quad A_{3}=\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}.$$"
        ),
    },
    "AA-P-0260": {
        "secondary": (
            r"**解答.** 先取 $J=E_{12}+E_{23}+\cdots +E_{n-1,n}$，由 $AJ=JA$ 知 $A$ 为 $J$ 的多项式（即同斜对角元素相等的上 Toeplitz 阵）。再取 $B=E_{12}+2E_{23}+\cdots +(n-1)E_{n-1,n}$，由 $AB=BA$ 得"
            "\n"
            r"$$\begin{pmatrix} 0 & a_{11} & 2a_{12} & \cdots & (n-2)a_{1,n-2} & (n-1)a_{1,n-1} \\ 0 & 0 & 2a_{11} & \cdots & (n-2)a_{1,n-3} & (n-1)a_{1,n-2} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 0 & (n-1)a_{11} \\ 0 & 0 & 0 & \cdots & 0 & 0 \end{pmatrix}=\begin{pmatrix} 0 & a_{11} & a_{12} & \cdots & a_{1,n-2} & a_{1,n-1} \\ 0 & 0 & 2a_{11} & \cdots & 2a_{1,n-3} & 2a_{1,n-2} \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 0 & (n-1)a_{11} \\ 0 & 0 & 0 & \cdots & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"比较第 $1$ 行得 $a_{12}=a_{13}=\cdots =a_{1,n-1}=0$，故 $A=a_{11}E_{n}+a_{1n}E_{1n}$。"
            r"反过来，对角元全为 $0$ 的上三角矩阵 $X$ 恒有 $XE_{1n}=E_{1n}X=O$，故所求全体构成以 $E_{n},E_{1n}$ 为基的 $2$ 维子空间。 $\square$"
        ),
    },
    "AA-P-0263": {
        "primary": r"求矩阵 $A=\begin{pmatrix} 1 & 1 & 1 & 1 \\ 2 & 1 & 1 & 1 \\ 1 & 2 & 1 & 1 \\ 1 & 1 & 2 & 1 \end{pmatrix}$ 的逆矩阵 $A^{-1}$。",
        "secondary": (
            r"**解答.** 对 $(A,E)$ 作初等行变换："
            "\n"
            r"$$\begin{aligned} (A,E) &= \begin{pmatrix} 1 & 1 & 1 & 1 & 1 & 0 & 0 & 0 \\ 2 & 1 & 1 & 1 & 0 & 1 & 0 & 0 \\ 1 & 2 & 1 & 1 & 0 & 0 & 1 & 0 \\ 1 & 1 & 2 & 1 & 0 & 0 & 0 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 1 & 1 & 1 & 1 & 0 & 0 & 0 \\ 0 & -1 & -1 & -1 & -2 & 1 & 0 & 0 \\ 0 & 1 & 0 & 0 & -1 & 0 & 1 & 0 \\ 0 & 0 & 1 & 0 & -1 & 0 & 0 & 1 \end{pmatrix} \\ &\to \begin{pmatrix} 1 & 1 & 1 & 1 & 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & -1 & 0 & 1 & 0 \\ 0 & 0 & 1 & 0 & -1 & 0 & 0 & 1 \\ 0 & 0 & 0 & 1 & 4 & -1 & -1 & -1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 & 0 & -1 & 1 & 0 & 0 \\ 0 & 1 & 0 & 0 & -1 & 0 & 1 & 0 \\ 0 & 0 & 1 & 0 & -1 & 0 & 0 & 1 \\ 0 & 0 & 0 & 1 & 4 & -1 & -1 & -1 \end{pmatrix}, \end{aligned}$$"
            "\n"
            r"故 $A^{-1}=\begin{pmatrix} -1 & 1 & 0 & 0 \\ -1 & 0 & 1 & 0 \\ -1 & 0 & 0 & 1 \\ 4 & -1 & -1 & -1 \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-P-0264": {
        "secondary": (
            r"**解答.** 易见 $|A|=6\neq 0$，故 $AX=B$ 的解为 $X=A^{-1}B$，$XA=B$ 的解为 $X=BA^{-1}$。\n"
            r"先对 $(A,B)$ 作初等行变换化 $A$ 为 $E$："
            "\n"
            r"$$(A,B)=\begin{pmatrix} 1 & 0 & -1 & 2 & -3 & 1 \\ 0 & 4 & 2 & 1 & 1 & 0 \\ 1 & -1 & 0 & 2 & 1 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & -1 & 2 & -3 & 1 \\ 0 & 1 & -1 & 0 & -4 & 0 \\ 0 & 0 & 6 & 1 & 17 & 0 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 & \frac{13}{6} & -\frac{1}{6} & 1 \\ 0 & 1 & 0 & \frac{1}{6} & -\frac{7}{6} & 0 \\ 0 & 0 & 1 & \frac{1}{6} & \frac{17}{6} & 0 \end{pmatrix},$$"
            "\n"
            r"因此 $A^{-1}B=\begin{pmatrix} \frac{13}{6} & -\frac{1}{6} & 1 \\ \frac{1}{6} & -\frac{7}{6} & 0 \\ \frac{1}{6} & \frac{17}{6} & 0 \end{pmatrix}$。\n\n"
            r"再对 $\begin{pmatrix} A \\ B \end{pmatrix}$ 作初等列变换化 $A$ 为 $E$："
            "\n"
            r"$$\begin{pmatrix} A \\ B \end{pmatrix}=\begin{pmatrix} 1 & 0 & -1 \\ 0 & 4 & 2 \\ 1 & -1 & 0 \\ 2 & -3 & 1 \\ 1 & 1 & 0 \\ 2 & 1 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & 4 & 2 \\ 1 & -1 & 1 \\ 2 & -3 & 3 \\ 1 & 1 & 1 \\ 2 & 1 & 3 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \\ -1 & 0 & 3 \\ \frac{2}{3} & \frac{1}{3} & \frac{1}{3} \\ \frac{1}{3} & \frac{2}{3} & \frac{5}{3} \end{pmatrix}=\begin{pmatrix} E \\ BA^{-1} \end{pmatrix},$$"
            "\n"
            r"于是 $BA^{-1}=\begin{pmatrix} -1 & 0 & 3 \\ \frac{2}{3} & \frac{1}{3} & \frac{1}{3} \\ \frac{1}{3} & \frac{2}{3} & \frac{5}{3} \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-P-0265": {
        "secondary": (
            r"**解答.** 注意到 $A$ 不可逆（$r(A)=2$）。记 $X=(\alpha_{1},\alpha_{2},\alpha_{3}),\; B=(\beta_{1},\beta_{2},\beta_{3})$，则 $AX=B \iff A\alpha_{i}=\beta_{i}\;(i=1,2,3)$。对 $(A,B)$ 作初等行变换："
            "\n"
            r"$$(A,B)=\begin{pmatrix} 3 & -1 & 2 & 3 & 9 & 7 \\ 4 & -3 & 3 & 1 & 11 & 7 \\ 1 & 3 & 0 & 7 & 5 & 7 \end{pmatrix}\to\begin{pmatrix} 1 & 3 & 0 & 7 & 5 & 7 \\ 4 & -3 & 3 & 1 & 11 & 7 \\ 3 & -1 & 2 & 3 & 9 & 7 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & \frac{3}{5} & \frac{8}{5} & \frac{16}{5} & \frac{14}{5} \\ 0 & 1 & -\frac{1}{5} & \frac{9}{5} & \frac{3}{5} & \frac{7}{5} \\ 0 & 0 & 0 & 0 & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"由此得各列方程通解："
            "\n"
            r"$$x_{1i}=-\frac{3}{5}x_{3i}+\frac{b'_{1i}}{5},\quad x_{2i}=\frac{1}{5}x_{3i}+\frac{b'_{2i}}{5}\quad (i=1,2,3),$$"
            "\n"
            r"记自由未知量 $x_{3i}=5c_{i}\;(c_{1},c_{2},c_{3}\in P$ 为任意常数），于是全部解矩阵为"
            "\n"
            r"$$X=\begin{pmatrix} -3c_{1}+\frac{8}{5} & -3c_{2}+\frac{16}{5} & -3c_{3}+\frac{14}{5} \\ c_{1}+\frac{9}{5} & c_{2}+\frac{3}{5} & c_{3}+\frac{7}{5} \\ 5c_{1} & 5c_{2} & 5c_{3} \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0266": {
        "primary": (
            r"分别求数域 $P$ 上的三阶与四阶可逆矩阵 $P$ 与 $Q$，使得"
            "\n"
            r"$$P\begin{pmatrix} 1 & 0 & 1 & -1 \\ 0 & 3 & 1 & 4 \\ 2 & 7 & 6 & -1 \end{pmatrix}Q=\begin{pmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \end{pmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 对组合分块阵 $\begin{pmatrix} A & E_{3} \\ E_{4} & O \end{pmatrix}$ 前 $3$ 行作初等行变换、前 $4$ 列作初等列变换，直至 $A$ 化为标准形 $\begin{pmatrix} E_{3} & 0 \end{pmatrix}$："
            "\n"
            r"$$\begin{pmatrix} 1 & 0 & 1 & -1 & 1 & 0 & 0 \\ 0 & 3 & 1 & 4 & 0 & 1 & 0 \\ 2 & 7 & 6 & -1 & 0 & 0 & 1 \\ 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 & 4 & \frac{11}{5} & \frac{7}{5} & -\frac{3}{5} \\ 0 & 1 & 0 & 3 & \frac{2}{5} & \frac{4}{5} & -\frac{1}{5} \\ 0 & 0 & 1 & -5 & -\frac{6}{5} & -\frac{7}{5} & \frac{3}{5} \\ 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 & 0 & \frac{11}{5} & \frac{7}{5} & -\frac{3}{5} \\ 0 & 1 & 0 & 0 & \frac{2}{5} & \frac{4}{5} & -\frac{1}{5} \\ 0 & 0 & 1 & 0 & -\frac{6}{5} & -\frac{7}{5} & \frac{3}{5} \\ 1 & 0 & 0 & -4 & 0 & 0 & 0 \\ 0 & 1 & 0 & -3 & 0 & 0 & 0 \\ 0 & 0 & 1 & 5 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"于是可取（不唯一）"
            "\n"
            r"$$P=\begin{pmatrix} \frac{11}{5} & \frac{7}{5} & -\frac{3}{5} \\ \frac{2}{5} & \frac{4}{5} & -\frac{1}{5} \\ -\frac{6}{5} & -\frac{7}{5} & \frac{3}{5} \end{pmatrix},\qquad Q=\begin{pmatrix} 1 & 0 & 0 & -4 \\ 0 & 1 & 0 & -3 \\ 0 & 0 & 1 & 5 \\ 0 & 0 & 0 & 1 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0269": {
        "primary": (
            r"设 $A=(a_{ij})$ 是 $n$ 阶矩阵，其中"
            "\n"
            r"$$a_{ij}=\begin{cases} 2, & i=j+1,\; 1\leq j\leq n-1; \\ 1, & \text{其他情况}, \end{cases}$$"
            "\n"
            r"求矩阵 $A$ 的特征多项式。"
        ),
        "secondary": (
            r"**解答.** 注意到 $A=J+\alpha\alpha^{T}$，其中 $J=\begin{pmatrix} 0 & 0 & \cdots & 0 & 0 \\ 1 & 0 & \cdots & 0 & 0 \\ \vdots & \ddots & \ddots & \vdots & \vdots \\ 0 & \cdots & 1 & 0 & 0 \end{pmatrix}_{n\times n}$，$\alpha=(1,1,\dots,1)^{T}$。"
            r"因 $J^{n}=O$，当 $\lambda\neq 0$ 时，$(\lambda E-J)^{-1}=\frac{1}{\lambda}E+\frac{1}{\lambda^{2}}J+\cdots+\frac{1}{\lambda^{n}}J^{n-1}$。由打洞原理："
            "\n"
            r"$$|\lambda E-A|=|(\lambda E-J)-\alpha\alpha^{T}|=|\lambda E-J|\bigl(1-\alpha^{T}(\lambda E-J)^{-1}\alpha\bigr)=\lambda^{n}\left(1-\frac{n}{\lambda}-\frac{n-1}{\lambda^{2}}-\cdots-\frac{2}{\lambda^{n-1}}-\frac{1}{\lambda^{n}}\right)=\lambda^{n}-n\lambda^{n-1}-(n-1)\lambda^{n-2}-\cdots-2\lambda-1.$$"
            "\n"
            r"由多项式连续性，上式对 $\lambda=0$ 亦成立，故 $f(\lambda)=\lambda^{n}-n\lambda^{n-1}-(n-1)\lambda^{n-2}-\cdots-2\lambda-1$。 $\square$"
        ),
    },
    "AA-P-0271": {
        "secondary": (
            r"**解答.** 注意到 $A=\alpha\alpha^{T}-E$，其中 $\alpha=(1,1,\dots,1)^{T}$，故（Sherman-Morrison 公式）"
            "\n"
            r"$$A^{-1}=-(E-\alpha\alpha^{T})^{-1}=-\bigl[E+(1-\alpha^{T}\alpha)^{-1}\alpha\alpha^{T}\bigr]=-E+\frac{1}{n-1}\alpha\alpha^{T}=\begin{pmatrix} \frac{2-n}{n-1} & \frac{1}{n-1} & \frac{1}{n-1} & \cdots & \frac{1}{n-1} \\ \frac{1}{n-1} & \frac{2-n}{n-1} & \frac{1}{n-1} & \cdots & \frac{1}{n-1} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ \frac{1}{n-1} & \frac{1}{n-1} & \frac{1}{n-1} & \cdots & \frac{2-n}{n-1} \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0280": {
        "secondary": (
            r"**解答.** 对阶数 $n$ 用数学归纳法。$n=1$ 显然成立。假设对 $n-1$ 阶成立，设 $n$ 阶阵 $A=\begin{pmatrix} A_{1} & \alpha \\ \beta^{T} & a_{nn} \end{pmatrix}$，则 $A_{1}$ 的各阶顺序主子式均非零，故存在 $n-1$ 阶下三角矩阵 $B_{1}$ 使 $B_{1}A_{1}$ 为上三角阵。又 $|A_{1}|\neq 0$，作分块行变换"
            "\n"
            r"$$\begin{pmatrix} E_{n-1} & O \\ -\beta^{T}A_{1}^{-1} & 1 \end{pmatrix}\begin{pmatrix} A_{1} & \alpha \\ \beta^{T} & a_{nn} \end{pmatrix}=\begin{pmatrix} A_{1} & \alpha \\ O^{T} & a_{nn}-\beta^{T}A_{1}^{-1}\alpha \end{pmatrix},$$"
            "\n"
            r"再左乘 $\begin{pmatrix} B_{1} & O \\ O^{T} & 1 \end{pmatrix}$ 得上三角矩阵 $\begin{pmatrix} B_{1}A_{1} & B_{1}\alpha \\ O^{T} & a_{nn}-\beta^{T}A_{1}^{-1}\alpha \end{pmatrix}$，记"
            "\n"
            r"$$B=\begin{pmatrix} B_{1} & O \\ O^{T} & 1 \end{pmatrix}\begin{pmatrix} E_{n-1} & O \\ -\beta^{T}A_{1}^{-1} & 1 \end{pmatrix},$$"
            "\n"
            r"则 $B$ 为下三角矩阵且 $BA$ 为上三角矩阵。 $\square$"
        ),
    },
    "AA-P-0281": {
        "secondary": (
            r"**解答.** 对阶数 $n$ 用数学归纳法。$n=1$ 显然。设对 $n-1$ 阶成立，对 $A=\begin{pmatrix} A_{n-1} & \alpha \\ \beta^{T} & a_{nn} \end{pmatrix}$ 作 Schur 分解："
            "\n"
            r"$$\begin{pmatrix} E_{n-1} & O \\ -\beta^{T}A_{n-1}^{-1} & 1 \end{pmatrix}A\begin{pmatrix} E_{n-1} & -A_{n-1}^{-1}\alpha \\ O^{T} & 1 \end{pmatrix}=\begin{pmatrix} A_{n-1} & O \\ O^{T} & a_{nn}-\beta^{T}A_{n-1}^{-1}\alpha \end{pmatrix}.$$"
            "\n"
            r"两边取逆化简，设 $s=a_{nn}-\beta^{T}A_{n-1}^{-1}\alpha$，则"
            "\n"
            r"$$A^{-1}=\begin{pmatrix} A_{n-1}^{-1}+s^{-1}A_{n-1}^{-1}\alpha\beta^{T}A_{n-1}^{-1} & -s^{-1}A_{n-1}^{-1}\alpha \\ -s^{-1}\beta^{T}A_{n-1}^{-1} & s^{-1} \end{pmatrix}.$$"
            "\n"
            r"因 $|A|=|A_{n-1}|\cdot s>0$ 且 $|A_{n-1}|>0$，故 $s>0$；又 $\alpha,\beta$ 元素皆为负（从而 $-\alpha,-\beta$ 皆为正），由归纳假设 $A_{n-1}^{-1}$ 元素全为正，故 $A^{-1}$ 的所有元素均大于 $0$。 $\square$"
        ),
    },
    "AA-P-0282": {
        "secondary": (
            r"**解答.** 对 $n$ 用数学归纳法。$n=1$ 显然；设对 $n-1$ 阶成立，将对称阵分块为 $A=\begin{pmatrix} A_{n-1} & \alpha \\ \alpha^{T} & a_{nn} \end{pmatrix}$。"
            r"存在 $n-1$ 阶特殊上三角矩阵 $T_{1}$ 使 $T_{1}^{T}A_{n-1}T_{1}$ 为对角阵且顺序主子式不变。取特殊上三角矩阵 $P=\begin{pmatrix} E_{n-1} & -A_{n-1}^{-1}\alpha \\ O^{T} & 1 \end{pmatrix}$ 与 $T=P\begin{pmatrix} T_{1} & O \\ O^{T} & 1 \end{pmatrix}$，则"
            "\n"
            r"$$T^{T}AT=\begin{pmatrix} T_{1}^{T}A_{n-1}T_{1} & O \\ O^{T} & a_{nn}-\alpha^{T}A_{n-1}^{-1}\alpha \end{pmatrix}$$"
            "\n"
            r"为对角矩阵，且前 $n-1$ 个顺序主子式与 $A$ 相同；又 $|T|=1$，故 $|T^{T}AT|=|A|$，第 $n$ 个顺序主子式也相同。\n\n"
            r"注. 进一步，若顺序主子式 $D_{k}\neq 0\;(k=1,\dots,n)$，则对角阵 $B=\operatorname{diag}\left\{D_{1},\frac{D_{2}}{D_{1}},\dots,\frac{D_{n}}{D_{n-1}}\right\}$ 唯一，且由 $T_{1}^{T}(T^{T})^{-1}B=BT_{1}^{-1}T$ 左右分别下/上三角均等于对角阵 $B$ 可知 $T$ 亦唯一。 $\square$"
        ),
    },
    "AA-P-0285": {
        "secondary": (
            r"**解答.** 记 $B=\begin{pmatrix} 2 & 0 \\ 1 & 7 \end{pmatrix},\; C=\begin{pmatrix} -2 & 0 \\ -1 & -6 \end{pmatrix}$，则 $B^{-1}=\frac{1}{14}\begin{pmatrix} 7 & 0 \\ -1 & 2 \end{pmatrix},\; C^{-1}=\frac{1}{12}\begin{pmatrix} -6 & 0 \\ 1 & -2 \end{pmatrix}$，且 $A=\begin{pmatrix} B & B \\ -C & C \end{pmatrix}$。由分块分解"
            "\n"
            r"$$\begin{pmatrix} B & B \\ -C & C \end{pmatrix}=\begin{pmatrix} B & O \\ O & 2C \end{pmatrix}\begin{pmatrix} E & O \\ -\frac{1}{2}E & E \end{pmatrix}\begin{pmatrix} E & E \\ O & E \end{pmatrix},$$"
            "\n"
            r"两端取逆得"
            "\n"
            r"$$\begin{aligned} A^{-1} &= \begin{pmatrix} E & -E \\ O & E \end{pmatrix}\begin{pmatrix} E & O \\ \frac{1}{2}E & E \end{pmatrix}\begin{pmatrix} B^{-1} & O \\ O & \frac{1}{2}C^{-1} \end{pmatrix}=\begin{pmatrix} \frac{1}{2}B^{-1} & -\frac{1}{2}C^{-1} \\ \frac{1}{2}B^{-1} & \frac{1}{2}C^{-1} \end{pmatrix} \\ &= \begin{pmatrix} \frac{1}{4} & 0 & \frac{1}{4} & 0 \\ -\frac{1}{28} & \frac{1}{14} & -\frac{1}{24} & \frac{1}{12} \\ \frac{1}{4} & 0 & -\frac{1}{4} & 0 \\ -\frac{1}{28} & \frac{1}{14} & \frac{1}{24} & -\frac{1}{12} \end{pmatrix}. \quad \square \end{aligned}$$"
        ),
    },
    "AA-P-0286": {
        "secondary": (
            r"**解答.** 易计算 $|B|=1\neq 0$，对 $(B,E)$ 作初等行变换："
            "\n"
            r"$$\begin{pmatrix} 1 & 1 & 2 & 1 & 0 & 0 \\ 2 & 3 & 1 & 0 & 1 & 0 \\ 3 & 4 & 4 & 0 & 0 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 1 & 2 & 1 & 0 & 0 \\ 0 & 1 & -3 & -2 & 1 & 0 \\ 0 & 0 & 1 & -1 & -1 & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 & 8 & 4 & -5 \\ 0 & 1 & 0 & -5 & -2 & 3 \\ 0 & 0 & 1 & -1 & -1 & 1 \end{pmatrix}.$$"
            "\n"
            r"因此 $B^{-1}=\begin{pmatrix} 8 & 4 & -5 \\ -5 & -2 & 3 \\ -1 & -1 & 1 \end{pmatrix}$，进而 $-B^{-2}=\begin{pmatrix} -49 & -29 & 33 \\ 33 & 19 & -22 \\ 4 & 3 & -3 \end{pmatrix}$。"
            r"又由 $\begin{pmatrix} B & E \\ O & B \end{pmatrix}\begin{pmatrix} E & -B^{-1} \\ O & E \end{pmatrix}=\begin{pmatrix} B & O \\ O & B \end{pmatrix}$，两端取逆并结合 $|A|=|B|^{2}=1$ 得"
            "\n"
            r"$$A^{*}=|A|A^{-1}=\begin{pmatrix} B^{-1} & -B^{-2} \\ O & B^{-1} \end{pmatrix}=\begin{pmatrix} 8 & 4 & -5 & -49 & -29 & 33 \\ -5 & -2 & 3 & 33 & 19 & -22 \\ -1 & -1 & 1 & 4 & 3 & -3 \\ 0 & 0 & 0 & 8 & 4 & -5 \\ 0 & 0 & 0 & -5 & -2 & 3 \\ 0 & 0 & 0 & -1 & -1 & 1 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0287": {
        "secondary": (
            r"**解答.** 通过打洞分块消元，有"
            "\n"
            r"$$\begin{pmatrix} E & O \\ -E & E \end{pmatrix}\begin{pmatrix} A & B \\ B & A \end{pmatrix}\begin{pmatrix} E & O \\ E & E \end{pmatrix}\begin{pmatrix} E & -(A+B)^{-1}B \\ O & E \end{pmatrix}=\begin{pmatrix} A+B & O \\ O & A-B \end{pmatrix}.$$"
            "\n"
            r"两端取逆得"
            "\n"
            r"$$\begin{aligned} D^{-1} &= \begin{pmatrix} E & O \\ E & E \end{pmatrix}\begin{pmatrix} E & -(A+B)^{-1}B \\ O & E \end{pmatrix}\begin{pmatrix} (A+B)^{-1} & O \\ O & (A-B)^{-1} \end{pmatrix}\begin{pmatrix} E & O \\ -E & E \end{pmatrix} \\ &= \begin{pmatrix} (A+B)^{-1}+(A+B)^{-1}B(A-B)^{-1} & -(A+B)^{-1}B(A-B)^{-1} \\ (A+B)^{-1}B(A-B)^{-1} & \dots \end{pmatrix} \end{aligned}$$"
            "\n"
            r"利用恒等式 $(A+B)^{-1}B(A-B)^{-1}=\frac{1}{2}(A+B)^{-1}[(A+B)-(A-B)](A-B)^{-1}=\frac{1}{2}\bigl[(A-B)^{-1}-(A+B)^{-1}\bigr]$ 化简即得"
            "\n"
            r"$$D^{-1}=\frac{1}{2}\begin{pmatrix} (A+B)^{-1}+(A-B)^{-1} & (A+B)^{-1}-(A-B)^{-1} \\ (A+B)^{-1}-(A-B)^{-1} & (A+B)^{-1}+(A-B)^{-1} \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0303": {
        "secondary": (
            r"**解答.** 直接对分块矩阵作广义初等变换（设 $A^{2}P=A$）：第 $1$ 行左乘 $A$ 加到第 $2$ 行，第 $1$ 列右乘 $A$ 加到第 $2$ 列，再第 $2$ 列右乘 $-P$ 加到第 $1$ 列："
            "\n"
            r"$$\begin{pmatrix} A+B & O \\ O & O \end{pmatrix}\to\begin{pmatrix} A+B & O \\ A^{2} & O \end{pmatrix}\to\begin{pmatrix} A+B & A^{2} \\ A^{2} & A^{3} \end{pmatrix}\to\begin{pmatrix} B & A^{2} \\ O & A^{3} \end{pmatrix}.$$"
            "\n"
            r"所以 $r(A+B)=r\begin{pmatrix} B & A^{2} \\ O & A^{3} \end{pmatrix}\geq r(A^{3})+r(B)=r(A)+r(B)$；又 $r(A+B)\leq r(A)+r(B)$，故 $r(A+B)=r(A)+r(B)$。 $\square$"
            "\n\n"
            r"**变形**：若 $AB=BA=O$（不要求 $r(A^{2})=r(A)$），则对有限阶方阵必存在正整数 $m$ 使 $r(A^{2m})=r(A^{m})$，从而 $r(A^{m}+B^{m})=r(A^{m})+r(B^{m})$。"
        ),
    },
    "AA-P-0308": {
        "secondary": (
            r"**解答.** 显然 $\begin{vmatrix} |A| & |B| \\ |C| & |D| \end{vmatrix}=|A||D|-|B||C|$。\n"
            r"(1) 当 $A$ 可逆时，$r(A)=n$，由打洞原理 $n=r\begin{pmatrix} A & B \\ C & D \end{pmatrix}=r(A)+r(D-CA^{-1}B)=n+r(D-CA^{-1}B)$，故 $D=CA^{-1}B$，从而 $|A||D|-|B||C|=0$。\n"
            r"(2) 当 $A$ 不可逆时，$|A|=0$。若 $|B|=0$ 结论显然；若 $|B|\neq 0$，则由"
            "\n"
            r"$$\begin{pmatrix} E & O \\ -DB^{-1} & E \end{pmatrix}\begin{pmatrix} A & B \\ C & D \end{pmatrix}\begin{pmatrix} E & O \\ -B^{-1}A & E \end{pmatrix}=\begin{pmatrix} O & B \\ C-DB^{-1}A & O \end{pmatrix}$$"
            "\n"
            r"知 $n=r(B)+r(C-DB^{-1}A)=n+r(C-DB^{-1}A) \implies C=DB^{-1}A$，结合 $|A|=0$ 得 $|C|=0$，故 $|B||C|=0$。综上结论成立。 $\square$"
        ),
    },
    "AA-P-0315": {
        "secondary": r"**解答.** 由于 $A$ 非幂零，必存在非零复特征值 $\lambda$。若 $S$ 是无限集，则有无穷多个互异复数 $k_{i}\in S$，而 $k_{i}\lambda$ 皆为 $k_{i}A$ 的特征值；因 $k_{i}A\sim A$，故这些互异复数 $k_{i}\lambda$ 都是 $A$ 的特征值，与 $n$ 阶矩阵至多只有 $n$ 个互异特征值矛盾！故 $S$ 必为有限集。 $\square$",
    },
    "AA-P-0317": {
        "secondary": r"**解答.** 由已知有 $A-B=BA-AB$。结合 $A,B$ 对称可知 $A-B$ 为对称矩阵，$BA-AB$ 为反称矩阵，既是实/同域对称又是反称的矩阵只能为零矩阵（注意若在特征不为 $2$ 的数域上），所以 $A-B=O$，即 $A=B$。 $\square$",
    },
    "AA-P-0323": {
        "secondary": (
            r"**解答.** 当 $k=1$ 时显然。设对 $k=m$ 成立，则 $(A+B)^{m+1}=(A+B)^{m}A+(A+B)^{m}B$。"
            r"对任意 $A^{p}B^{q}C^{r}\;(p+q+2r=m)$：由 $BA=AB-C$ 且 $C$ 与 $A,B$ 皆可交换，归纳得 $B^{q}A=AB^{q}-qB^{q-1}C$，从而"
            "\n"
            r"$$(A^{p}B^{q}C^{r})A=A^{p}(AB^{q}-qB^{q-1}C)C^{r}=A^{p+1}B^{q}C^{r}-qA^{p}B^{q-1}C^{r+1},$$"
            "\n"
            r"$(A^{p}B^{q}C^{r})B=A^{p}B^{q+1}C^{r}$，各项指标皆满足 $p'+q'+2r'=m+1$。由归纳法即证。 $\square$"
            "\n\n"
            r"注. 若 $A,B$ 均为幂零矩阵且 $C=AB-BA$ 与 $A,B$ 皆可交换，结合例题 $4.7.11$（$C$ 亦幂零）与本结论可证 $A+B$ 也为幂零矩阵。"
        ),
    },

    # ======================== Chapter 5: 二次型与正定阵 ========================
    "AA-K-0156": {
        "primary": (
            r"任取 $n$ 阶矩阵 $A=(a_{ij})_{n\times n}$，设 $x=(x_{1},\dots ,x_{n})^{T}$ 是 $n$ 维列向量，二次型 $x^{T}Ax$ 是关于 $x_{1},\dots ,x_{n}$ 的二次齐次函数（$x^{T}Ax=x^{T}A^{T}x$），其展开式为"
            "\n"
            r"$$x^{T}Ax=\sum_{i,j=1}^{n} a_{ij}x_{i}x_{j}=\sum_{i=1}^{n} a_{ii}x_{i}^{2}+\sum_{1\leq i<j\leq n}(a_{ij}+a_{ji})x_{i}x_{j}.$$"
            "\n"
            r"例如："
            "\n"
            r"$$A=\begin{pmatrix} -1 & 3 & 4 \\ 2 & 0 & -7 \\ 8 & 1 & 9 \end{pmatrix},\quad B=\begin{pmatrix} -1 & -2 & 10 \\ 7 & 0 & -9 \\ 2 & 3 & 9 \end{pmatrix},\quad C=\begin{pmatrix} -1 & \frac{5}{2} & 6 \\ \frac{5}{2} & 0 & -3 \\ 6 & -3 & 9 \end{pmatrix}$$"
            "\n"
            r"对应同一个二次型：$x^{T}Ax=x^{T}Bx=x^{T}Cx=-x_{1}^{2}+9x_{3}^{2}+5x_{1}x_{2}+12x_{1}x_{3}-6x_{2}x_{3}$。"
        ),
        "secondary": (
            r"一般地，对 $n$ 阶方阵 $A,B$，若 $A+A^{T}=B+B^{T}$，则 $x^{T}Ax=x^{T}Bx$。\n"
            r"反之，给定二次型 $f(x_{1},x_{2},x_{3})=x_{1}^{2}+x_{1}x_{2}+3x_{1}x_{3}+2x_{2}^{2}+4x_{2}x_{3}+3x_{3}^{2}$，可写出无数个矩阵使 $f(x)=x^{T}A_{k}x$，例如："
            "\n"
            r"$$A_{1}=\begin{pmatrix} 1 & 2 & 3 \\ -1 & 2 & 1 \\ 0 & 3 & 3 \end{pmatrix},\quad A_{2}=\begin{pmatrix} 1 & 0 & -5 \\ 1 & 2 & -7 \\ 8 & 11 & 3 \end{pmatrix},\quad A_{3}=\begin{pmatrix} 1 & \frac{1}{2} & \frac{3}{2} \\ \frac{1}{2} & 2 & 2 \\ \frac{3}{2} & 2 & 3 \end{pmatrix}.$$"
            "\n"
            r"注：在所有这些矩阵中，唯一的对称矩阵 $A_{3}=\frac{1}{2}(A+A^{T})$ 专门定义为**二次型的矩阵**。"
        ),
    },
    "AA-K-0158": {
        "secondary": (
            r"5. 一个二次型经过非退化线性替换得到的新二次型矩阵与原矩阵合同（对称阵之间的合同）。\n"
            r"6. 一般由 $A\simeq B$ 不能推出 $A^{k}\simeq B^{k}$（当 $A,B$ 皆为实对称时可推，且可逆时恒有 $A^{-1}\simeq B^{-1}$）；又 $\operatorname{diag}(A_{1},B_{1})\simeq\operatorname{diag}(A_{2},B_{2})$。\n"
            r"7. 初等矩阵 $P$ 满足 $P^{T}AP$ 表示对 $A$ 作相同初等行、列变换。\n"
            r"8. **（打洞原理）**：\n"
            r"- 对分块上三角阵 $\begin{pmatrix} A_{1} & \alpha \\ O^{T} & a_{nn} \end{pmatrix}$，取 $P=\begin{pmatrix} P_{1} & O \\ O^{T} & 1 \end{pmatrix}$ 得 $\begin{pmatrix} P_{1}^{T}A_{1}P_{1} & P_{1}^{T}\alpha \\ O^{T} & a_{nn} \end{pmatrix}$；\n"
            r"- 对对称阵 $\begin{pmatrix} A_{1} & \alpha \\ \alpha^{T} & a_{nn} \end{pmatrix}$（$A_{1}$ 可逆），取 $P=\begin{pmatrix} E_{n-1} & -A_{1}^{-1}\alpha \\ O^{T} & 1 \end{pmatrix}$ 得 $P^{T}AP=\begin{pmatrix} A_{1} & O \\ O^{T} & a_{nn}-\alpha^{T}A_{1}^{-1}\alpha \end{pmatrix}$；\n"
            r"- 对 $\begin{pmatrix} a_{11} & \alpha^{T} \\ \alpha & A_{n-1} \end{pmatrix}$（$a_{11}\neq 0$），取 $P=\begin{pmatrix} 1 & -\frac{1}{a_{11}}\alpha^{T} \\ O & E_{n-1} \end{pmatrix}$ 得 $P^{T}AP=\begin{pmatrix} a_{11} & O^{T} \\ O & A_{n-1}-\frac{1}{a_{11}}\alpha\alpha^{T} \end{pmatrix}$。\n\n"
            r"9. **配方法求合同对角形示例**：化 $f=2x_{1}x_{2}+2x_{1}x_{3}-6x_{2}x_{3}$ 成标准形（$A=\begin{pmatrix} 0 & 1 & 1 \\ 1 & 0 & -3 \\ 1 & -3 & 0 \end{pmatrix}$），对 $\begin{pmatrix} A \\ E \end{pmatrix}$ 前 3 行与 3 列同步初等变换："
            "\n"
            r"$$\begin{pmatrix} A \\ E \end{pmatrix}\to\cdots\to\begin{pmatrix} 2 & 0 & 0 \\ 0 & -\frac{1}{2} & 0 \\ 0 & 0 & 6 \\ 1 & -\frac{1}{2} & 3 \\ 1 & \frac{1}{2} & -1 \\ 0 & 0 & 1 \end{pmatrix}\xrightarrow{\text{第2行、列同乘2}}\begin{pmatrix} 2 & 0 & 0 \\ 0 & -2 & 0 \\ 0 & 0 & 6 \\ 1 & -1 & 3 \\ 1 & 1 & -1 \\ 0 & 0 & 1 \end{pmatrix},$$"
            "\n"
            r"取 $P=\begin{pmatrix} 1 & -1 & 3 \\ 1 & 1 & -1 \\ 0 & 0 & 1 \end{pmatrix}$ 即有 $P^{T}AP=\operatorname{diag}(2,-2,6)$（标准形与线性替换皆不唯一，但惯性指数唯一：实对称阵合同 $\iff$ 正、负惯性指数相同；复对称阵合同 $\iff$ 秩相同）。"
        ),
    },
    "AA-K-0160": {
        "primary": r"正定是一种特殊的半正定，可逆的半正定矩阵就是正定矩阵；为此先通过引理刻画 $C^{T}C$ 矩阵的秩（见定理 $5.3.1$）。",
    },
    "AA-K-0162": {
        "secondary": (
            r"**解答.** 考虑线性方程组 $Ax=0$ 与 $A^{T}Ax=0$ 的同解性：若 $Ax=0$，显然 $A^{T}Ax=0$；反之若 $A^{T}Ax=0$，则 $x^{T}A^{T}Ax=(Ax)^{T}(Ax)=\|Ax\|_{2}^{2}=0$，因 $Ax$ 为实向量故 $Ax=0$。两方程组同解，故 $n-r(A)=n-r(A^{T}A)$，即 $r(A^{T}A)=r(A)$。 $\square$"
        ),
    },
    "AA-K-0167": {
        "primary": (
            r"设 $\eta$ 是欧氏空间 $V$ 的一个固定的非零向量，则对任意 $\alpha\in V$，$\alpha$ 在 $\eta$ 上的正交投影 $\mathcal{A}\alpha$ 为"
            "\n"
            r"$$\mathcal{A}\alpha=\frac{(\alpha,\eta)}{(\eta,\eta)}\eta.$$"
            "\n"
            r"特别地，当 $\eta$ 为单位向量时，$\mathcal{A}\alpha=(\alpha,\eta)\eta$。"
        ),
    },
    "AA-K-0168": {
        "primary": (
            r"设 $\alpha_{1},\alpha_{2},\dots ,\alpha_{n}$ 是欧氏空间 $V$ 的一组正交基，则对任意 $\alpha\in V$ 有 Fourier 展开"
            "\n"
            r"$$\alpha=\frac{(\alpha,\alpha_{1})}{(\alpha_{1},\alpha_{1})}\alpha_{1}+\frac{(\alpha,\alpha_{2})}{(\alpha_{2},\alpha_{2})}\alpha_{2}+\cdots+\frac{(\alpha,\alpha_{n})}{(\alpha_{n},\alpha_{n})}\alpha_{n}.$$"
            "\n"
            r"**Gram-Schmidt 正交化与 QR 分解**：给定基 $\alpha_{1},\dots,\alpha_{n}$，依次构造正交基"
            "\n"
            r"$$\beta_{1}=\alpha_{1},\qquad \beta_{k}=\alpha_{k}-\sum_{i=1}^{k-1}\frac{(\alpha_{k},\beta_{i})}{(\beta_{i},\beta_{i})}\beta_{i}\quad (k=2,\dots,n),$$"
            "\n"
            r"再单位化 $\eta_{i}=\dfrac{\beta_{i}}{|\beta_{i}|}$，记 $b_{ii}=|\beta_{i}|>0$，即得上三角分解"
            "\n"
            r"$$(\alpha_{1},\alpha_{2},\dots ,\alpha_{n})=(\eta_{1},\eta_{2},\dots ,\eta_{n})\begin{pmatrix} b_{11} & b_{12} & \cdots & b_{1n} \\ 0 & b_{22} & \cdots & b_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & b_{nn} \end{pmatrix}.$$"
        ),
    },
    "AA-K-0170": {
        "secondary": (
            r"都是 $A$ 的特征值；从合同角度看，$B$ 对称推得 $A$ 对称，且 $\lambda_{1},\dots,\lambda_{n}$ 的正、负个数即为 $A$ 的正、负惯性指数。\n"
            r"注 2. 正交相似的前提是 $A,B$ 必须是**实数域**上的矩阵，研究关键常在特征值是否全为实数（常用共轭转置法）。"
        ),
    },
    "AA-K-0180": {
        "primary": r"为突出定理 $5.5.1$ 证明（特征子空间正交分解 + 归纳降阶）的威力，下文通过数道典型例题集中演练实对称/正交结构论证。",
    },
    "AA-K-0182": {
        "secondary": (
            r"**解答.** $(1)$ $|A|=1$ 时，由例 $5.6.3$ 的 $(1)$ 可设 $A=\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}\;(\theta\in[0,2\pi))$。"
            r"若 $0\leq\theta\leq\pi$ 取 $E^{-1}AE=A$；若 $\pi<\theta<2\pi$，令 $\alpha=2\pi-\theta\in(0,\pi)$，则"
            "\n"
            r"$$\begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}^{-1}A\begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}=\begin{pmatrix} \cos\alpha & -\sin\alpha \\ \sin\alpha & \cos\alpha \end{pmatrix}.$$"
            "\n\n"
            r"$(2)$ $|A|=-1$ 时，$-1$ 必为 $A$ 的特征值。取单位特征向量 $\eta_{1}$ 扩充为 $\mathbb{R}^{2}$ 标准正交基，记正交阵 $T=(\eta_{1},\eta_{2})$，则 $T^{-1}AT=\begin{pmatrix} -1 & a_{1} \\ 0 & a_{2} \end{pmatrix}$ 仍正交，故 $a_{1}=0$；结合 $|A|=-1$ 得 $a_{2}=1$，即 $T^{-1}AT=\begin{pmatrix} -1 & 0 \\ 0 & 1 \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-K-0186": {
        "secondary": (
            r"**解答.** 当 $n=1$ 或 $2$ 时结论显然。假设对阶数 $\leq n-1$ 成立，考虑 $n$ 阶实反称矩阵 $A$：\n"
            r"① 若 $A$ 有特征值 $0$，取单位实特征向量 $\eta_{n}$ 扩为 $\mathbb{R}^{n}$ 标准正交基 $T=(\eta_{1},\dots,\eta_{n})$，则 $T^{T}AT=\begin{pmatrix} A_{n-1} & 0 \\ \xi^{T} & 0 \end{pmatrix}$ 反称，故 $\xi=0$，对 $A_{n-1}$ 用归纳假设即得。\n"
            r"② 若 $A$ 无特征值 $0$，取非零纯虚特征值 $b_{1}i$ 及特征向量 $\alpha+i\beta$（由例 $5.7.1$ 知 $\alpha\perp\beta$ 且 $|\alpha|=|\beta|$），单位化为 $\varepsilon_{1},\varepsilon_{2}$ 满足 $A\varepsilon_{1}=-b_{1}\varepsilon_{2},\; A\varepsilon_{2}=b_{1}\varepsilon_{1}$。"
            r"将其扩为标准正交基 $Q=(\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n})$，则"
            "\n"
            r"$$Q^{T}AQ=\begin{pmatrix} 0 & b_{1} & \xi_{1}^{T} \\ -b_{1} & 0 & \xi_{2}^{T} \\ -\xi_{1} & -\xi_{2} & A_{n-2} \end{pmatrix},$$"
            "\n"
            r"由 $Q^{T}AQ$ 反称及前两列由基向量像决定知 $\xi_{1}=\xi_{2}=0$，再对 $n-2$ 阶实反称阵 $A_{n-2}$ 应用归纳假设即证。 $\square$"
        ),
    },
    "AA-K-0187": {
        "secondary": (
            r"**解答.** 数学归纳法。$n=1,2$ 显然。设对 $\leq n-1\;(n\geq 3)$ 阶成立：\n"
            r"① 若 $a_{12}\neq 0$，分块 $A=\begin{pmatrix} A_{1} & A_{2} \\ -A_{2}^{T} & A_{4} \end{pmatrix}$，取 $P=\begin{pmatrix} E_{2} & -A_{1}^{-1}A_{2} \\ O & E_{n-2} \end{pmatrix}$，则"
            "\n"
            r"$$P^{T}AP=\begin{pmatrix} A_{1} & O \\ O & A_{4}+A_{2}^{T}A_{1}^{-1}A_{2} \end{pmatrix},$$"
            "\n"
            r"其中 $A_{1}\simeq\begin{pmatrix} 0 & 1 \\ -1 & 0 \end{pmatrix}$，对反称阵 $A_{4}+A_{2}^{T}A_{1}^{-1}A_{2}$ 用归纳假设即得。\n"
            r"② 若 $a_{12}=0$ 但存在 $a_{1j}\neq 0$，将第 $j$ 行、列加到第 $2$ 行、列转化为 ①。\n"
            r"③ 若第 $1$ 行全为 $0$，则 $A=\begin{pmatrix} 0 & 0^{T} \\ 0 & A_{n-1} \end{pmatrix}$，取置换阵 $Q=\begin{pmatrix} 0 & 1 \\ E_{n-1} & 0 \end{pmatrix}$ 得 $Q^{T}AQ=\begin{pmatrix} A_{n-1} & 0 \\ 0^{T} & 0 \end{pmatrix}$，对 $A_{n-1}$ 用归纳假设即证。 $\square$"
        ),
    },
    "AA-K-0190": {
        "primary": (
            r"设 $n$ 阶实对称矩阵 $A$ 的全部特征值按大小顺序排列为 $\lambda_{1}\geq \lambda_{2}\geq \cdots \geq \lambda_{n}$，证明 Rayleigh 商极值定理："
            "\n"
            r"$$\max_{x\in\mathbb{R}^{n},\,x\neq 0}\frac{x^{T}Ax}{x^{T}x}=\lambda_{1}, \qquad \min_{x\in\mathbb{R}^{n},\,x\neq 0}\frac{x^{T}Ax}{x^{T}x}=\lambda_{n}.$$"
        ),
        "secondary": (
            r"**解答.** **方法一（正交对角化）：** 取正交阵 $T$ 使 $A=T^{T}\operatorname{diag}\{\lambda_{1},\dots,\lambda_{n}\}T$，令 $y=Tx$，则 $x^{T}x=y^{T}y>0$ 且"
            "\n"
            r"$$\lambda_{n}(y_{1}^{2}+\cdots+y_{n}^{2})\leq \lambda_{1}y_{1}^{2}+\cdots+\lambda_{n}y_{n}^{2}\leq \lambda_{1}(y_{1}^{2}+\cdots+y_{n}^{2}),$$"
            "\n"
            r"即 $\lambda_{n}\leq \dfrac{x^{T}Ax}{x^{T}x}\leq\lambda_{1}$，并在特征向量处分别取等号。\n\n"
            r"**方法二（半正定法）：** $\lambda_{1}E-A$ 与 $A-\lambda_{n}E$ 皆为以 $0$ 为特征值的半正定矩阵，故对任意 $x\neq 0$ 有 $\lambda_{n}\leq\dfrac{x^{T}Ax}{x^{T}x}\leq\lambda_{1}$，且取对应特征向量即达极值。 $\square$"
            "\n\n"
            r"注. 即在单位球面 $x^{T}x=1$ 上，实对称二次型 $x^{T}Ax$ 的最大、最小值分别为最大与最小特征值。"
        ),
    },
    "AA-K-0202": {
        "secondary": (
            r"**解答.** 因 $A$ 正定，$|A|>0$，原不等式等价于 $|E+A^{-1}B|\geq 1+|A^{-1}B|$。"
            r"分解 $A^{-1}=CC^{T}$（$C$ 可逆），则 $A^{-1}B=CC^{T}BCC^{-1}\sim C^{T}BC\simeq B$。"
            r"由于 $C^{T}BC$ 半正定，其特征值 $\lambda_{i}\geq 0\;(i=1,\dots,n)$，也是 $A^{-1}B$ 的特征值。于是"
            "\n"
            r"$$|E+A^{-1}B|=\prod_{i=1}^{n}(1+\lambda_{i})\geq 1+\prod_{i=1}^{n}\lambda_{i}=1+|A^{-1}B|.$$"
            "\n"
            r"当 $n=1$ 时等号恒成立；当 $n\geq 2$ 时，由 $\prod_{i=1}^{n}(1+\lambda_{i})=1+\sum_{i=1}^{n}\lambda_{i}+\cdots+\prod_{i=1}^{n}\lambda_{i}$ 且各 $\lambda_{i}\geq 0$ 可知，等号成立当且仅当 $\lambda_{1}=\lambda_{2}=\cdots=\lambda_{n}=0$，即 $C^{T}BC=O$，从而 $B=O$。 $\square$"
            "\n\n"
            r"**推广**：若 $A,B$ 皆半正定（取 $tE+A$ 取极限 $t\to 0^{+}$），亦有 $|A+B|\geq |A|+|B|$。"
        ),
    },
    "AA-K-0203": {
        "primary": r"已知 $A$ 是 $n$ 阶正定矩阵，$B$ 是 $n$ 阶半正定矩阵，则 $|A+B|\geq |A|$，并且仅当 $B=O$ 时等号成立。",
    },
    "AA-K-0206": {
        "primary": r"已知 $A$ 是一个 $n$ 阶正定矩阵，$B$ 是一个 $n$ 阶实对称矩阵，则存在可逆实矩阵 $P$ 使得 $P^{T}AP=E$ 且 $P^{T}BP$ 为对角矩阵（同时合同对角化）。",
    },
    "AA-K-0210": {
        "secondary": (
            r"**解答.** $(1)$ 因 $A$ 正定，故 $A\simeq E$，存在实可逆阵 $C_{1}$ 使 $A=C_{1}^{T}EC_{1}=C_{1}^{T}C_{1}$。\n"
            r"$(2)$ 因 $A$ 正定，存在正交阵 $T$ 使 $A=T^{T}\operatorname{diag}\{\lambda_{1},\lambda_{2},\dots ,\lambda_{n}\}T$（$\lambda_{i}>0$），取对称正定阵"
            "\n"
            r"$$C_{2}=T^{T}\operatorname{diag}\{\sqrt{\lambda_{1}},\sqrt{\lambda_{2}},\dots ,\sqrt{\lambda_{n}}\}T,$$"
            "\n"
            r"即有 $C_{2}^{2}=A$。\n"
            r"$(3)$ 取 $C=C_{2}$ 即为正定平方根。下证唯一性：设另有正定阵 $D$ 使 $D^{2}=A$，记 $A$ 的互异特征值为 $\lambda_{1},\dots,\lambda_{s}$（重数 $r_{1},\dots,r_{s}$），则 $C,D$ 皆有特征值 $\sqrt{\lambda_{1}},\dots,\sqrt{\lambda_{s}}$（同重数）。"
            r"于是存在正交阵 $T_{1},T_{2}$ 使 $T_{1}^{T}CT_{1}=T_{2}^{T}DT_{2}=\operatorname{diag}\{\sqrt{\lambda_{1}}E_{r_{1}},\dots,\sqrt{\lambda_{s}}E_{r_{s}}\}=\Lambda$。"
            r"由 $C^{2}=D^{2}$ 得 $T_{1}\Lambda^{2}T_{1}^{T}=T_{2}\Lambda^{2}T_{2}^{T}$，即 $T_{2}^{T}T_{1}$ 与 $\Lambda^{2}=\operatorname{diag}\{\lambda_{1}E_{r_{1}},\dots,\lambda_{s}E_{r_{s}}\}$ 可交换。"
            r"由定理 $4.2.1(2)$，$T_{2}^{T}T_{1}=\operatorname{diag}\{B_{1},\dots,B_{s}\}$ 为分块对角阵，故 $T_{2}^{T}T_{1}$ 亦与 $\Lambda$ 可交换，从而 $C=T_{1}\Lambda T_{1}^{T}=T_{2}\Lambda T_{2}^{T}=D$。 $\square$"
        ),
    },
    "AA-P-0331": {
        "primary": (
            r"已知二次型"
            "\n"
            r"$$f(x_{1},x_{2},x_{3},x_{4})=(x_{1},x_{2},x_{3},x_{4})\begin{pmatrix} 1 & 2 & 3 & -4 \\ 3 & 2 & 1 & 4 \\ -4 & 3 & -7 & 2 \\ 0 & -6 & 8 & 4 \end{pmatrix}\begin{pmatrix} x_{1} \\ x_{2} \\ x_{3} \\ x_{4} \end{pmatrix},$$"
            "\n"
            r"写出二次型 $f(x_{1},x_{2},x_{3},x_{4})$ 的矩阵。"
        ),
        "secondary": (
            r"**答案与解答.** 对二次型矩阵 $B$ 取对称化 $A=\frac{1}{2}(B+B^{T})$ 即得二次型矩阵："
            "\n"
            r"$$A=\begin{pmatrix} 1 & \frac{5}{2} & -\frac{1}{2} & -2 \\ \frac{5}{2} & 2 & 2 & -1 \\ -\frac{1}{2} & 2 & -7 & 5 \\ -2 & -1 & 5 & 4 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0334": {
        "secondary": r"**解答.** 设 $\lambda_{1},\lambda_{2},\dots ,\lambda_{n}$ 是实对称矩阵 $A$ 的全部实特征值，取 $M=\max\{|\lambda_{1}|,|\lambda_{2}|,\dots ,|\lambda_{n}|\}$。当 $t>M$ 时，$tE+A$ 的特征值 $t+\lambda_{i}>0\;(i=1,\dots,n)$，且 $tE+A$ 仍为实对称矩阵，故 $tE+A$ 为正定矩阵。 $\square$",
    },
    "AA-P-0340": {
        "primary": (
            r"已知 $a_{1},a_{2},\dots ,a_{n}$ 是两两互异的正数，证明 Hilbert 型矩阵"
            "\n"
            r"$$A=\left(\frac{1}{a_{i}+a_{j}}\right)_{n\times n}$$"
            "\n"
            r"是正定矩阵。"
        ),
        "secondary": (
            r"**解答.** 根据 Cauchy 行列式公式（例题 $2.6.13$），矩阵 $A$ 的 $k$ 阶顺序主子式为"
            "\n"
            r"$$H_{k}=\frac{\prod_{1\leq i<j\leq k}(a_{i}-a_{j})^{2}}{\prod_{i,j=1}^{k}(a_{i}+a_{j})}>0,\quad k=1,2,\dots ,n.$$"
            "\n"
            r"又 $A$ 显然实对称，故 $A$ 为正定矩阵。 $\square$"
            "\n\n"
            r"**特例**：经典 Hilbert 矩阵 $A=\left(\dfrac{1}{i+j}\right)_{n\times n}$ 是正定矩阵。"
        ),
    },
    "AA-P-0341": {
        "primary": r"已知 $A$ 是 $n$ 阶正定矩阵，$\alpha$ 是 $n$ 维实列向量，证明：$0\leq \alpha^{T}(A+\alpha\alpha^{T})^{-1}\alpha <1$。",
    },
    "AA-P-0342": {
        "secondary": (
            r"**解答.** 由打洞原理可知"
            "\n"
            r"$$B\simeq\begin{pmatrix} A-\frac{1}{d}\alpha\alpha^{T} & 0 \\ 0^{T} & d \end{pmatrix}.$$"
            "\n"
            r"由于方程组 $Ax=\alpha$ 无解，由例题 $3.3.7$（Farkas / Fredholm 择一性）知存在 $x_{0}\in\mathbb{R}^{n}$ 使得 $x_{0}^{T}A=0,\; x_{0}^{T}\alpha=1$，于是 $Ax_{0}=0,\; \alpha^{T}x_{0}=1$，因此"
            "\n"
            r"$$x_{0}^{T}\left(A-\frac{1}{d}\alpha\alpha^{T}\right)x_{0}=x_{0}^{T}Ax_{0}-\frac{1}{d}(\alpha^{T}x_{0})^{2}=-\frac{1}{d}<0.$$"
            "\n"
            r"这说明 $A-\frac{1}{d}\alpha\alpha^{T}$ 的负惯性指数大于 $0$，进而 $B$ 的负惯性指数大于 $0$；另一方面由 $d>0$ 知 $B$ 的正惯性指数也大于 $0$。故 $B$ 为不定矩阵，既不半正定也不半负定。 $\square$"
        ),
    },
    "AA-P-0346": {
        "primary": (
            r"证明：对任意复矩阵 $A$，恒有 $r(A\bar{A}^{T})=r(\bar{A}^{T}A)=r(A)$，但不一定有 $r(A^{T}A)=r(A)$。"
        ),
        "secondary": (
            r"**提示.** 对 $x\in\mathbb{C}^{n}$，$\bar{A}^{T}Ax=0 \iff \bar{x}^{T}\bar{A}^{T}Ax=(Ax)^{H}(Ax)=0 \iff Ax=0$，故 $r(\bar{A}^{T}A)=r(A)$（取共轭转置即得 $r(A\bar{A}^{T})=r(A)$）。"
            r"而对于复矩阵 $A=\begin{pmatrix} 1 & i \end{pmatrix}$，$r(A)=1$，但 $A^{T}A=\begin{pmatrix} 1 & i \\ i & -1 \end{pmatrix},\; AA^{T}=(0)$，故 $r(AA^{T})=0\neq 1$（再如 $A=\begin{pmatrix} 1 \\ i \end{pmatrix}$ 有 $A^{T}A=O$ 即 $r(A^{T}A)=0\neq r(A)$）。 $\square$"
        ),
    },
    "AA-P-0347": {
        "primary": r"设 $a_{1},a_{2},\dots ,a_{n}$ 是实数，证明：$n$ 元二次型 $f(x)=(x_{1}+a_{1}x_{2})^{2}+(x_{2}+a_{2}x_{3})^{2}+\cdots +(x_{n-1}+a_{n-1}x_{n})^{2}+(x_{n}+a_{n}x_{1})^{2}$ 为正定二次型的充要条件是 $a_{1}a_{2}\cdots a_{n}\neq (-1)^{n}$。",
        "secondary": r"**提示.** 记系数矩阵 $A$（每行依次对应 $(1,a_{1},0,\dots),\dots,(a_{n},0,\dots,1)$），由命题 $5.3.1$ 知 $f(x)=x^{T}(A^{T}A)x$ 正定 $\iff A$ 可逆 $\iff |A|=1+(-1)^{n-1}a_{1}a_{2}\cdots a_{n}\neq 0 \iff a_{1}a_{2}\cdots a_{n}\neq (-1)^{n}$。 $\square$",
    },
    "AA-P-0349": {
        "secondary": (
            r"**提示.** 由打洞原理（$B$ 正定可逆）作合同变换："
            "\n"
            r"$$A\simeq\begin{pmatrix} B & O \\ O & -kE_{m}-C^{T}B^{-1}C \end{pmatrix}.$$"
            "\n"
            r"因 $B$ 正定、$C^{T}B^{-1}C$ 半正定且 $k>0$，故 $-kE_{m}-C^{T}B^{-1}C$ 为 $m$ 阶负定矩阵，结合惯性定理即得正、负惯性指数分别为 $n,\; m$。 $\square$"
        ),
    },
    "AA-P-0351": {
        "secondary": (
            r"**解答.** 注意到"
            "\n"
            r"$$(E-A^{T})(E-A)+(E-A^{T}A)=2E-(A+A^{T}),$$"
            "\n"
            r"其中 $(E-A^{T})(E-A)=(E-A)^{T}(E-A)$ 为半正定矩阵，已知 $E-A^{T}A$ 亦为半正定矩阵，两半正定矩阵之和仍半正定，故 $2E-(A+A^{T})$ 为半正定矩阵，两边乘以 $\frac{1}{2}$ 即得 $E-\frac{1}{2}(A^{T}+A)$ 为半正定矩阵。 $\square$"
        ),
    },
    "AA-P-0376": {
        "secondary": (
            r"**解答.** 必要性显然。充分性用数学归纳法：设对 $n-1$ 阶成立，取 $A$ 的一个实特征值 $\lambda$ 及单位实特征向量 $\alpha_{1}$，扩为标准正交基作正交阵 $T=(\alpha_{1},\dots,\alpha_{n})$，则"
            "\n"
            r"$$T^{T}AT=\begin{pmatrix} \lambda & \alpha^{T} \\ 0 & A_{n-1} \end{pmatrix},\qquad T^{T}A^{T}T=\begin{pmatrix} \lambda & 0^{T} \\ \alpha & A_{n-1}^{T} \end{pmatrix}.$$"
            "\n"
            r"于是 $AA^{T}=A^{T}A$ 等价于"
            "\n"
            r"$$\begin{pmatrix} \lambda^{2}+\alpha^{T}\alpha & \alpha^{T}A_{n-1}^{T} \\ A_{n-1}\alpha & A_{n-1}A_{n-1}^{T} \end{pmatrix}=\begin{pmatrix} \lambda^{2} & \lambda\alpha^{T} \\ \lambda\alpha & \alpha\alpha^{T}+A_{n-1}^{T}A_{n-1} \end{pmatrix}.$$"
            "\n"
            r"比较 $(1,1)$ 块得 $\alpha^{T}\alpha=0 \implies \alpha=0$（实向量），进而 $A_{n-1}A_{n-1}^{T}=A_{n-1}^{T}A_{n-1}$。又 $A_{n-1}$ 特征值皆实，由归纳假设 $A_{n-1}$ 实对称，故 $T^{T}AT$ 对称，从而 $A$ 对称。 $\square$"
        ),
    },
    "AA-P-0377": {
        "secondary": (
            r"**解答.** $(1)$ 若 $A$ 可逆，左乘 $A^{-1}$ 即得 $A^{T}=A$；若 $A$ 不可逆，则 $0$ 是 $A$ 的实特征值，按例 $5.5.13$ 构造正交阵 $T$ 使 $T^{T}AT=\begin{pmatrix} 0 & \alpha^{T} \\ 0 & A_{n-1} \end{pmatrix}$，由 $AA^{T}=A^{2}$ 得"
            "\n"
            r"$$\begin{pmatrix} \alpha^{T}\alpha & \alpha^{T}A_{n-1}^{T} \\ A_{n-1}\alpha & A_{n-1}A_{n-1}^{T} \end{pmatrix}=\begin{pmatrix} 0 & \alpha^{T}A_{n-1} \\ 0 & A_{n-1}^{2} \end{pmatrix},$$"
            "\n"
            r"故 $\alpha=0$ 且 $A_{n-1}A_{n-1}^{T}=A_{n-1}^{2}$，由归纳法即得 $A$ 对称。\n"
            r"$(2)$ 对 $A^{T}A=A^{2}$ 两边取转置得 $B B^{T}=B^{2}$（$B=A^{T}$），由 $(1)$ 即得 $A$ 对称。\n"
            r"$(3)$ 同法（或利用迹公式：$\operatorname{tr}[(A-A^{T})^{T}(A-A^{T})]=\operatorname{tr}(A^{T}A-A^{2}-(A^{T})^{2}+AA^{T})=0$ 对 $(1),(2)$ 秒证；而反称情形亦可用 $\operatorname{tr}[(A+A^{T})^{T}(A+A^{T})]=0$ 秒证！）。 $\square$"
        ),
    },
    "AA-P-0378": {
        "primary": r"证明：$n$ 阶实矩阵 $A$ 正交相似于一个实上三角形矩阵的充要条件是 $A$ 的特征值都是实数（实 Schur 分解定理）。",
        "secondary": (
            r"**解答.** 必要性显然（相似矩阵特征多项式相同）。充分性对阶数 $n$ 归纳：取实特征值 $\lambda_{1}$ 及单位实特征向量 $\eta_{1}$，扩为标准正交基作 $T_{1}$，则 $T_{1}^{T}AT_{1}=\begin{pmatrix} \lambda_{1} & \alpha^{T} \\ 0 & A_{n-1} \end{pmatrix}$。"
            r"因 $A_{n-1}$ 特征值亦全为实数，由归纳假设存在正交阵 $T_{2}$ 使 $T_{2}^{T}A_{n-1}T_{2}$ 为上三角阵。令 $T=T_{1}\operatorname{diag}(1,T_{2})$，则"
            "\n"
            r"$$T^{T}AT=\begin{pmatrix} \lambda_{1} & \alpha^{T}T_{2} \\ 0 & T_{2}^{T}A_{n-1}T_{2} \end{pmatrix}$$"
            "\n"
            r"即为实上三角形矩阵。 $\square$"
        ),
    },
    "AA-P-0379": {
        "secondary": (
            r"**解答.** 对 $n$ 用数学归纳法。任取 $A$ 的复特征值 $\lambda_{1}$ 及单位复特征向量 $\eta_{1}$，用 Gram-Schmidt 将其扩为 $\mathbb{C}^{n}$ 的标准正交基作酉矩阵 $U_{1}=(\eta_{1},\dots,\eta_{n})$，则 $U_{1}^{H}AU_{1}=\begin{pmatrix} \lambda_{1} & \alpha^{H} \\ 0 & A_{n-1} \end{pmatrix}$。"
            r"由归纳假设存在 $n-1$ 阶酉矩阵 $U_{2}$ 使 $U_{2}^{H}A_{n-1}U_{2}$ 为上三角阵，令 $U=U_{1}\operatorname{diag}(1,U_{2})$，则"
            "\n"
            r"$$U^{H}AU=\begin{pmatrix} \lambda_{1} & \alpha^{H}U_{2} \\ 0 & U_{2}^{H}A_{n-1}U_{2} \end{pmatrix}$$"
            "\n"
            r"为上三角形矩阵（$U$ 为酉矩阵，满足 $U^{H}U=E$）。 $\square$"
        ),
    },
    "AA-P-0382": {
        "secondary": (
            r"**解答.** 设 $A=\begin{pmatrix} a_{11} & a_{12} \\ a_{21} & a_{22} \end{pmatrix}$ 为二阶正交阵，由 $A^{-1}=A^{T}$ 得"
            "\n"
            r"$$\frac{1}{|A|}\begin{pmatrix} a_{22} & -a_{12} \\ -a_{21} & a_{11} \end{pmatrix}=\begin{pmatrix} a_{11} & a_{21} \\ a_{12} & a_{22} \end{pmatrix}.$$"
            "\n"
            r"因 $|A|=\pm 1$：\n"
            r"① $|A|=1$ 时，$a_{22}=a_{11},\; a_{21}=-a_{12}$ 且 $a_{11}^{2}+a_{21}^{2}=1$，设 $a_{11}=\cos\theta,\; a_{21}=\sin\theta\;(\theta\in[0,2\pi))$，得旋转阵 $\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$；\n"
            r"② $|A|=-1$ 时，$a_{22}=-a_{11},\; a_{21}=a_{12}$ 且 $a_{11}^{2}+a_{21}^{2}=1$，同理得反射阵 $\begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-P-0385": {
        "secondary": (
            r"**解答.** $(1)$ 先设 $a\neq 0$，由打洞原理（对 $2\times 2$ 分块用 Schur 补）："
            "\n"
            r"$$\begin{aligned} |A| &= \begin{vmatrix} 0 & a \\ -a & 0 \end{vmatrix}\cdot\left|\begin{pmatrix} 0 & f \\ -f & 0 \end{pmatrix}-\begin{pmatrix} -b & -h \\ -c & g \end{pmatrix}\begin{pmatrix} 0 & a \\ -a & 0 \end{pmatrix}^{-1}\begin{pmatrix} b & c \\ h & -g \end{pmatrix}\right| \\ &= \left|\begin{pmatrix} 0 & af \\ -af & 0 \end{pmatrix}+\begin{pmatrix} b & h \\ c & -g \end{pmatrix}\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}\begin{pmatrix} b & c \\ h & -g \end{pmatrix}\right| \\ &= \begin{vmatrix} 0 & af+bg+ch \\ -(af+bg+ch) & 0 \end{vmatrix}=(af+bg+ch)^{2}. \end{aligned}$$"
            "\n"
            r"由多项式连续性，当 $a=0$ 时上式依然成立。\n\n"
            r"$(2)$ $(\lambda E+A)x=0$ 有非零实解 $\iff |\lambda E+A|=0 \iff -\lambda$ 是实反称矩阵 $A$ 的实特征值。"
            r"因实反称矩阵的实特征值只能是 $0$，故充要条件为 $\lambda=0$ 且 $|A|=0$，即 $\lambda=af+bg+ch=0$。 $\square$"
        ),
    },
    "AA-P-0390": {
        "primary": r"设 $f(x)=x^{T}Ax$ 是一个秩为 $n$ 的 $n$ 元实二次型，证明存在 $\mathbb{R}^{n}$ 的一个 $\frac{1}{2}(n-|s|)$ 维子空间 $V_{1}$（其中 $s$ 为符号差），使得对任意 $x\in V_{1}$ 有 $f(x)=0$。",
        "secondary": (
            r"**解答.** 设非退化线性变换 $x=Cy$ 将 $f$ 化为规范形 $y_{1}^{2}+\cdots+y_{p}^{2}-y_{p+1}^{2}-\cdots-y_{n}^{2}$（正、负惯性指数 $p,\; q=n-p$）。"
            r"不妨设 $p\leq n-p$，则 $\frac{1}{2}(n-|s|)=\frac{1}{2}(n-(n-2p))=p$。在 $y$-坐标下取 $y_{i}=\varepsilon_{i}+\varepsilon_{p+i}\;(i=1,\dots,p)$，则 $y_{1},\dots,y_{p}$ 线性无关，于是 $Cy_{1},\dots,Cy_{p}$ 张成 $p$ 维子空间 $V_{1}$。"
            r"又因 $(Cy_{i})^{T}A(Cy_{j})=y_{i}^{T}\operatorname{diag}(E_{p},-E_{n-p})y_{j}=0\;(\forall i,j=1,\dots,p)$，故对任意 $x=\sum_{i=1}^{p}k_{i}Cy_{i}\in V_{1}$ 均有 $f(x)=0$。 $\square$"
        ),
    },
    "AA-P-0397": {
        "secondary": (
            r"**解答.** 记循环置换阵 $A=E_{12}+E_{23}+\cdots+E_{n-1,n}+E_{n1}$，则 $f(x)=x^{T}Bx$，其中"
            "\n"
            r"$$B=\begin{pmatrix} 0 & \frac{1}{2} & 0 & \cdots & 0 & \frac{1}{2} \\ \frac{1}{2} & 0 & \frac{1}{2} & \cdots & 0 & 0 \\ 0 & \frac{1}{2} & 0 & \ddots & \vdots & \vdots \\ \vdots & \vdots & \ddots & \ddots & \frac{1}{2} & 0 \\ 0 & 0 & \cdots & \frac{1}{2} & 0 & \frac{1}{2} \\ \frac{1}{2} & 0 & \cdots & 0 & \frac{1}{2} & 0 \end{pmatrix}=\frac{A+A^{n-1}}{2}.$$"
            "\n"
            r"因 $A$ 的特征值为 $1,\omega,\omega^{2},\dots,\omega^{n-1}\;(\omega=e^{i\frac{2\pi}{n}})$，且 $A^{n-1}=A^{-1}$，故 $B=\frac{1}{2}(A+A^{-1})$ 的特征值为 $1,\; \cos\frac{2\pi}{n},\; \cos\frac{4\pi}{n},\dots,\; \cos\frac{2(n-1)\pi}{n}$。"
            r"注意到 $\eta_{1}=\frac{1}{\sqrt{n}}(1,1,\dots,1)^{T}$ 是 $B$ 属于特征值 $1$ 的单位特征向量，将 $\eta_{1}$ 扩为标准正交基构成正交阵 $T=(\eta_{1},\dots,\eta_{n})$ 使 $B=T\operatorname{diag}\{1,\cos\frac{2\pi}{n},\dots,\cos\frac{2(n-1)\pi}{n}\}T^{T}$。"
            r"令 $y=T^{T}x$，由 $\sum x_{i}=0$ 得 $y_{1}=\eta_{1}^{T}x=0$，而 $\sum_{i=2}^{n}y_{i}^{2}=x^{T}x=1$，于是"
            "\n"
            r"$$f(x)=\sum_{k=2}^{n} y_{k}^{2}\cos\frac{2(k-1)\pi}{n}\leq \left(\sum_{k=2}^{n}y_{k}^{2}\right)\cos\frac{2\pi}{n}=\cos\frac{2\pi}{n}. \quad \square$$"
        ),
    },
    "AA-P-0398": {
        "secondary": (
            r"**解答.** $(1)$ 配方得 $f(x)=\frac{1}{2}\bigl[x_{1}^{2}+(x_{2}-x_{1})^{2}+\cdots+(x_{n}-x_{n-1})^{2}+x_{n}^{2}\bigr]\geq 0$，仅当 $x_{1}=x_{2}=\cdots=x_{n}=0$ 时取 $0$，故 $f$ 正定。\n"
            r"$(2)$ 当 $x_{n}=1$ 时，由 Cauchy-Schwarz 不等式："
            "\n"
            r"$$f(x_{1},\dots,x_{n-1},1)\geq \frac{1}{2}\left\{\frac{[x_{1}+(x_{2}-x_{1})+\cdots+(1-x_{n-1})]^{2}}{n}+1\right\}=\frac{1}{2}\left(\frac{1}{n}+1\right)=\frac{n+1}{2n},$$"
            "\n"
            r"当且仅当 $x_{i}=\dfrac{i}{n}\;(1\leq i\leq n-1)$ 时取等号，故最小值为 $\dfrac{n+1}{2n}$。 $\square$"
        ),
    },
    "AA-P-0425": {
        "secondary": (
            r"**解答.** 两边同除以 $\sqrt[n]{|A|}>0$，原不等式等价于 $\sqrt[n]{|E+A^{-1}B|}\geq 1+\sqrt[n]{|A^{-1}B|}$。"
            r"设 $A^{-1}B$ 的正特征值为 $\lambda_{1},\dots,\lambda_{n}>0$，即证 $\prod_{i=1}^{n}(1+\lambda_{i})^{\frac{1}{n}}\geq 1+\left(\prod_{i=1}^{n}\lambda_{i}\right)^{\frac{1}{n}}$。"
            r"因为直接算有导数验证：注意 $\varphi(t)=\ln(1+e^{t})$ 是**凸**函数（$\varphi''(t)=\frac{e^{t}}{(1+e^{t})^{2}}>0$），令 $\lambda_{i}=e^{t_{i}}$，由 Jensen 不等式即得"
            "\n"
            r"$$\frac{1}{n}\sum_{i=1}^{n}\ln(1+e^{t_{i}})\geq \ln\left(1+\exp\left(\frac{1}{n}\sum_{i=1}^{n}t_{i}\right)\right)=\ln\left(1+\sqrt[n]{\lambda_{1}\cdots\lambda_{n}}\right)$$"
            "\n"
            r"由此两边取指数即得待证不等式（亦可由算术-几何平均值不等式逐项展开：对 $k=1,\dots,n$ 均有 $C_{n}^{k}\left(\prod_{i=1}^{n}\lambda_{i}\right)^{k/n}\leq \sum_{1\leq i_{1}<\cdots<i_{k}\leq n}\lambda_{i_{1}}\cdots\lambda_{i_{k}}$，求和即得 $\bigl(1+(\prod_{i=1}^{n}\lambda_{i})^{1/n}\bigr)^{n}\leq \prod_{i=1}^{n}(1+\lambda_{i})$）。 $\square$"
        ),
    },
    "AA-P-0430": {
        "primary": (
            r"设 $A,B$ 为 $n$ 阶正定矩阵，证明：\n"
            r"(1) $\frac{1}{2}(A+B)-2(A^{-1}+B^{-1})^{-1}$ 为半正定矩阵；\n"
            r"(2) 若 $A-B$ 为正定矩阵，则 $B^{-1}-A^{-1}$ 也为正定矩阵，反之亦然；\n"
            r"(3) 若 $A^{2}-B^{2}$ 为正定矩阵，则 $A-B$ 为正定矩阵，反之不一定成立。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 由命题 $5.11.4$，存在可逆实阵 $P$ 使 $P^{T}AP=E,\; P^{T}BP=\operatorname{diag}\{a_{1},\dots,a_{n}\}\;(a_{i}>0)$。"
            r"于是 $P^{-1}(A^{-1}+B^{-1})(P^{T})^{-1}=\operatorname{diag}\left\{\frac{a_{1}+1}{a_{1}},\dots,\frac{a_{n}+1}{a_{n}}\right\}$，两边取逆得 $P^{T}(A^{-1}+B^{-1})^{-1}P=\operatorname{diag}\left\{\frac{a_{1}}{1+a_{1}},\dots,\frac{a_{n}}{1+a_{n}}\right\}$，从而"
            "\n"
            r"$$\frac{1}{2}P^{T}(A+B)P-2P^{T}(A^{-1}+B^{-1})^{-1}P=\operatorname{diag}\left\{\frac{(1-a_{1})^{2}}{2(1+a_{1})},\dots,\frac{(1-a_{n})^{2}}{2(1+a_{n})}\right\},$$"
            "\n"
            r"各对角元均非负，故原矩阵半正定。\n\n"
            r"$(2)$ $A-B$ 正定 $\iff 1-a_{i}>0\;(0<a_{i}<1) \iff \frac{1}{a_{i}}-1>0 \iff P^{-1}(B^{-1}-A^{-1})(P^{-1})^{T}$ 正定 $\iff B^{-1}-A^{-1}$ 正定。\n\n"
            r"$(3)$ 注意 $(A+B)(A-B)=A^{2}-B^{2}+(BA-AB)$。左侧取 $A+B=TT^{T}$ 相似于对称矩阵 $T^{T}(A-B)T$（特征值全实）；右侧 $x^{T}[A^{2}-B^{2}+(BA-AB)]x=x^{T}(A^{2}-B^{2})x>0$（$BA-AB$ 反称），故实特征值全正，从而 $T^{T}(A-B)T$ 正定，即 $A-B$ 正定。"
            r"反之反例：取 $A=\begin{pmatrix} 2 & 2 \\ 2 & 9 \end{pmatrix},\; B=\begin{pmatrix} 1 & 0 \\ 0 & 4 \end{pmatrix}$，$A,B,A-B$ 皆正定，但 $A^{2}-B^{2}=\begin{pmatrix} 7 & 22 \\ 22 & 69 \end{pmatrix}$ 的行列式 $7\times 69-22^{2}=483-484=-1<0$，非正定。 $\square$"
        ),
    },
    "AA-P-0433": {
        "secondary": (
            r"**解答.** 设 $r(A)=r$，因 $A$ 半正定，存在实可逆阵 $C$ 使 $A=C\begin{pmatrix} E_{r} & O \\ O & O \end{pmatrix}C^{T}$，于是"
            "\n"
            r"$$AB=C\begin{pmatrix} E_{r} & O \\ O & O \end{pmatrix}C^{T}BC\cdot C^{-1}\sim\begin{pmatrix} E_{r} & O \\ O & O \end{pmatrix}\begin{pmatrix} B_{1} & B_{2} \\ B_{3} & B_{4} \end{pmatrix}=\begin{pmatrix} B_{1} & B_{2} \\ O & O \end{pmatrix},$$"
            "\n"
            r"其中 $C^{T}BC$ 半正定故 $B_{1}$ 半正定，且由半正定阵分块方程性质 $B_{1}X=B_{2}$ 有解（设解为 $X_{0}$）。作相似变换"
            "\n"
            r"$$\begin{pmatrix} E & -X_{0} \\ O & E \end{pmatrix}^{-1}\begin{pmatrix} B_{1} & B_{2} \\ O & O \end{pmatrix}\begin{pmatrix} E & -X_{0} \\ O & E \end{pmatrix}=\begin{pmatrix} B_{1} & O \\ O & O \end{pmatrix}.$$"
            "\n"
            r"因实对称半正定矩阵 $B_{1}$ 必可对角化，故 $\begin{pmatrix} B_{1} & O \\ O & O \end{pmatrix}$ 可对角化，从而 $AB$ 亦可对角化。 $\square$"
        ),
    },
    "AA-P-0451": {
        "secondary": (
            r"**解答.** 因 $A^{T}A=B^{T}B$ 为同一半正定阵，设其特征值为 $\lambda_{1}^{2},\dots,\lambda_{r}^{2},0,\dots,0\;(\lambda_{i}>0)$，则由奇异值分解（例题 $5.13.7$）存在正交矩阵 $Q$ 及 $P,\widetilde{P}$ 使得"
            "\n"
            r"$$PAQ=\widetilde{P}BQ=\operatorname{diag}\{\lambda_{1},\lambda_{2},\dots ,\lambda_{r},0,\dots ,0\}.$$"
            "\n"
            r"右乘 $Q^{-1}$ 得 $PA=\widetilde{P}B$，取 $T=\widetilde{P}^{-1}P$ 即为正交矩阵且 $B=TA$。 $\square$"
        ),
    },

    # ======================== Chapter 6: 线性空间 ========================
    "AA-K-0092": {
        "secondary": (
            r"对数域 $P$ 上的 $n$ 维线性空间 $V$，取定基 $\alpha_{1},\dots,\alpha_{n}$，则向量 $\alpha=\sum_{i=1}^{n}k_{i}\alpha_{i}$ 与坐标列向量 $x=(k_{1},\dots,k_{n})^{T}$ 一一对应，定义 $\sigma(\alpha)=x$ 即给出 $V\to P^{n}$ 的线性同构。"
        ),
    },
    "AA-K-0098": {
        "primary": r"若 $V_{1},V_{2}$ 是线性空间 $V$ 的子空间，则 $V_{1}+V_{2}$ 与 $V_{1}\cap V_{2}$ 也都是 $V$ 的线性子空间；而并集 $V_{1}\cup V_{2}$ 是子空间当且仅当 $V_{1}\subseteq V_{2}$ 或 $V_{2}\subseteq V_{1}$（详见 Grassmann 维数公式）。",
    },
    "AA-K-0101": {
        "primary": (
            r"设 $V_{1},V_{2},\dots,V_{s}$ 是线性空间 $V$ 的线性子空间，若和 $V_{1}+\cdots+V_{s}$ 中每个向量的分解式唯一，则称该和为直和，记为 $V_{1}\oplus\cdots\oplus V_{s}$。通常证明直和有三种等价判别法（零向量分解唯一、交为零子空间、维数之和等于和空间维数）。"
        ),
    },
    "AA-K-0103": {
        "secondary": (
            r"**解答.** 由 $(f_{1}(x),f_{2}(x))=1$ 知存在 $u(x),v(x)\in P[x]$ 使 $u(x)f_{1}(x)+v(x)f_{2}(x)=1$，代入 $A$ 得 $u(A)f_{1}(A)+v(A)f_{2}(A)=E$。从而 $\forall\alpha\in V$，"
            "\n"
            r"$$\alpha=u(A)f_{1}(A)\alpha+v(A)f_{2}(A)\alpha. \tag{3.10}$$"
            "\n"
            r"令 $\alpha_{1}=u(A)f_{1}(A)\alpha,\; \alpha_{2}=v(A)f_{2}(A)\alpha$，因 $f(A)\alpha=0$，有 $f_{2}(A)\alpha_{1}=u(A)f(A)\alpha=0\implies\alpha_{1}\in V_{2}$，同理 $\alpha_{2}\in V_{1}$，故 $V=V_{1}+V_{2}$。"
            r"若 $\alpha\in V_{1}\cap V_{2}$，则 $f_{1}(A)\alpha=f_{2}(A)\alpha=0$，代入 $(3.10)$ 立得 $\alpha=0$，即 $V_{1}\cap V_{2}=\{0\}$。故 $V=V_{1}\oplus V_{2}$。 $\square$"
        ),
    },
    "AA-P-0215": {
        "secondary": (
            r"**解答.** 显然 $\beta_{1},\beta_{2},\beta_{3}$ 可由 $\alpha_{1},\alpha_{2},\alpha_{3}$ 线性表出，过渡矩阵为 $A=\begin{pmatrix} 0 & 1 & 1 \\ 1 & 0 & 1 \\ 1 & 1 & 0 \end{pmatrix}$。"
            r"直接计算有 $|A|=2\neq 0$，所以 $A$ 可逆，说明 $\alpha_{1},\alpha_{2},\alpha_{3}$ 也可由 $\beta_{1},\beta_{2},\beta_{3}$ 线性表出，于是两组向量等价。 $\square$"
            "\n\n"
            r"注. 还可具体求出"
            "\n"
            r"$$A^{-1}=\begin{pmatrix} -\frac{1}{2} & \frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & -\frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & \frac{1}{2} & -\frac{1}{2} \end{pmatrix},$$"
            "\n"
            r"从而 $\alpha_{1}=\frac{1}{2}(-\beta_{1}+\beta_{2}+\beta_{3}),\; \alpha_{2}=\frac{1}{2}(\beta_{1}-\beta_{2}+\beta_{3}),\; \alpha_{3}=\frac{1}{2}(\beta_{1}+\beta_{2}-\beta_{3})$。"
        ),
    },
    "AA-P-0219": {
        "secondary": (
            r"**解答.** 取标准基 $\varepsilon_{1},\varepsilon_{2},\varepsilon_{3},\varepsilon_{4}$，则 $(\alpha_{1},\dots,\alpha_{4})=(\varepsilon_{1},\dots,\varepsilon_{4})A$，$(\beta_{1},\dots,\beta_{4})=(\varepsilon_{1},\dots,\varepsilon_{4})B$，其中"
            "\n"
            r"$$A=\begin{pmatrix} 1 & 1 & 1 & 1 \\ 1 & 1 & -1 & -1 \\ 1 & -1 & 1 & -1 \\ 1 & -1 & -1 & 1 \end{pmatrix},\qquad B=\begin{pmatrix} 1 & 2 & 1 & 0 \\ 1 & 1 & 1 & 1 \\ 0 & 3 & 0 & -1 \\ 1 & 1 & 0 & -1 \end{pmatrix}.$$"
            "\n"
            r"于是所求过渡矩阵为（注意 $A^{T}A=4E_{4}\implies A^{-1}=\frac{1}{4}A$）："
            "\n"
            r"$$A^{-1}B=\frac{1}{4}\begin{pmatrix} 1 & 1 & 1 & 1 \\ 1 & 1 & -1 & -1 \\ 1 & -1 & 1 & -1 \\ 1 & -1 & -1 & 1 \end{pmatrix}\begin{pmatrix} 1 & 2 & 1 & 0 \\ 1 & 1 & 1 & 1 \\ 0 & 3 & 0 & -1 \\ 1 & 1 & 0 & -1 \end{pmatrix}=\frac{1}{4}\begin{pmatrix} 3 & 7 & 2 & -1 \\ 1 & -1 & 2 & 3 \\ -1 & 3 & 0 & -1 \\ 1 & -1 & 0 & -1 \end{pmatrix}.$$"
            "\n"
            r"向量 $\xi=(1,0,0,-1)^{T}$ 在基 $\alpha_{1},\dots,\alpha_{4}$ 下的坐标为"
            "\n"
            r"$$A^{-1}\xi=\frac{1}{4}\begin{pmatrix} 1 & 1 & 1 & 1 \\ 1 & 1 & -1 & -1 \\ 1 & -1 & 1 & -1 \\ 1 & -1 & -1 & 1 \end{pmatrix}\begin{pmatrix} 1 \\ 0 \\ 0 \\ -1 \end{pmatrix}=\begin{pmatrix} 0 \\ \frac{1}{2} \\ \frac{1}{2} \\ 0 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0220": {
        "secondary": (
            r"**解答.** $(1)$ 设 $\sum_{i=1}^{n}k_{i}f_{i}(x)=0$。依次令 $x=a_{i}\;(i=1,\dots,n)$，因 $f_{j}(a_{i})=0\;(j\neq i)$ 且 $f_{i}(a_{i})\neq 0$，得 $k_{i}=0$，故 $f_{1},\dots,f_{n}$ 线性无关，在 $n$ 维空间 $P[x]_{n}$ 中构成一组基。\n\n"
            r"$(2)$ 令 $\omega=e^{i\frac{2\pi}{n}}$（一般域中取 $n$ 次本原单位根），排 $a_{k}=\omega^{k}\;(k=1,\dots,n)$，则"
            "\n"
            r"$$f_{i}(x)=\frac{x^{n}-1}{x-\omega^{i}}=\frac{x^{n}-(\omega^{i})^{n}}{x-\omega^{i}}=x^{n-1}+\omega^{i}x^{n-2}+\cdots+(\omega^{i})^{n-2}x+(\omega^{i})^{n-1}.$$"
            "\n"
            r"因此由基 $1,x,\dots,x^{n-1}$ 到基 $f_{1},f_{2},\dots,f_{n}$ 的过渡矩阵为"
            "\n"
            r"$$A=\begin{pmatrix} \omega^{n-1} & (\omega^{2})^{n-1} & \cdots & (\omega^{n})^{n-1} \\ \omega^{n-2} & (\omega^{2})^{n-2} & \cdots & (\omega^{n})^{n-2} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & 1 & \cdots & 1 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0233": {
        "secondary": (
            r"**解答.** 注意 $\operatorname{Ker}(B)\subseteq \operatorname{Ker}(AB)$，设 $\alpha_{1},\dots,\alpha_{r}$ 为 $\operatorname{Ker}(B)$ 的基，扩为 $\operatorname{Ker}(AB)$ 的基 $\alpha_{1},\dots,\alpha_{r},\alpha_{r+1},\dots,\alpha_{t}$。考虑向量组 $B\alpha_{r+1},\dots,B\alpha_{t}$：由于 $AB\alpha_{k}=0\;(k=r+1,\dots,t)$，故 $B\alpha_{k}\in\operatorname{Ker}(A)$；且若 $\sum_{k=r+1}^{t}c_{k}B\alpha_{k}=0$，则 $\sum_{k=r+1}^{t}c_{k}\alpha_{k}\in\operatorname{Ker}(B)=L(\alpha_{1},\dots,\alpha_{r})$，由基的线性无关性即得 $c_{r+1}=\cdots=c_{t}=0$。"
            r"因此 $B\alpha_{r+1},\dots,B\alpha_{t}$ 线性无关且均在 $\operatorname{Ker}(A)\cap\operatorname{Im}(B)$ 中，故它构成 $\operatorname{Ker}(A)\cap\operatorname{Im}(B)$ 的一组基（对任意 $B\beta\in\operatorname{Ker}(A)\cap\operatorname{Im}(B)$ 有 $\beta\in\operatorname{Ker}(AB)$，表出后 $B\alpha_{1}=\cdots=B\alpha_{r}=0$ 消去前 $r$ 项）。"
            r"从而 $\dim(\operatorname{Ker}(A)\cap\operatorname{Im}(B))=t-r=\dim\operatorname{Ker}(AB)-\dim\operatorname{Ker}(B)$，故 $\dim\operatorname{Ker}(AB)=\dim\operatorname{Ker}(A)+\dim\operatorname{Ker}(B) \iff \dim(\operatorname{Ker}(A)\cap\operatorname{Im}(B))=\dim\operatorname{Ker}(A) \iff \operatorname{Ker}(A)\subseteq\operatorname{Im}(B)$。 $\square$"
            "\n\n"
            r"**特例**：若 $A$ 为 $m\times n$ 矩阵，$B$ 为 $n\times s$ 矩阵，则所有满足 $ABx=0$ 的 $Bx$ 构成子空间 $\operatorname{Ker}(A)\cap\operatorname{Im}(B)$，其维数为 $t-r=\dim\operatorname{Ker}(AB)-\dim\operatorname{Ker}(B)=(s-r(AB))-(s-r(B))=r(B)-r(AB)$。"
        ),
    },
    "AA-P-0239": {
        "secondary": (
            r"**解答.** $(1)$ $CC^{T}=\begin{pmatrix} AA^{T} & AB^{T} \\ BA^{T} & BB^{T} \end{pmatrix}=\begin{pmatrix} AA^{T} & O \\ O & BB^{T} \end{pmatrix}$，由实矩阵性质 $r(CC^{T})=r(AA^{T})+r(BB^{T})=m+s$，故 $r(C)=m+s$。\n"
            r"$(2)$ 显然 $\operatorname{Ker} C\subseteq\operatorname{Ker} A$ 且 $\operatorname{Im} B^{T}\subseteq\operatorname{Ker} A$（因 $AB^{T}=O$）。若 $\eta\in\operatorname{Ker} C\cap\operatorname{Im} B^{T}$，则 $\eta=B^{T}\delta$ 且 $B\eta=0 \implies BB^{T}\delta=0$，因 $BB^{T}$ 可逆故 $\delta=0 \implies \eta=0$。"
            r"于是 $W=\operatorname{Ker} C\oplus\operatorname{Im} B^{T}\subseteq\operatorname{Ker} A$；又 $\dim W=(n-m-s)+s=n-m=\dim\operatorname{Ker} A$，故 $\operatorname{Ker} C\oplus\operatorname{Im} B^{T}=\operatorname{Ker} A$。 $\square$"
        ),
    },
    "AA-P-0245": {
        "secondary": (
            r"**解答.** 当 $\dim(V_{1})=r\geq\frac{n}{2}$（即 $n-r\leq r$）时，取 $V_{1}$ 的一组基 $\alpha_{1},\dots,\alpha_{r}$ 扩为 $V$ 的基 $\alpha_{1},\dots,\alpha_{n}$，令"
            "\n"
            r"$$W_{1}=L(\alpha_{r+1},\alpha_{r+2},\dots,\alpha_{n}),\qquad W_{2}=L(\alpha_{r+1}+\alpha_{1},\alpha_{r+2}+\alpha_{2},\dots,\alpha_{n}+\alpha_{n-r}).$$"
            "\n"
            r"因过渡矩阵 $A=\begin{pmatrix} E_{r} & \binom{E_{n-r}}{O} \\ O & E_{n-r} \end{pmatrix}$ 可逆（上三角且对角元全 $1$），故 $V=V_{1}\oplus W_{1}=V_{1}\oplus W_{2}$。"
            r"又若 $\alpha\in W_{1}\cap W_{2}$，则 $\sum_{i=1}^{n-r}k_{i}\alpha_{r+i}=\sum_{i=1}^{n-r}l_{i}(\alpha_{r+i}+\alpha_{i})$，由 $\alpha_{1},\dots,\alpha_{n-r},\alpha_{r+1},\dots,\alpha_{n}$ 线性无关知 $l_{i}=0\;(1\leq i\leq n-r)$，从而 $\alpha=0$，即 $W_{1}\cap W_{2}=\{0\}$。"
            "\n\n"
            r"当 $\dim(V_{1})<\frac{n}{2}$ 时不成立：若存在这样的补空间 $W_{1},W_{2}$，则 $\dim W_{1}=\dim W_{2}>\frac{n}{2}$，由维数公式 $\dim(W_{1}\cap W_{2})=\dim W_{1}+\dim W_{2}-\dim(W_{1}+W_{2})>\frac{n}{2}+\frac{n}{2}-n=0$，矛盾！ $\square$"
        ),
    },
})
AA_ENTRY_FIXES.update({
    # ======================== Chapter 6: 线性空间与线性变换补充 ========================
    "AA-K-0193": {
        "primary": r"设 $A$ 是数域 $K$ 上的一个 $n$ 阶矩阵，则 $A$ 可对角化的充要条件是 $A$ 有 $n$ 个线性无关的特征向量。",
        "secondary": (
            r"**解答.** 由于 $A$ 可对角化，存在数域 $K$ 上的可逆矩阵 $P=(\alpha_{1},\alpha_{2},\dots,\alpha_{n})$ 使得"
            "\n"
            r"$$P^{-1}AP=\operatorname{diag}\{\lambda_{1},\lambda_{2},\dots,\lambda_{n}\} \Longleftrightarrow AP=P\operatorname{diag}\{\lambda_{1},\lambda_{2},\dots,\lambda_{n}\}$$"
            "\n"
            r"$$\Longleftrightarrow (A\alpha_{1},A\alpha_{2},\dots,A\alpha_{n})=(\lambda_{1}\alpha_{1},\lambda_{2}\alpha_{2},\dots,\lambda_{n}\alpha_{n}) \Longleftrightarrow A\alpha_{i}=\lambda_{i}\alpha_{i}\;(i=1,2,\dots,n).$$"
            "\n"
            r"因此 $P$ 的第 $i$ 列 $\alpha_{i}$ 即为 $A$ 的属于特征值 $\lambda_{i}$ 的特征向量；又 $P$ 可逆等价于 $\alpha_{1},\alpha_{2},\dots,\alpha_{n}$ 线性无关，故 $A$ 可对角化当且仅当 $A$ 存在 $n$ 个线性无关的特征向量。 $\square$"
        ),
    },
    "AA-K-0195": {
        "primary": r"数域 $K$ 上的 $n$ 阶矩阵 $A$ 可对角化的充要条件是 $A$ 的复特征值都属于 $K$，且 $A$ 在复数域上可对角化（等价于 $A$ 的最小多项式在 $K[x]$ 上可分解为互异一次因式的乘积）。",
    },
    "AA-K-0196": {
        "primary": r"借助后文第 $6.5$ 节与第 $6.8$ 节关于最小多项式与线性空间分解的知识，可得以下利用零化多项式与最小多项式判别矩阵可对角化的结论。",
    },
    "AA-K-0198": {
        "primary": r"由于最小多项式整除任意一个零化多项式，所以若矩阵 $A$ 存在一个在数域 $K$ 上可以分解成互素一次因式乘积的零化多项式，则 $A$ 在数域 $K$ 上必可对角化。",
        "secondary": (
            r"注. 矩阵的相似不随数域的扩大而改变，但是矩阵的可对角化与数域有关。"
            r"例如一个实矩阵 $A$ 的最小多项式为 $x^{3}-1$，它在实数域上不能分解成互素一次因式的乘积，但是在复数域上可以，这说明 $A$ 在实数域上不能对角化，但是在复数域上可以。"
        ),
    },
    "AA-K-0200": {
        "primary": (
            r"设 $A_{1},A_{2},\dots,A_{m}$ 为 $n$ 阶方阵，满足 $A_{1}+A_{2}+\cdots+A_{m}=E_{n}$，则以下三个条件等价："
            "\n"
            r"(1) $A_{1},A_{2},\dots,A_{m}$ 都是幂等矩阵；"
            "\n"
            r"(2) $r(A_{1})+r(A_{2})+\cdots+r(A_{m})=n$；"
            "\n"
            r"(3) $A_{i}A_{j}=O\;(i\neq j,\; 1\leq i,j\leq m)$。"
        ),
        "secondary": (
            r"**解答.** $(1)\Rightarrow(2)$：利用幂等矩阵的秩等于迹 $r(A_{i})=\operatorname{tr}(A_{i})$，有"
            "\n"
            r"$$r(A_{1})+r(A_{2})+\cdots+r(A_{m})=\operatorname{tr}(A_{1})+\operatorname{tr}(A_{2})+\cdots+\operatorname{tr}(A_{m})=\operatorname{tr}(A_{1}+A_{2}+\cdots+A_{m})=\operatorname{tr}(E_{n})=n.$$"
            "\n\n"
            r"$(2)\Rightarrow(3)$：考虑 $mn\times mn$ 准对角矩阵的分块初等变换（将第 $2,\dots,m$ 行加到第 $1$ 行，再将第 $2,\dots,m$ 列加到第 $1$ 列，进而利用 $(1,1)$ 块 $E_{n}$ 消去第 $1$ 行与第 $1$ 列其余块）："
            "\n"
            r"$$\begin{pmatrix} A_{1} & O & O & \cdots & O \\ O & A_{2} & O & \cdots & O \\ O & O & A_{3} & \cdots & O \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ O & O & O & \cdots & A_{m} \end{pmatrix}\to\begin{pmatrix} A_{1} & A_{2} & A_{3} & \cdots & A_{m} \\ O & A_{2} & O & \cdots & O \\ O & O & A_{3} & \cdots & O \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ O & O & O & \cdots & A_{m} \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} E_{n} & A_{2} & A_{3} & \cdots & A_{m} \\ A_{2} & A_{2} & O & \cdots & O \\ A_{3} & O & A_{3} & \cdots & O \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ A_{m} & O & O & \cdots & A_{m} \end{pmatrix}\to\begin{pmatrix} E_{n} & O & O & \cdots & O \\ A_{2} & A_{2}-A_{2}^{2} & -A_{2}A_{3} & \cdots & -A_{2}A_{m} \\ A_{3} & -A_{3}A_{2} & A_{3}-A_{3}^{2} & \cdots & -A_{3}A_{m} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ A_{m} & -A_{m}A_{2} & -A_{m}A_{3} & \cdots & A_{m}-A_{m}^{2} \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} E_{n} & O & O & \cdots & O \\ O & A_{2}-A_{2}^{2} & -A_{2}A_{3} & \cdots & -A_{2}A_{m} \\ O & -A_{3}A_{2} & A_{3}-A_{3}^{2} & \cdots & -A_{3}A_{m} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ O & -A_{m}A_{2} & -A_{m}A_{3} & \cdots & A_{m}-A_{m}^{2} \end{pmatrix}.$$"
            "\n"
            r"由于初等变换保持秩不变，且 $r(A_{1})+r(A_{2})+\cdots+r(A_{m})=n=r(E_{n})$，故右下角分块矩阵为零矩阵："
            "\n"
            r"$$\begin{pmatrix} A_{2}-A_{2}^{2} & -A_{2}A_{3} & \cdots & -A_{2}A_{m} \\ -A_{3}A_{2} & A_{3}-A_{3}^{2} & \cdots & -A_{3}A_{m} \\ \vdots & \vdots & \ddots & \vdots \\ -A_{m}A_{2} & -A_{m}A_{3} & \cdots & A_{m}-A_{m}^{2} \end{pmatrix}=O.$$"
            "\n"
            r"从而对任意 $i,j\in\{2,\dots,m\}$，当 $i=j$ 时 $A_{i}^{2}=A_{i}$，当 $i\neq j$ 时 $A_{i}A_{j}=O$。"
            r"再由 $A_{1}+A_{2}+\cdots+A_{m}=E_{n}$ 两端右乘 $A_{i}\;(i=2,\dots,m)$ 得 $A_{1}A_{i}+A_{i}^{2}=A_{i}$，即 $A_{1}A_{i}=O$；同理左乘得 $A_{i}A_{1}=O$，故对一切 $i\neq j$ 均有 $A_{i}A_{j}=O$。"
            "\n\n"
            r"$(3)\Rightarrow(1)$：对 $A_{1}+A_{2}+\cdots+A_{m}=E_{n}$ 两端右乘 $A_{i}\;(i=1,2,\dots,m)$，结合 $A_{j}A_{i}=O\;(j\neq i)$ 即得 $A_{i}^{2}=A_{i}$，故 $A_{1},\dots,A_{m}$ 皆为幂等矩阵。 $\square$"
        ),
    },
    "AA-K-0208": {
        "primary": r"本节主要讨论矩阵方程 $AX-XB=O$ 的解的结构与维数；特别地，当 $A,B$ 均为 $n$ 阶方阵且解 $X$ 可逆时，该方程即化为 $X^{-1}AX=B$，从而与矩阵相似问题直接相通。",
    },
    "AA-K-0214": {
        "primary": r"设 $\sigma$ 是数域 $P$ 上线性空间 $U\to W$ 的一个线性映射，用 $\operatorname{Im}\sigma$ 与 $\operatorname{Ker}\sigma$ 分别表示 $\sigma$ 的值域与核。$\operatorname{Im}\sigma$ 与 $\operatorname{Ker}\sigma$ 分别是 $W$ 与 $U$ 的线性子空间，它们满足著名的维数公式。",
    },
    "AA-K-0222": {
        "secondary": (
            r"**解答.** $(1)$ 设 $A=(a_{ij})_{n\times n},\; C=(c_{ij})_{n\times n}$，注意到"
            "\n"
            r"$$A\otimes B=\begin{pmatrix} a_{11}B & a_{12}B & \cdots & a_{1n}B \\ a_{21}B & a_{22}B & \cdots & a_{2n}B \\ \vdots & \vdots & \ddots & \vdots \\ a_{n1}B & a_{n2}B & \cdots & a_{nn}B \end{pmatrix},\qquad C\otimes D=\begin{pmatrix} c_{11}D & c_{12}D & \cdots & c_{1n}D \\ c_{21}D & c_{22}D & \cdots & c_{2n}D \\ \vdots & \vdots & \ddots & \vdots \\ c_{n1}D & c_{n2}D & \cdots & c_{nn}D \end{pmatrix},$$"
            "\n"
            r"按分块矩阵乘法计算得"
            "\n"
            r"$$(A\otimes B)(C\otimes D)=\begin{pmatrix} \sum_{k=1}^{n}a_{1k}c_{k1}BD & \sum_{k=1}^{n}a_{1k}c_{k2}BD & \cdots & \sum_{k=1}^{n}a_{1k}c_{kn}BD \\ \sum_{k=1}^{n}a_{2k}c_{k1}BD & \sum_{k=1}^{n}a_{2k}c_{k2}BD & \cdots & \sum_{k=1}^{n}a_{2k}c_{kn}BD \\ \vdots & \vdots & \ddots & \vdots \\ \sum_{k=1}^{n}a_{nk}c_{k1}BD & \sum_{k=1}^{n}a_{nk}c_{k2}BD & \cdots & \sum_{k=1}^{n}a_{nk}c_{kn}BD \end{pmatrix}=(AC)\otimes(BD).$$"
            "\n"
            r"$(2)$ 由 $(1)$ 可知 $(A\otimes B)(A^{-1}\otimes B^{-1})=E_{n}\otimes E_{m}=E_{nm}$。"
            "\n"
            r"$(3)$ 由 $(1)$ 可知 $|A\otimes B|=|(AE_{n})\otimes(E_{m}B)|=|A\otimes E_{m}|\cdot|E_{n}\otimes B|=|A|^{m}|B|^{n}$（其中 $|A\otimes E_{m}|=|A|^{m}$ 可参见例题 $2.7.3$）。"
            "\n"
            r"$(4)$ 对角（上三角）矩阵按定义展开即得，结论显然。 $\square$"
        ),
    },
    "AA-K-0230": {
        "primary": (
            r"$k$ 阶若尔当块"
            "\n"
            r"$$J_{k}(a)=\begin{pmatrix} a & 1 & 0 & \cdots & 0 \\ 0 & a & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & a & 1 \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}_{k\times k}$$"
            "\n"
            r"的最小多项式为 $(x-a)^{k}$，即 $J_{k}(a)$ 的最小多项式与其特征多项式相同。"
        ),
        "secondary": (
            r"**解答.** 记"
            "\n"
            r"$$J_{k}(a)-aE=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 \\ 0 & 0 & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 & 1 \\ 0 & 0 & \cdots & 0 & 0 \end{pmatrix},$$"
            "\n"
            r"由上移位矩阵的性质有 $(J_{k}(a)-aE)^{k-1}=E_{1k}\neq O$ 且 $(J_{k}(a)-aE)^{k}=O$，故 $J_{k}(a)$ 的最小多项式为 $(x-a)^{k}$。 $\square$"
        ),
    },
    "AA-K-0231": {
        "primary": r"设 $A$ 是一个准对角矩阵，记为 $A=\operatorname{diag}\{A_{1},A_{2},\dots,A_{s}\}$，其中 $A_{i}$ 的最小多项式为 $m_{i}(x)\;(i=1,2,\dots,s)$，则 $A$ 的最小多项式就是 $m_{1}(x),m_{2}(x),\dots,m_{s}(x)$ 的首一最小公倍式 $[m_{1}(x),m_{2}(x),\dots,m_{s}(x)]$。",
    },
    "AA-K-0238": {
        "primary": r"设 $\mathcal{A},\mathcal{B}$ 是线性空间 $V$ 上的两个线性变换，满足 $\mathcal{A}\mathcal{B}=\mathcal{B}\mathcal{A}$，则 $\mathcal{A}$ 的任意特征子空间（以及核 $\operatorname{Ker}\mathcal{A}$、值域 $\operatorname{Im}\mathcal{A}$）都是 $\mathcal{B}$ 的不变子空间。",
    },
    "AA-K-0241": {
        "primary": r"设 $A,B$ 是复数域上的两个 $n$ 阶矩阵，其中 $A$ 是一个幂零矩阵，且 $AB=BA$，则 $A,B$ 可同时上三角化（其中 $A$ 化为严格上三角形矩阵），且 $|A+B|=|B|$，$AB$ 仍为幂零矩阵。",
    },
    "AA-K-0242": {
        "primary": (
            r"已知 $\mathcal{A}$ 是数域 $P$ 上 $n$ 维线性空间 $V$ 上的线性变换，若 $\mathcal{A}$ 在 $V$ 的一组基"
            "\n"
            r"$$\alpha_{11},\dots,\alpha_{1r_{1}},\alpha_{21},\dots,\alpha_{2r_{2}},\dots,\alpha_{s1},\dots,\alpha_{sr_{s}}$$"
            "\n"
            r"下的矩阵 $A$ 为准对角矩阵"
            "\n"
            r"$$A=\operatorname{diag}\{A_{1},A_{2},\dots,A_{s}\}=\begin{pmatrix} A_{1} & & & \\ & A_{2} & & \\ & & \ddots & \\ & & & A_{s} \end{pmatrix},$$"
            "\n"
            r"其中 $A_{i}$ 是 $r_{i}$ 阶矩阵 $(i=1,2,\dots,s)$。令 $W_{i}=L(\alpha_{i1},\alpha_{i2},\dots,\alpha_{ir_{i}})\;(i=1,2,\dots,s)$，则 $V=W_{1}\oplus W_{2}\oplus\cdots\oplus W_{s}$，且每个 $W_{i}$ 都是 $\mathcal{A}$ 的不变子空间。"
        ),
        "secondary": (
            r"$$\begin{cases} \mathcal{A}(\alpha_{11},\alpha_{12},\dots,\alpha_{1r_{1}})=(\alpha_{11},\alpha_{12},\dots,\alpha_{1r_{1}})A_{1}, \\ \mathcal{A}(\alpha_{21},\alpha_{22},\dots,\alpha_{2r_{2}})=(\alpha_{21},\alpha_{22},\dots,\alpha_{2r_{2}})A_{2}, \\ \vdots \\ \mathcal{A}(\alpha_{s1},\alpha_{s2},\dots,\alpha_{sr_{s}})=(\alpha_{s1},\alpha_{s2},\dots,\alpha_{sr_{s}})A_{s}. \end{cases}$$"
            "\n"
            r"因此 $W_{1},W_{2},\dots,W_{s}$ 都是 $\mathcal{A}$ 的非平凡不变子空间，且 $A_{i}$ 是限制变换 $\mathcal{A}|_{W_{i}}$ 在 $W_{i}$ 的基 $\alpha_{i1},\alpha_{i2},\dots,\alpha_{ir_{i}}$ 下的矩阵 $(i=1,2,\dots,s)$。"
            "\n\n"
            r"反之，如果 $V$ 能分解成 $\mathcal{A}$ 的不变子空间的直和 $V=W_{1}\oplus W_{2}\oplus\cdots\oplus W_{s}$，那么在每个 $W_{i}$ 内取一组基 $\alpha_{i1},\alpha_{i2},\dots,\alpha_{ir_{i}}$，合并后构成 $V$ 的一组基。由于 $\mathcal{A}(\alpha_{i1},\dots,\alpha_{ir_{i}})=(\alpha_{i1},\dots,\alpha_{ir_{i}})A_{i}$，因此 $\mathcal{A}$ 在该基下的矩阵 $A$ 即为准对角矩阵 $\operatorname{diag}\{A_{1},A_{2},\dots,A_{s}\}$。"
            "\n\n"
            r"综上，线性变换在某组基下的矩阵可化为准对角形，等价于全空间可分解为相应的 $\mathcal{A}$-不变子空间的直和。"
        ),
    },
    "AA-K-0248": {
        "primary": r"如果有限维线性空间 $V$ 满足 $V=V_{1}\oplus V_{2}\oplus\cdots\oplus V_{s}=W_{1}\oplus W_{2}\oplus\cdots\oplus W_{s}$，且对每个 $i=1,2,\dots,s$ 均有 $V_{i}\subseteq W_{i}$，则必有 $V_{i}=W_{i}\;(i=1,2,\dots,s)$。",
    },
    "AA-K-0255": {
        "primary": (
            r"设 $V$ 是数域 $P$ 上的线性空间，$\mathcal{A}$ 是空间 $V$ 上的线性变换。$f(x),f_{1}(x),\dots,f_{s}(x)\in P[x]$，且 $f(x)=f_{1}(x)f_{2}(x)\cdots f_{s}(x)$ 是 $\mathcal{A}$ 的零化多项式，$f_{1}(x),\dots,f_{s}(x)$ 两两互素。记"
            "\n"
            r"$$F_{i}(x)=\frac{f(x)}{f_{i}(x)}\qquad (i=1,2,\dots,s),$$"
            "\n"
            r"则对任意 $i=1,2,\dots,s$，均有"
            "\n"
            r"$$\operatorname{Ker} f_{i}(\mathcal{A})=\operatorname{Im} F_{i}(\mathcal{A}).$$"
        ),
        "secondary": (
            r"**解答.** 对任意 $i=1,2,\dots,s$，有 $f(x)=f_{i}(x)F_{i}(x)$ 且 $(f_{i}(x),F_{i}(x))=1$，所以存在 $u(x),v(x)\in P[x]$ 使得 $1=u(x)f_{i}(x)+v(x)F_{i}(x)$。代入 $\mathcal{A}$ 有"
            "\n"
            r"$$\mathcal{E}=u(\mathcal{A})f_{i}(\mathcal{A})+v(\mathcal{A})F_{i}(\mathcal{A}),$$"
            "\n"
            r"从而对任意 $\alpha\in V$，有"
            "\n"
            r"$$\alpha=u(\mathcal{A})f_{i}(\mathcal{A})\alpha+v(\mathcal{A})F_{i}(\mathcal{A})\alpha. \tag{6.8}$$"
            "\n"
            r"若 $\alpha\in\operatorname{Ker} f_{i}(\mathcal{A})$，则 $f_{i}(\mathcal{A})\alpha=0$，代入 $(6.8)$ 式得 $\alpha=F_{i}(\mathcal{A})(v(\mathcal{A})\alpha)\in\operatorname{Im} F_{i}(\mathcal{A})$，即 $\operatorname{Ker} f_{i}(\mathcal{A})\subseteq\operatorname{Im} F_{i}(\mathcal{A})$。"
            "\n\n"
            r"反之，若 $\alpha\in\operatorname{Im} F_{i}(\mathcal{A})$，则存在 $\beta\in V$ 使 $\alpha=F_{i}(\mathcal{A})\beta$，从而 $f_{i}(\mathcal{A})\alpha=f_{i}(\mathcal{A})F_{i}(\mathcal{A})\beta=f(\mathcal{A})\beta=0$，故 $\alpha\in\operatorname{Ker} f_{i}(\mathcal{A})$，即 $\operatorname{Im} F_{i}(\mathcal{A})\subseteq\operatorname{Ker} f_{i}(\mathcal{A})$。"
            "\n\n"
            r"综上，$\operatorname{Ker} f_{i}(\mathcal{A})=\operatorname{Im} F_{i}(\mathcal{A})$。 $\square$"
        ),
    },
    "AA-K-0257": {
        "secondary": (
            r"**解答.** 由于 $f(x)=x(a_{n}x^{n-1}+\cdots+a_{2}x+a_{1})=xg(x)$，其中 $g(x)=a_{n}x^{n-1}+\cdots+a_{2}x+a_{1}$ 满足 $g(0)=a_{1}\neq 0$，所以 $(x,g(x))=1$。于是"
            "\n"
            r"$$V=\operatorname{Ker}\mathcal{A}\oplus\operatorname{Ker} g(\mathcal{A}),$$"
            "\n"
            r"而 $\operatorname{Ker} g(\mathcal{A})=\operatorname{Im}\mathcal{A}=\mathcal{A}V$，故 $V=\operatorname{Ker}\mathcal{A}\oplus\mathcal{A}V$。 $\square$"
        ),
    },
    "AA-P-0416": {
        "secondary": (
            r"**解答.** 由于 $A$ 是 $n$ 阶幂等矩阵，所以 $r(A)+r(E-A)=n$，结合 $A=A_{1}+A_{2}$ 作分块初等变换："
            "\n"
            r"$$\begin{pmatrix} E-A & O & O \\ O & A_{1} & O \\ O & O & A_{2} \end{pmatrix}=\begin{pmatrix} E-A_{1}-A_{2} & O & O \\ O & A_{1} & O \\ O & O & A_{2} \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} E-A_{2} & A_{1} & O \\ A_{1} & A_{1} & O \\ O & O & A_{2} \end{pmatrix}\to\begin{pmatrix} E & A_{1} & A_{2} \\ A_{1} & A_{1} & O \\ A_{2} & O & A_{2} \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} E & O & O \\ A_{1} & A_{1}-A_{1}^{2} & -A_{1}A_{2} \\ A_{2} & -A_{2}A_{1} & A_{2}-A_{2}^{2} \end{pmatrix}\to\begin{pmatrix} E & O & O \\ O & A_{1}-A_{1}^{2} & -A_{1}A_{2} \\ O & -A_{2}A_{1} & A_{2}-A_{2}^{2} \end{pmatrix}.$$"
            "\n"
            r"从而"
            "\n"
            r"$$r(E-A)+r(A_{1})+r(A_{2})=r(E-A)+r(A)=n=r(E)+r\begin{pmatrix} A_{1}-A_{1}^{2} & -A_{1}A_{2} \\ -A_{2}A_{1} & A_{2}-A_{2}^{2} \end{pmatrix}.$$"
            "\n"
            r"于是 $r\begin{pmatrix} A_{1}-A_{1}^{2} & -A_{1}A_{2} \\ -A_{2}A_{1} & A_{2}-A_{2}^{2} \end{pmatrix}=0$，即 $A_{1}^{2}=A_{1},\; A_{2}^{2}=A_{2}$ 且 $A_{1}A_{2}=A_{2}A_{1}=O$。 $\square$"
            "\n\n"
            r"注. 一般地，设 $A$ 是复数域上的 $n$ 阶幂等矩阵，且 $A=A_{1}+A_{2}+\cdots+A_{k}\;(k\geq 2)$，又有 $r(A)=r(A_{1})+r(A_{2})+\cdots+r(A_{k})$，则 $A_{i}^{2}=A_{i},\; A_{i}A_{j}=O\;(i\neq j)$。"
        ),
    },
    "AA-P-0442": {
        "secondary": (
            r"**解答.** 设 $V$ 是数域 $P$ 上所有 $m\times n$ 矩阵构成的线性空间，定义 $V$ 上的线性变换 $\mathcal{A}$ 为 $\mathcal{A}(X)=AX-XB\;(X\in V)$。"
            r"由于 $A,B$ 无公共的特征值，齐次矩阵方程 $AX-XB=O$ 只有零解，即 $\mathcal{A}$ 为 $V$ 上的单射。"
            r"又因 $V$ 为有限维线性空间，从而 $\mathcal{A}$ 为 $V$ 上的满射，即 $\mathcal{A}$ 是 $V$ 上的同构映射。"
            r"于是对任意 $C\in V$，都存在唯一的 $X_{0}\in V$ 使得 $\mathcal{A}(X_{0})=C$，即矩阵方程 $AX-XB=C$ 存在唯一解。 $\square$"
        ),
    },
    "AA-P-0454": {
        "secondary": (
            r"**解答.** 设 $\lambda_{1},\lambda_{2},\dots,\lambda_{n}$ 为 $A$ 的所有实特征值，则 $\sum_{i=1}^{n}\lambda_{i}$ 与 $\sum_{1\leq i<j\leq n}\lambda_{i}\lambda_{j}$ 分别为 $A$ 的一阶主子式之和与二阶主子式之和，它们均为 $0$，于是"
            "\n"
            r"$$\sum_{i=1}^{n}\lambda_{i}^{2}=\left(\sum_{i=1}^{n}\lambda_{i}\right)^{2}-2\sum_{1\leq i<j\leq n}\lambda_{i}\lambda_{j}=0,$$"
            "\n"
            r"因此 $\lambda_{i}=0\;(i=1,2,\dots,n)$，进而 $A$ 的特征多项式为 $f(\lambda)=\lambda^{n}$，由哈密顿–凯莱定理可知 $A^{n}=O$。 $\square$"
        ),
    },
    "AA-P-0456": {
        "secondary": (
            r"**解答.** 选取 $P[x]_{n}$ 的一组适应微分运算的基："
            "\n"
            r"$$1,\; x,\; \frac{x^{2}}{2!},\; \dots,\; \frac{x^{n-1}}{(n-1)!},$$"
            "\n"
            r"由于 $\mathcal{D}(1)=0$ 且 $\mathcal{D}\left(\frac{x^{k}}{k!}\right)=\frac{x^{k-1}}{(k-1)!}\;(k=1,\dots,n-1)$，$\mathcal{D}$ 在该组基下的矩阵恰为若尔当块"
            "\n"
            r"$$J=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 \\ 0 & 0 & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 & 1 \\ 0 & 0 & \cdots & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"易见 $J$ 的特征值只有 $0$，且 $(0E-J)x=0$ 的一个基础解系为 $\eta=(1,0,\dots,0)^{T}$。因此 $\mathcal{D}$ 的特征值只有 $0$，且 $\eta$ 对应的多项式 $1$ 就是特征子空间 $V_{0}$ 的一组基（即 $V_{0}=L(1)$）。 $\square$"
            "\n\n"
            r"注. 设 $\mathcal{S}_{a}$ 是 $P[x]_{n}$ 上的平移变换，即 $\mathcal{S}_{a}f(x)=f(x+a)$。利用泰勒展开式："
            "\n"
            r"$$f(x+a)=f(x)+af'(x)+\frac{a^{2}}{2!}f''(x)+\cdots+\frac{a^{n-1}}{(n-1)!}f^{(n-1)}(x),$$"
            "\n"
            r"即"
            "\n"
            r"$$\mathcal{S}_{a}=\mathcal{E}+a\mathcal{D}+\frac{a^{2}}{2!}\mathcal{D}^{2}+\cdots+\frac{a^{n-1}}{(n-1)!}\mathcal{D}^{n-1}.$$"
            "\n"
            r"在同一组基 $1,x,\frac{x^{2}}{2!},\dots,\frac{x^{n-1}}{(n-1)!}$ 下，$\mathcal{S}_{a}$ 的矩阵为"
            "\n"
            r"$$E+aJ+\frac{a^{2}}{2!}J^{2}+\cdots+\frac{a^{n-1}}{(n-1)!}J^{n-1}=\begin{pmatrix} 1 & a & \frac{a^{2}}{2!} & \cdots & \frac{a^{n-1}}{(n-1)!} \\ 0 & 1 & a & \cdots & \frac{a^{n-2}}{(n-2)!} \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 1 & a \\ 0 & 0 & \cdots & 0 & 1 \end{pmatrix}.$$"
        ),
    },
    "AA-P-0460": {
        "secondary": r"**解答.** 首先，对任意的 $\alpha\in V$，有 $\sigma(\tau(\alpha))=\alpha$，其中 $\tau(\alpha)\in U$，因此 $\sigma$ 为满射。另外，若 $\alpha,\beta\in V$ 满足 $\tau(\alpha)=\tau(\beta)$，那么 $\alpha=\sigma(\tau(\alpha))=\sigma(\tau(\beta))=\beta$，因此 $\tau$ 为单射。 $\square$",
    },
    "AA-P-0462": {
        "secondary": (
            r"**解答.** 必要性. 若 $\operatorname{Ker}\mathcal{A}=\operatorname{Im}\mathcal{A}$，则 $\dim\operatorname{Ker}\mathcal{A}=n$，设 $\alpha_{1},\alpha_{2},\dots,\alpha_{n}$ 为 $\operatorname{Ker}\mathcal{A}$ 的一组基，那么存在 $\beta_{1},\beta_{2},\dots,\beta_{n}\in V$ 满足 $\mathcal{A}\beta_{i}=\alpha_{i}\;(i=1,2,\dots,n)$。"
            "\n"
            r"设 $k_{1}\alpha_{1}+\cdots+k_{n}\alpha_{n}+k_{n+1}\beta_{1}+\cdots+k_{2n}\beta_{n}=0$，上式两端作用 $\mathcal{A}$ 可得 $k_{n+1}\alpha_{1}+\cdots+k_{2n}\alpha_{n}=0$，由 $\alpha_{1},\dots,\alpha_{n}$ 线性无关得 $k_{n+1}=\cdots=k_{2n}=0$；再代回原式得 $k_{1}=\cdots=k_{n}=0$。"
            r"于是向量组 $\alpha_{1},\dots,\alpha_{n},\beta_{1},\dots,\beta_{n}$ 线性无关，构成 $V$ 的一组基，且"
            "\n"
            r"$$\mathcal{A}(\alpha_{1},\dots,\alpha_{n},\beta_{1},\dots,\beta_{n})=(0,\dots,0,\alpha_{1},\dots,\alpha_{n})=(\alpha_{1},\dots,\alpha_{n},\beta_{1},\dots,\beta_{n})\begin{pmatrix} O & E_{n} \\ O & O \end{pmatrix}.$$"
            "\n\n"
            r"充分性. 设 $\mathcal{A}$ 在基 $\eta_{1},\eta_{2},\dots,\eta_{2n}$ 下的矩阵为 $\begin{pmatrix} O & E_{n} \\ O & O \end{pmatrix}$，这意味着 $\mathcal{A}\eta_{i}=0,\; \mathcal{A}\eta_{n+i}=\eta_{i}\;(i=1,2,\dots,n)$，因此 $\operatorname{Im}\mathcal{A}=L(\eta_{1},\dots,\eta_{n})\subseteq\operatorname{Ker}\mathcal{A}$。"
            r"又对任意 $\alpha=\sum_{i=1}^{2n}l_{i}\eta_{i}\in\operatorname{Ker}\mathcal{A}$，有 $0=\mathcal{A}\alpha=\sum_{i=1}^{n}l_{n+i}\eta_{i}$，故 $l_{n+1}=\cdots=l_{2n}=0$，从而 $\alpha\in L(\eta_{1},\dots,\eta_{n})$，即 $\operatorname{Ker}\mathcal{A}=\operatorname{Im}\mathcal{A}$。 $\square$"
        ),
    },
    "AA-P-0464": {
        "secondary": (
            r"**解答.** 对矩阵 $A$ 进行初等行变换化为阶梯形："
            "\n"
            r"$$A=\begin{pmatrix} 1 & 2 & 3 & 4 \\ 2 & 3 & 4 & 5 \\ 3 & 4 & 5 & 6 \end{pmatrix}\to\begin{pmatrix} 1 & 2 & 3 & 4 \\ 0 & -1 & -2 & -3 \\ 0 & -2 & -4 & -6 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & -1 & -2 \\ 0 & 1 & 2 & 3 \\ 0 & 0 & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"这说明 $A$ 的前两列线性无关，故 $\beta_{1}=\varphi(\varepsilon_{1})=\eta_{1}+2\eta_{2}+3\eta_{3}$、$\beta_{2}=\varphi(\varepsilon_{2})=2\eta_{1}+3\eta_{2}+4\eta_{3}$ 构成 $\operatorname{Im}\varphi$ 的一组基；再取 $\beta_{3}=\eta_{3}$，易验证 $\beta_{1},\beta_{2},\beta_{3}$ 线性无关，构成 $W$ 的一组基。"
            "\n"
            r"由行最简形可知 $(1,-2,1,0)^{T},(2,-3,0,1)^{T}$ 为 $Ax=0$ 的基础解系，取"
            "\n"
            r"$$\alpha_{3}=\varepsilon_{1}-2\varepsilon_{2}+\varepsilon_{3},\qquad \alpha_{4}=2\varepsilon_{1}-3\varepsilon_{2}+\varepsilon_{4},$$"
            "\n"
            r"则 $\alpha_{3},\alpha_{4}$ 为 $\operatorname{Ker}\varphi$ 的一组基；再取 $\alpha_{1}=\varepsilon_{1},\; \alpha_{2}=\varepsilon_{2}$，则 $\alpha_{1},\alpha_{2},\alpha_{3},\alpha_{4}$ 构成 $V$ 的一组基，且"
            "\n"
            r"$$\varphi(\alpha_{1},\alpha_{2},\alpha_{3},\alpha_{4})=(\beta_{1},\beta_{2},0,0)=(\beta_{1},\beta_{2},\beta_{3})\begin{pmatrix} E_{2} & O \\ O & O \end{pmatrix}.$$"
            "\n"
            r"注. 记 $\varepsilon_{1},\varepsilon_{2},\varepsilon_{3},\varepsilon_{4}$ 到 $\alpha_{1},\alpha_{2},\alpha_{3},\alpha_{4}$ 的过渡矩阵为 $P$，$\eta_{1},\eta_{2},\eta_{3}$ 到 $\beta_{1},\beta_{2},\beta_{3}$ 的过渡矩阵为 $Q$，则有 $Q^{-1}AP=\begin{pmatrix} E_{2} & O \\ O & O \end{pmatrix}_{3\times 4}$。 $\square$"
        ),
    },
    "AA-P-0470": {
        "primary": (
            r"已知 $\mathcal{A}$ 是 $M_{2\times 2}(\mathbb{R})$ 上的线性变换，满足"
            "\n"
            r"$$\mathcal{A}(X)=\begin{pmatrix} 1 & 2 \\ -1 & 4 \end{pmatrix}X,\qquad X\in M_{2\times 2}(\mathbb{R}).$$"
            "\n"
            r"求 $\mathcal{A}$ 的特征值与各特征值对应的特征子空间。"
        ),
        "secondary": (
            r"**解答.** 取 $M_{2\times 2}(\mathbb{R})$ 的一组基 $E_{11},E_{12},E_{21},E_{22}$，直接计算："
            "\n"
            r"$$\mathcal{A}(E_{11})=\begin{pmatrix} 1 & 0 \\ -1 & 0 \end{pmatrix}=E_{11}-E_{21},\qquad \mathcal{A}(E_{12})=\begin{pmatrix} 0 & 1 \\ 0 & -1 \end{pmatrix}=E_{12}-E_{22},$$"
            "\n"
            r"$$\mathcal{A}(E_{21})=\begin{pmatrix} 2 & 0 \\ 4 & 0 \end{pmatrix}=2E_{11}+4E_{21},\qquad \mathcal{A}(E_{22})=\begin{pmatrix} 0 & 2 \\ 0 & 4 \end{pmatrix}=2E_{12}+4E_{22}.$$"
            "\n"
            r"于是 $\mathcal{A}$ 在基 $E_{11},E_{12},E_{21},E_{22}$ 下的矩阵为"
            "\n"
            r"$$A=\begin{pmatrix} 1 & 0 & 2 & 0 \\ 0 & 1 & 0 & 2 \\ -1 & 0 & 4 & 0 \\ 0 & -1 & 0 & 4 \end{pmatrix}=\begin{pmatrix} E_{2} & 2E_{2} \\ -E_{2} & 4E_{2} \end{pmatrix},$$"
            "\n"
            r"从而 $|\lambda E_{4}-A|=\begin{vmatrix} (\lambda-1)E_{2} & -2E_{2} \\ E_{2} & (\lambda-4)E_{2} \end{vmatrix}=(\lambda^{2}-5\lambda+6)^{2}=(\lambda-2)^{2}(\lambda-3)^{2}$，故 $\mathcal{A}$ 的特征值为 $2$（$2$ 重）与 $3$（$2$ 重）。"
            "\n\n"
            r"当 $\lambda=2$ 时，$2E_{4}-A=\begin{pmatrix} 1 & 0 & -2 & 0 \\ 0 & 1 & 0 & -2 \\ 1 & 0 & -2 & 0 \\ 0 & 1 & 0 & -2 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & -2 & 0 \\ 0 & 1 & 0 & -2 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 \end{pmatrix}$，基础解系为 $(2,0,1,0)^{T},(0,2,0,1)^{T}$，故特征子空间 $V_{2}$ 的一组基为 $\begin{pmatrix} 2 & 0 \\ 1 & 0 \end{pmatrix},\begin{pmatrix} 0 & 2 \\ 0 & 1 \end{pmatrix}$，即"
            "\n"
            r"$$V_{2}=\left\{\begin{pmatrix} 2a & 2b \\ a & b \end{pmatrix}\;\middle|\;a,b\in\mathbb{R}\right\}.$$"
            "\n"
            r"当 $\lambda=3$ 时，$3E_{4}-A=\begin{pmatrix} 2 & 0 & -2 & 0 \\ 0 & 2 & 0 & -2 \\ 1 & 0 & -1 & 0 \\ 0 & 1 & 0 & -1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & -1 & 0 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 \end{pmatrix}$，基础解系为 $(1,0,1,0)^{T},(0,1,0,1)^{T}$，故"
            "\n"
            r"$$V_{3}=\left\{\begin{pmatrix} c & d \\ c & d \end{pmatrix}\;\middle|\;c,d\in\mathbb{R}\right\}. \quad \square$$"
        ),
    },
    "AA-P-0471": {
        "secondary": (
            r"**解答.** 显然 $\mathcal{A}$ 在基 $E_{11},E_{12},E_{21},E_{22}$ 下的矩阵为"
            "\n"
            r"$$B=A\otimes E_{2}-E_{2}\otimes A^{T}=\begin{pmatrix} a & 0 & b & 0 \\ 0 & a & 0 & b \\ c & 0 & d & 0 \\ 0 & c & 0 & d \end{pmatrix}-\begin{pmatrix} a & c & 0 & 0 \\ b & d & 0 & 0 \\ 0 & 0 & a & c \\ 0 & 0 & b & d \end{pmatrix}=\begin{pmatrix} 0 & -c & b & 0 \\ -b & a-d & 0 & b \\ c & 0 & d-a & -c \\ 0 & c & -b & 0 \end{pmatrix}.$$"
            "\n"
            r"将矩阵 $B$ 的第 $1$ 行加到第 $4$ 行，第 $1$ 列加到第 $4$ 列，可得 $B$ 与 $\begin{pmatrix} C & O \\ O^{T} & 0 \end{pmatrix}$ 等价，其中"
            "\n"
            r"$$C=\begin{pmatrix} 0 & -c & b \\ -b & a-d & 0 \\ c & 0 & d-a \end{pmatrix}.$$"
            "\n"
            r"明显 $|C|=-bc(a-d)-bc(d-a)=0$，故 $r(B)=r(C)\leq 2$，于是特征值 $0$ 的几何重数 $4-r(B)\geq 2$（且 $0$ 必为 $\mathcal{A}$ 的特征值）。 $\square$"
        ),
    },
    "AA-P-0479": {
        "primary": r"已知 $V$ 是数域 $P$ 上的 $n$ 维线性空间，$\mathcal{A}$ 是 $V$ 上的线性变换。证明 $\mathcal{A}$ 的最小多项式为 $m(\lambda)=(\lambda-a)^{n}$ 的充要条件是 $V$ 中存在一组基，使得 $\mathcal{A}$ 在这组基下的矩阵为 $n$ 阶若尔当块 $J_{n}(a)$。",
        "secondary": (
            r"**解答.** 必要性. 若 $(\lambda-a)^{n}$ 是 $\mathcal{A}$ 的最小多项式，则 $(\mathcal{A}-a\mathcal{E})^{n}=\mathcal{O}$ 且 $(\mathcal{A}-a\mathcal{E})^{n-1}\neq\mathcal{O}$。"
            r"于是存在 $\xi\in V$ 使 $(\mathcal{A}-a\mathcal{E})^{n-1}\xi\neq 0$ 而 $(\mathcal{A}-a\mathcal{E})^{n}\xi=0$。"
            r"由命题 $3.1.1$（或直接递推作用 $\mathcal{A}-a\mathcal{E}$）可知 $\xi,(\mathcal{A}-a\mathcal{E})\xi,\dots,(\mathcal{A}-a\mathcal{E})^{n-1}\xi$ 线性无关，构成 $V$ 的一组基。"
            r"将基倒序排列为 $(\mathcal{A}-a\mathcal{E})^{n-1}\xi,\dots,(\mathcal{A}-a\mathcal{E})\xi,\xi$，由于 $(\mathcal{A}-a\mathcal{E})\bigl[(\mathcal{A}-a\mathcal{E})^{k}\xi\bigr]=(\mathcal{A}-a\mathcal{E})^{k+1}\xi\;(k=0,\dots,n-1)$，故 $\mathcal{A}-a\mathcal{E}$ 在该组基下的矩阵为"
            "\n"
            r"$$B=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 \\ 0 & 0 & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 & 1 \\ 0 & 0 & \cdots & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"从而 $\mathcal{A}$ 在该组基下的矩阵 $A=aE+B=J_{n}(a)$。"
            "\n\n"
            r"充分性. 若 $\mathcal{A}$ 在某组基下的矩阵为 $J_{n}(a)$，因 $J_{n}(a)$ 的最小多项式等于特征多项式 $(\lambda-a)^{n}$，故 $\mathcal{A}$ 的最小多项式亦为 $(\lambda-a)^{n}$。 $\square$"
        ),
    },
    "AA-P-0482": {
        "secondary": (
            r"**解答.** 必要性. 由 $AB=BA$ 直接得 $A^{2}B=A(AB)=A(BA)=(AB)A=(BA)A=BA^{2}$。"
            "\n\n"
            r"充分性. $A$ 的特征多项式为 $f(\lambda)=|\lambda E-A|=\lambda^{2}-\operatorname{tr}(A)\lambda+|A|$，由哈密顿–凯莱定理得 $A^{2}-\operatorname{tr}(A)A+|A|E=O$。因 $\operatorname{tr}(A)\neq 0$，故"
            "\n"
            r"$$A=\frac{1}{\operatorname{tr}(A)}\bigl(A^{2}+|A|E\bigr).$$"
            "\n"
            r"由于 $A^{2}$ 与 $|A|E$ 均与 $B$ 可交换，因此 $A$ 也与 $B$ 可交换，即 $AB=BA$。 $\square$"
        ),
    },
    "AA-P-0496": {
        "primary": (
            r"设 $V$ 是复数域上的 $n$ 维线性空间，而线性变换 $\mathcal{A}$ 在基 $\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n}$ 下的矩阵为下三角形若尔当块"
            "\n"
            r"$$J=\begin{pmatrix} \lambda & 0 & \cdots & 0 & 0 \\ 1 & \lambda & \cdots & 0 & 0 \\ \vdots & \ddots & \ddots & \vdots & \vdots \\ 0 & \cdots & 1 & \lambda & 0 \\ 0 & \cdots & 0 & 1 & \lambda \end{pmatrix}.$$"
            "\n"
            r"证明："
            "\n"
            r"(1) $V$ 中包含 $\varepsilon_{1}$ 的 $\mathcal{A}$-子空间只有 $V$ 自身；"
            "\n"
            r"(2) $V$ 中任一非零 $\mathcal{A}$-子空间都包含 $\varepsilon_{n}$；"
            "\n"
            r"(3) $V$ 不能分解成两个非平凡的 $\mathcal{A}$-子空间的直和；"
            "\n"
            r"(4) $V$ 中有且仅有 $n+1$ 个 $\mathcal{A}$-子空间，它们分别是 $\{0\},\; L(\varepsilon_{n}),\; L(\varepsilon_{n-1},\varepsilon_{n}),\; \dots,\; L(\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n})$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 设 $W$ 是包含 $\varepsilon_{1}$ 的 $\mathcal{A}$-子空间，由 $(\mathcal{A}-\lambda\mathcal{E})\varepsilon_{k}=\varepsilon_{k+1}\;(1\leq k\leq n-1)$ 递推即得 $\varepsilon_{2},\dots,\varepsilon_{n}\in W$，故 $W=V$。"
            "\n\n"
            r"$(2)$ 设 $U$ 是非零 $\mathcal{A}$-子空间，取非零向量 $\beta=k_{s}\varepsilon_{s}+\cdots+k_{n}\varepsilon_{n}\in U\;(s\leq n,\; k_{s}\neq 0)$，重复作用 $(\mathcal{A}-\lambda\mathcal{E})$ 得 $(\mathcal{A}-\lambda\mathcal{E})^{n-s}\beta=k_{s}\varepsilon_{n}\in U$，由 $k_{s}\neq 0$ 得 $\varepsilon_{n}\in U$。"
            "\n\n"
            r"$(3)$ 若 $V=U_{1}\oplus U_{2}$ 为两个非零 $\mathcal{A}$-子空间的直和，由 $(2)$ 知 $\varepsilon_{n}\in U_{1}\cap U_{2}$，与直和交为 $\{0\}$ 矛盾。"
            "\n\n"
            r"$(4)$ 显然 $\{0\},L(\varepsilon_{n}),L(\varepsilon_{n-1},\varepsilon_{n}),\dots,L(\varepsilon_{1},\dots,\varepsilon_{n})$ 是 $\mathcal{A}$ 的 $n+1$ 个不变子空间。"
            r"反之，设 $N\neq\{0\}$ 为任意 $\mathcal{A}$-子空间，在 $N$ 的一组基 $\beta_{1},\dots,\beta_{s}$ 中取含最早基向量的非零展开 $\beta_{i}=\sum_{j=t}^{n}a_{ij}\varepsilon_{j}\;(a_{it}\neq 0$ 且所有 $\beta_{r}$ 不含 $\varepsilon_{1},\dots,\varepsilon_{t-1})$。"
            r"对 $\beta_{i}$ 逐次作用 $(\mathcal{A}-\lambda\mathcal{E})$ 得 $a_{it}\varepsilon_{n}\in N \implies \varepsilon_{n}\in N$，再倒推依次得 $\varepsilon_{n-1},\dots,\varepsilon_{t}\in N$，从而 $N=L(\varepsilon_{t},\varepsilon_{t+1},\dots,\varepsilon_{n})$。 $\square$"
        ),
    },
    "AA-P-0497": {
        "secondary": (
            r"**解答.** 在例题 $6.2.3$ 中，已知 $\mathcal{D}$ 在基 $1,x,\frac{x^{2}}{2!},\dots,\frac{x^{n-1}}{(n-1)!}$ 下的矩阵为"
            "\n"
            r"$$D=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 \\ 0 & 0 & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 & 1 \\ 0 & 0 & \cdots & 0 & 0 \end{pmatrix},$$"
            "\n"
            r"由例题 $6.6.7$ 直接可得 $\mathcal{D}$ 有且仅有 $n+1$ 个不变子空间，它们分别为"
            "\n"
            r"$$\{0\},\; L(1),\; L(1,x),\; \dots,\; L\left(1,x,\frac{x^{2}}{2!},\dots,\frac{x^{n-1}}{(n-1)!}\right). \quad \square$$"
        ),
    },
    "AA-P-0499": {
        "primary": (
            r"设 $\mathcal{A}$ 是复数域 $\mathbb{C}$ 上的 $n$ 维线性空间 $V$ 上的一个线性变换 $(n\geq 3)$，且 $\mathcal{A}$ 在 $V$ 的某个基下的矩阵为"
            "\n"
            r"$$D=\begin{pmatrix} 0 & 0 & 0 & \cdots & 0 & 0 & 6 \\ 1 & 0 & 0 & \cdots & 0 & 0 & 6 \\ 0 & 1 & 0 & \cdots & 0 & 0 & -12 \\ 0 & 0 & 1 & \cdots & 0 & 0 & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots & \vdots & \vdots \\ 0 & 0 & 0 & \cdots & 1 & 0 & 0 \\ 0 & 0 & 0 & \cdots & 0 & 1 & 0 \end{pmatrix}.$$"
            "\n"
            r"求 $\mathcal{A}$ 的所有不变子空间的个数。"
        ),
        "secondary": (
            r"**解答.** 易知 $\mathcal{A}$ 的特征多项式为"
            "\n"
            r"$$f(\lambda)=\lambda^{n}+12\lambda^{2}-6\lambda-6.$$"
            "\n"
            r"取素数 $p=2$，由 Eisenstein 判别法可知 $f(\lambda)$ 在有理数域 $\mathbb{Q}$ 上不可约，而显然 $f(\lambda)\nmid f'(\lambda)$，所以在 $\mathbb{Q}[x]$ 中有 $(f(\lambda),f'(\lambda))=1$。"
            r"由于互素性不随数域扩大而改变，在复数域 $\mathbb{C}$ 上亦有 $(f(\lambda),f'(\lambda))=1$，这说明 $f(\lambda)$ 无重根，即 $\mathcal{A}$ 有 $n$ 个互异的特征值，从而 $\mathcal{A}$ 一共有 $2^{n}$ 个不变子空间。 $\square$"
        ),
    },
    "AA-P-0508": {
        "primary": (
            r"设 $\mathcal{A},\mathcal{B}$ 是 $\mathbb{C}^{n\times n}$ 上的线性变换，且 $\mathcal{A}^{2}=\mathcal{B}^{2}=\mathcal{E}$，其中 $\mathcal{E}$ 为恒等变换。证明："
            "\n"
            r"(1) 若 $n$ 为奇数，则 $\mathcal{A},\mathcal{B}$ 有公共的特征向量；"
            "\n"
            r"(2) 对任意正整数 $n$，$\mathcal{A},\mathcal{B}$ 存在 $1$ 维或 $2$ 维的公共不变子空间。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 若 $\mathcal{A}=\pm\mathcal{E}$，任取 $\mathcal{B}$ 的特征向量即为公共特征向量；同理 $\mathcal{B}=\pm\mathcal{E}$ 时亦然。"
            r"当 $\mathcal{A},\mathcal{B}\neq\pm\mathcal{E}$ 时，由 $\mathcal{A}^{2}=\mathcal{B}^{2}=\mathcal{E}$ 可知"
            "\n"
            r"$$\mathbb{C}^{n\times n}=V_{1}\oplus V_{-1}=W_{1}\oplus W_{-1},$$"
            "\n"
            r"其中 $V_{1},V_{-1}$ 与 $W_{1},W_{-1}$ 分别是 $\mathcal{A},\mathcal{B}$ 属于特征值 $1,-1$ 的特征子空间。记 $m=n^{2}=\dim\mathbb{C}^{n\times n}$，因 $n$ 为奇数故 $m$ 为奇数，且 $\dim V_{1}+\dim V_{-1}=\dim W_{1}+\dim W_{-1}=m$。"
            r"于是 $\dim V_{1}$ 与 $\dim V_{-1}$ 中至少一个 $\geq\frac{m+1}{2}$，同理 $\dim W_{1}$ 与 $\dim W_{-1}$ 中至少一个 $\geq\frac{m+1}{2}$。不妨设 $\dim V_{1},\dim W_{1}\geq\frac{m+1}{2}$，则"
            "\n"
            r"$$\dim(V_{1}\cap W_{1})=\dim V_{1}+\dim W_{1}-\dim(V_{1}+W_{1})\geq (m+1)-m>0,$$"
            "\n"
            r"任取非零向量 $\alpha\in V_{1}\cap W_{1}$，即为 $\mathcal{A},\mathcal{B}$ 的公共特征向量。"
            "\n\n"
            r"$(2)$ 考虑线性变换 $\mathcal{A}\mathcal{B}$，因 $\mathcal{A}^{2}=\mathcal{B}^{2}=\mathcal{E}$ 故 $\mathcal{A}\mathcal{B}$ 可逆。任取 $\mathcal{A}\mathcal{B}$ 的一个特征值 $\lambda\neq 0$，设 $\alpha$ 为对应特征向量，令 $W=L(\alpha,\mathcal{A}\alpha)$。"
            r"显然 $\mathcal{A}(\alpha)\in W,\; \mathcal{A}(\mathcal{A}\alpha)=\alpha\in W$，故 $W$ 是 $\mathcal{A}$-不变子空间。"
            r"又 $\mathcal{A}\mathcal{B}\alpha=\lambda\alpha$，两端左作用 $\mathcal{A}$ 得 $\mathcal{B}\alpha=\lambda\mathcal{A}\alpha\in W$；"
            r"且 $\alpha=\frac{1}{\lambda}\mathcal{A}\mathcal{B}\alpha$，左作用 $\mathcal{B}\mathcal{A}$ 得 $\mathcal{B}(\mathcal{A}\alpha)=\frac{1}{\lambda}\mathcal{B}\mathcal{A}^{2}\mathcal{B}\alpha=\frac{1}{\lambda}\mathcal{B}^{2}\alpha=\frac{1}{\lambda}\alpha\in W$，"
            r"故 $W$ 也是 $\mathcal{B}$-不变子空间，且 $\dim W=1$ 或 $2$。 $\square$"
        ),
    },
    "AA-P-0513": {
        "secondary": (
            r"**解答.** 由已知 $(A+E)(B+E)=2E$，从而 $(B+E)(A+E)=2E$，即 $BA+A+B=E$，故 $AB=BA$。"
            r"对任意 $\alpha\in V_{1}$，有 $A\alpha=0 \implies AB\alpha=BA\alpha=0$，故 $V_{1}\subseteq V$；同理 $V_{2}\subseteq V$。"
            r"对任意 $\alpha\in V$，由 $AB\alpha=BA\alpha=0$ 与 $AB+A+B=E$ 得 $\alpha=A\alpha+B\alpha$，其中 $B(A\alpha)=BA\alpha=0$（即 $A\alpha\in V_{2}$）且 $A(B\alpha)=AB\alpha=0$（即 $B\alpha\in V_{1}$），故 $V=V_{1}+V_{2}$。"
            r"最后若 $\alpha\in V_{1}\cap V_{2}$，则 $A\alpha=B\alpha=0 \implies \alpha=AB\alpha+A\alpha+B\alpha=0$，故 $V=V_{1}\oplus V_{2}$。 $\square$"
        ),
    },
    "AA-P-0525": {
        "primary": (
            r"设 $\mathcal{A}$ 是数域 $P$ 上 $n$ 维线性空间 $V$ 上的线性变换，它在 $V$ 的一组基 $\alpha_{1},\dots,\alpha_{n}$ 下的矩阵为反对角矩阵"
            "\n"
            r"$$A=\begin{pmatrix} 0 & 0 & \cdots & 0 & 1 \\ 0 & 0 & \cdots & 1 & 0 \\ \vdots & \vdots & & \vdots & \vdots \\ 0 & 1 & \cdots & 0 & 0 \\ 1 & 0 & \cdots & 0 & 0 \end{pmatrix}_{n\times n}.$$"
            "\n"
            r"问 $\mathcal{A}$ 是否可对角化？若可对角化，求一组特征基及对应的对角矩阵。"
        ),
        "secondary": (
            r"**解答.** 用 $\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n}$ 表示 $n$ 维标准单位列向量。\n\n"
            r"① 当 $n=2m$ 时，由拉普拉斯展开定理得 $|\lambda E-A|=(\lambda^{2}-1)^{m}$，故 $A$ 有两个特征值 $\pm 1$。"
            r"解 $(E-A)x=0$ 得基础解系 $\eta_{1}=\varepsilon_{1}+\varepsilon_{2m},\; \eta_{2}=\varepsilon_{2}+\varepsilon_{2m-1},\; \dots,\; \eta_{m}=\varepsilon_{m}+\varepsilon_{m+1}$；"
            r"解 $(-E-A)x=0$ 得基础解系 $\zeta_{1}=\varepsilon_{m}-\varepsilon_{m+1},\; \dots,\; \zeta_{m-1}=\varepsilon_{2}-\varepsilon_{2m-1},\; \zeta_{m}=\varepsilon_{1}-\varepsilon_{2m}$。"
            r"取可逆阵"
            "\n"
            r"$$P=(\eta_{1},\dots,\eta_{m},\zeta_{1},\dots,\zeta_{m})=\begin{pmatrix} 1 & \cdots & 0 & 0 & \cdots & 1 \\ \vdots & \ddots & \vdots & \vdots & & \vdots \\ 0 & \cdots & 1 & 1 & \cdots & 0 \\ 0 & \cdots & 1 & -1 & \cdots & 0 \\ \vdots & & \vdots & \vdots & \ddots & \vdots \\ 1 & \cdots & 0 & 0 & \cdots & -1 \end{pmatrix},$$"
            "\n"
            r"即有 $P^{-1}AP=\begin{pmatrix} E_{m} & O \\ O & -E_{m} \end{pmatrix}$。对应地，$\mathcal{A}$ 在基 $\alpha_{1}+\alpha_{2m},\dots,\alpha_{m}+\alpha_{m+1},\alpha_{m}-\alpha_{m+1},\dots,\alpha_{1}-\alpha_{2m}$ 下的矩阵为 $\begin{pmatrix} E_{m} & O \\ O & -E_{m} \end{pmatrix}$。"
            "\n\n"
            r"② 当 $n=2m+1$ 时，$|\lambda E-A|=(\lambda-1)(\lambda^{2}-1)^{m}=(\lambda-1)^{m+1}(\lambda+1)^{m}$，特征值为 $1$（$m+1$ 重）和 $-1$（$m$ 重）。"
            r"解 $(E-A)x=0$ 得基础解系 $\xi_{k}=\varepsilon_{k}+\varepsilon_{2m+2-k}\;(1\leq k\leq m)$ 及 $\xi_{m+1}=\varepsilon_{m+1}$；"
            r"解 $(-E-A)x=0$ 得基础解系 $\beta_{k}=\varepsilon_{m+1-k}-\varepsilon_{m+1+k}\;(1\leq k\leq m)$。"
            r"取可逆阵 $Q=(\xi_{1},\dots,\xi_{m+1},\beta_{1},\dots,\beta_{m})$，就有 $Q^{-1}AQ=\begin{pmatrix} E_{m+1} & O \\ O & -E_{m} \end{pmatrix}$。"
            r"对应地，$\mathcal{A}$ 在基 $\alpha_{1}+\alpha_{2m+1},\dots,\alpha_{m}+\alpha_{m+2},\alpha_{m+1},\alpha_{m}-\alpha_{m+2},\dots,\alpha_{1}-\alpha_{2m+1}$ 下的矩阵为 $\begin{pmatrix} E_{m+1} & O \\ O & -E_{m} \end{pmatrix}$。 $\square$"
            "\n\n"
            r"注. 实际上由 $A^{2}=E$ 可知 $A$ 的零化多项式 $x^{2}-1$ 无重根，直接即可判定 $A$ 在数域 $P$ 上必可对角化。"
        ),
    },

    # ======================== Chapter 7: λ-矩阵与若尔当标准形 ========================
    "AA-K-0265": {
        "primary": (
            r"为方便起见，用 $J_{k}(a)$ 表示主对角线元素为 $a$ 的 $k$ 阶若尔当块，即"
            "\n"
            r"$$J_{k}(a)=\begin{pmatrix} a & 1 & 0 & \cdots & 0 \\ 0 & a & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & a & 1 \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}_{k\times k}.$$"
            "\n"
            r"下面是关于 $\lambda$-矩阵的一些基本知识："
            "\n"
            r"1. $\lambda$-矩阵可逆的充要条件是它的行列式为一个非零的常数，所以一个满秩的 $\lambda$-矩阵不一定是可逆的。"
            "\n"
            r"2. $\lambda$-矩阵的第二类初等变换中，某一行（列）只能乘以非零常数 $c$，绝对不能乘以非常数多项式 $c(\lambda)$。"
        ),
    },
    "AA-K-0266": {
        "primary": r"回顾第 $4.2$ 节中幂零若尔当块 $J$ 的性质，对于一般的 $n$ 阶若尔当块 $J_{n}(a)$ 有如下基本定理。",
    },
    "AA-K-0267": {
        "primary": (
            r"对 $n$ 阶若尔当块"
            "\n"
            r"$$J_{n}(a)=\begin{pmatrix} a & 1 & 0 & \cdots & 0 \\ 0 & a & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & a & 1 \\ 0 & 0 & \cdots & 0 & a \end{pmatrix},$$"
            "\n"
            r"其最小多项式与唯一的初等因子都等于其特征多项式 $(\lambda-a)^{n}$。"
            "\n\n"
            r"由此得到一般 $n$ 阶复方阵 $A$ 化为若尔当标准形的核心方法：对 $\lambda E-A$ 作初等变换化为 Smith 标准形，找出其全部初等因子 $(\lambda-\lambda_{1})^{k_{1}},\dots,(\lambda-\lambda_{s})^{k_{s}}\;(\sum k_{i}=n)$，则"
            "\n"
            r"$$B=\operatorname{diag}\{J_{k_{1}}(\lambda_{1}),J_{k_{2}}(\lambda_{2}),\dots,J_{k_{s}}(\lambda_{s})\}$$"
            "\n"
            r"与 $A$ 有完全相同的初等因子，故 $A\sim B$（任意复方阵均相似于唯一到若尔当块排列顺序为止的若尔当形矩阵 $B$）。"
            r"若还需求过渡矩阵 $P$ 使 $P^{-1}AP=B$，可将 $P$ 的列向量设出并利用 $AP=PB$ 求解。"
            "\n\n"
            r"例如，若 $8$ 阶方阵 $A$ 的全部初等因子为 $\lambda-1,(\lambda-1)^{2},\lambda^{2},(\lambda+2)^{3}$，则 $A$ 的若尔当标准形为"
            "\n"
            r"$$\begin{pmatrix} 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & -2 & 1 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & -2 & 1 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & -2 \end{pmatrix},$$"
            "\n"
            r"同时其特征多项式为 $f(\lambda)=(\lambda-1)^{3}\lambda^{2}(\lambda+2)^{3}$，最小多项式为 $m(\lambda)=(\lambda-1)^{2}\lambda^{2}(\lambda+2)^{3}$。"
        ),
    },
    "AA-K-0270": {
        "primary": (
            r"如果多项式 $f_{i}(\lambda)$ 与 $g_{j}(\lambda)\;(i,j=1,2)$ 两两互素，则 $A(\lambda)$ 与 $B(\lambda)$ 等价，其中"
            "\n"
            r"$$A(\lambda)=\begin{pmatrix} f_{1}(\lambda)g_{1}(\lambda) & 0 \\ 0 & f_{2}(\lambda)g_{2}(\lambda) \end{pmatrix},\qquad B(\lambda)=\begin{pmatrix} f_{2}(\lambda)g_{1}(\lambda) & 0 \\ 0 & f_{1}(\lambda)g_{2}(\lambda) \end{pmatrix}.$$"
            "\n"
            r"例如"
            "\n"
            r"$$\begin{pmatrix} \lambda^{3}(\lambda-1) & 0 \\ 0 & \lambda^{2}(\lambda-1)^{2} \end{pmatrix}\sim\begin{pmatrix} \lambda^{2}(\lambda-1) & 0 \\ 0 & \lambda^{3}(\lambda-1)^{2} \end{pmatrix},$$"
            "\n"
            r"后者已满足整除关系，即为标准形。由该引理可直接引出初等因子这一强有力的研究工具。"
        ),
    },
    "AA-K-0272": {
        "secondary": (
            r"**解答.** 设 $A$ 的所有互异特征值为 $\lambda_{1},\dots,\lambda_{s}$，全部初等因子为 $(\lambda-\lambda_{i})^{k_{ij}}\;(1\leq j\leq r_{i},\; k_{i1}\leq k_{i2}\leq\cdots\leq k_{ir_{i}})$，对应若尔当块为 $B_{ij}=J_{k_{ij}}(\lambda_{i})$，则 $A\sim\operatorname{diag}\{B_{11},\dots,B_{sr_{s}}\}$。"
            r"由相似矩阵最小多项式相同及定理 $6.5.6$，得"
            "\n"
            r"$$m(\lambda)=\bigl[(\lambda-\lambda_{1})^{k_{11}},\dots,(\lambda-\lambda_{s})^{k_{sr_{s}}}\bigr]=(\lambda-\lambda_{1})^{k_{1r_{1}}}(\lambda-\lambda_{2})^{k_{2r_{2}}}\cdots(\lambda-\lambda_{s})^{k_{sr_{s}}},$$"
            "\n"
            r"这恰为 $\lambda E-A$ 的次数最高的不变因子 $d_{n}(\lambda)$。"
            "\n\n"
            r"注. 在特殊情况下可由最小多项式反推全部不变因子与若尔当标准形。例如若 $n$ 阶矩阵 $A$ 的最小多项式为 $(\lambda-a)^{n-1}$，则 $d_{n}(\lambda)=(\lambda-a)^{n-1}$，结合不变因子的整除关系只能有 $d_{n-1}(\lambda)=\lambda-a,\; d_{n-2}(\lambda)=\cdots=d_{1}(\lambda)=1$，于是 $A$ 的若尔当标准形为"
            "\n"
            r"$$\operatorname{diag}\{J_{n-1}(a),a\}=\begin{pmatrix} a & 1 & \cdots & 0 & 0 \\ 0 & a & \ddots & \vdots & \vdots \\ \vdots & \vdots & \ddots & 1 & 0 \\ 0 & 0 & \cdots & a & 0 \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-K-0275": {
        "primary": (
            r"设数域 $P$ 上的 $m$ 阶矩阵 $A$ 与 $n$ 阶矩阵 $B$ 无公共的复特征值，且 $A,B$ 的若尔当标准形分别为 $J_{1},J_{2}$，则对数域 $P$ 上任意 $m\times n$ 矩阵 $C$，有"
            "\n"
            r"$$\begin{pmatrix} A & C \\ O & B \end{pmatrix}\sim\begin{pmatrix} A & O \\ O & B \end{pmatrix}\sim\begin{pmatrix} J_{1} & O \\ O & J_{2} \end{pmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 因 $A,B$ 无公共复特征值，由例题 $5.12.8$ 可知矩阵方程 $AX-XB=C$ 存在唯一解 $X_{0}$，即 $AX_{0}-X_{0}B=C$。作相似变换："
            "\n"
            r"$$\begin{pmatrix} E_{m} & X_{0} \\ O & E_{n} \end{pmatrix}\begin{pmatrix} A & C \\ O & B \end{pmatrix}\begin{pmatrix} E_{m} & -X_{0} \\ O & E_{n} \end{pmatrix}=\begin{pmatrix} A & C-(AX_{0}-X_{0}B) \\ O & B \end{pmatrix}=\begin{pmatrix} A & O \\ O & B \end{pmatrix},$$"
            "\n"
            r"从而 $\begin{pmatrix} A & C \\ O & B \end{pmatrix}\sim\begin{pmatrix} A & O \\ O & B \end{pmatrix}\sim\begin{pmatrix} J_{1} & O \\ O & J_{2} \end{pmatrix}$。"
            "\n\n"
            r"推广. 对分块上三角形矩阵"
            "\n"
            r"$$A=\begin{pmatrix} A_{11} & A_{12} & \cdots & A_{1s} \\ O & A_{22} & \cdots & A_{2s} \\ \vdots & \vdots & \ddots & \vdots \\ O & O & \cdots & A_{ss} \end{pmatrix},$$"
            "\n"
            r"若对角块 $A_{11},\dots,A_{ss}$ 两两无公共特征值且各自的若尔当标准形为 $J_{i}$，则 $A$ 的若尔当标准形为 $\operatorname{diag}\{J_{1},J_{2},\dots,J_{s}\}$。 $\square$"
        ),
    },
    "AA-K-0276": {
        "primary": (
            r"对数域 $P$ 上的 $n$ 次首一多项式 $d(\lambda)=\lambda^{n}+a_{1}\lambda^{n-1}+\cdots+a_{n}$，称矩阵"
            "\n"
            r"$$J=\begin{pmatrix} 0 & 0 & \cdots & 0 & -a_{n} \\ 1 & 0 & \cdots & 0 & -a_{n-1} \\ 0 & 1 & \cdots & 0 & -a_{n-2} \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & \cdots & 1 & -a_{1} \end{pmatrix} \tag{7.3}$$"
            "\n"
            r"为 $d(\lambda)$ 的友矩阵，易知 $J$ 的不变因子为 $1,1,\dots,1,d(\lambda)$。特别地，若数域 $P$ 上 $n$ 阶矩阵 $A$ 的全部非常数不变因子为 $d_{1}(\lambda),\dots,d_{s}(\lambda)$，其对应友矩阵分别为 $A_{1},\dots,A_{s}$，则 $A\sim\operatorname{diag}\{A_{1},\dots,A_{s}\}$。"
        ),
    },
    "AA-K-0282": {
        "primary": r"利用矩阵的若尔当标准形分解，可将任意复方阵分解为可对角化矩阵与幂零矩阵之和（Jordan–Chevalley 分解），也可讨论对称矩阵乘积分解与平方根存在性问题。",
    },
    "AA-K-0288": {
        "primary": r"如果矩阵 $A$ 是幂等矩阵（$A^{2}=A$），则对任意正整数 $n$ 有 $A^{n}=A$；如果矩阵 $A$ 是对合矩阵（$A^{2}=E$），则 $n$ 为偶数时 $A^{n}=E$，$n$ 为奇数时 $A^{n}=A$。利用这一规律并结合数学归纳法，可简捷求解一类矩阵的高次幂问题。",
    },
    "AA-K-0289": {
        "primary": r"若 $A$ 是秩为 $1$ 的方阵，则 $A^{2}=\operatorname{tr}(A)A$，递推可得 $A^{n}=(\operatorname{tr}(A))^{n-1}A$。将矩阵拆分为“主对角纯量阵与秩 $1$ 矩阵之和”或结合二项式定理，是求 $A^{n}$ 的高频技巧。",
    },
    "AA-P-0529": {
        "secondary": (
            r"**解答.** 由于 $(f(\lambda),g(\lambda),h(\lambda))=1$，故 $1\times 3$ 的 $\lambda$-矩阵 $B(\lambda)=(f(\lambda)\; g(\lambda)\; h(\lambda))$ 的一阶行列式因子为 $1$，其 Smith 标准形为 $(1\; 0\; 0)$。"
            r"于是存在非零常数 $a$ 与可逆的三阶 $\lambda$-矩阵 $Q(\lambda)$，满足"
            "\n"
            r"$$(1\; 0\; 0)\bigl(aQ(\lambda)\bigr)=\bigl(f(\lambda)\; g(\lambda)\; h(\lambda)\bigr).$$"
            "\n"
            r"取 $A(\lambda)=aQ(\lambda)$，显然 $A(\lambda)$ 可逆，且由上式知 $A(\lambda)$ 的第 $1$ 行元素恰为 $f(\lambda),g(\lambda),h(\lambda)$。 $\square$"
        ),
    },
    "AA-P-0531": {
        "primary": (
            r"证明矩阵"
            "\n"
            r"$$A=\begin{pmatrix} 0 & 1 & 2 \\ 1 & 0 & -2 \\ -1 & 1 & 3 \end{pmatrix}\qquad\text{与}\qquad B=\begin{pmatrix} -1 & 1 & 3 \\ 3 & 0 & -4 \\ -2 & 1 & 4 \end{pmatrix}$$"
            "\n"
            r"不相似。"
        ),
        "secondary": (
            r"**解答.** 对特征矩阵 $\lambda E-A$ 与 $\lambda E-B$ 分别作初等变换化为 Smith 标准形："
            "\n"
            r"$$\lambda E-A=\begin{pmatrix} \lambda & -1 & -2 \\ -1 & \lambda & 2 \\ 1 & -1 & \lambda-3 \end{pmatrix}\to\begin{pmatrix} 0 & \lambda-1 & -\lambda^{2}+3\lambda-2 \\ 0 & \lambda-1 & \lambda-1 \\ 1 & -1 & \lambda-3 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & \lambda-1 \\ 0 & \lambda-1 & -\lambda^{2}+3\lambda-2 \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & 0 \\ 0 & 0 & -\lambda^{2}+2\lambda-1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & 0 \\ 0 & 0 & (\lambda-1)^{2} \end{pmatrix};$$"
            "\n"
            r"$$\lambda E-B=\begin{pmatrix} \lambda+1 & -1 & -3 \\ -3 & \lambda & 4 \\ 2 & -1 & \lambda-4 \end{pmatrix}\to\begin{pmatrix} 0 & -1 & 0 \\ \lambda^{2}+\lambda-3 & \lambda & -3\lambda+4 \\ -\lambda+1 & -1 & \lambda-1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & -\lambda+1 \\ 0 & \lambda^{2}+\lambda-3 & -3\lambda+4 \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & -\lambda+1 \\ 0 & \lambda^{2}-2\lambda & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1+(\lambda-1)(\lambda^{2}-2\lambda) & 0 \\ 0 & \lambda^{2}-2\lambda & 1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & (\lambda-1)^{3} \end{pmatrix}.$$"
            "\n"
            r"于是 $A$ 的初等因子为 $\lambda-1,(\lambda-1)^{2}$，而 $B$ 的初等因子为 $(\lambda-1)^{3}$，初等因子不同，故 $A,B$ 不相似。 $\square$"
        ),
    },
    "AA-P-0532": {
        "secondary": (
            r"**解答.** 对 $A$ 进行 $\lambda$-矩阵初等变换："
            "\n"
            r"$$A=\begin{pmatrix} 1-\lambda & \lambda^{2} & \lambda \\ \lambda & \lambda & -\lambda \\ 1+\lambda^{2} & \lambda^{2} & -\lambda^{2} \end{pmatrix}\to\begin{pmatrix} 1 & \lambda^{2}+\lambda & 0 \\ \lambda & \lambda & -\lambda \\ 1+\lambda^{2} & \lambda^{2} & -\lambda^{2} \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ \lambda & \lambda-\lambda^{3}-\lambda^{2} & -\lambda \\ 1+\lambda^{2} & -\lambda^{4}-\lambda^{3}-\lambda & -\lambda^{2} \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-\lambda^{3}-\lambda^{2} & -\lambda \\ 0 & -\lambda-\lambda^{2} & 0 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda & -\lambda \\ 0 & -\lambda-\lambda^{2} & 0 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda & 0 \\ 0 & -\lambda-\lambda^{2} & -\lambda-\lambda^{2} \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda & 0 \\ 0 & 0 & \lambda+\lambda^{2} \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0533": {
        "secondary": (
            r"**解答.** 对特征矩阵 $\lambda E-A$ 作初等变换："
            "\n"
            r"$$\lambda E-A=\begin{pmatrix} \lambda-1 & 1 & -2 \\ -3 & \lambda+3 & -6 \\ -2 & 2 & \lambda-4 \end{pmatrix}\to\begin{pmatrix} 0 & 1 & 0 \\ -\lambda^{2}-2\lambda & \lambda+3 & 2\lambda \\ -2\lambda & 2 & \lambda \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & -\lambda^{2}-2\lambda & 2\lambda \\ 0 & -2\lambda & \lambda \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & -\lambda^{2}+2\lambda & 2\lambda \\ 0 & 0 & \lambda \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & -\lambda^{2}+2\lambda & 0 \\ 0 & 0 & \lambda \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda & 0 \\ 0 & 0 & \lambda(\lambda-2) \end{pmatrix}.$$"
            "\n"
            r"所以 $\lambda E-A$ 的初等因子为 $\lambda,\lambda,\lambda-2$，$A$ 的若尔当标准形为 $\operatorname{diag}\{0,0,2\}$。 $\square$"
            "\n\n"
            r"注. 一般的 $\lambda$-矩阵化为标准形时对角元素次数之和不固定，但 $n$ 阶数字矩阵的特征矩阵 $\lambda E-A$ 化为标准形时，对角元素次数之和必等于 $n$。"
        ),
    },
    "AA-P-0536": {
        "primary": (
            r"已知 $a,b\in\mathbb{C}$，求 $n$ 阶矩阵 $A$ 的最小多项式与若尔当标准形，其中"
            "\n"
            r"$$A=\begin{pmatrix} a & b & \cdots & b & b \\ 0 & a & \cdots & b & b \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & \cdots & a & b \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 如果 $b=0$，直接有 $A=aE_{n}$，故 $A$ 的最小多项式为 $x-a$，若尔当标准形为 $aE_{n}$。"
            r"如果 $b\neq 0$，由于 $r(A-aE)=n-1$，故 $A$ 属于特征值 $a$ 只有一个若尔当块，从而若尔当标准形为 $J_{n}(a)$。"
            "\n"
            r"或者考察特征矩阵"
            "\n"
            r"$$\lambda E-A=\begin{pmatrix} \lambda-a & -b & \cdots & -b & -b \\ 0 & \lambda-a & \cdots & -b & -b \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & \cdots & \lambda-a & -b \\ 0 & 0 & \cdots & 0 & \lambda-a \end{pmatrix},$$"
            "\n"
            r"其前 $n-1$ 行与前 $n-1$ 列组成的子式为 $(\lambda-a)^{n-1}$；前 $n-1$ 行与后 $n-1$ 列组成的子式 $g(\lambda)$ 在 $\lambda=a$ 处值为 $(-b)^{n-1}\neq 0$，故 $\bigl((\lambda-a)^{n-1},g(\lambda)\bigr)=1$。"
            r"于是 $D_{n-1}(\lambda)=1$，$A$ 的不变因子为 $1,1,\dots,1,(\lambda-a)^{n}$，最小多项式为 $(\lambda-a)^{n}$，若尔当标准形为 $J_{n}(a)$。 $\square$"
        ),
    },
    "AA-P-0537": {
        "primary": (
            r"求下列 $\lambda$-矩阵的不变因子："
            "\n"
            r"(1) $\begin{pmatrix} 0 & 0 & 1 & \lambda+2 \\ 0 & 1 & \lambda+2 & 0 \\ 1 & \lambda+2 & 0 & 0 \\ \lambda+2 & 0 & 0 & 0 \end{pmatrix}$；"
            "\n"
            r"(2) $\begin{pmatrix} \lambda & -1 & 0 & 0 \\ 0 & \lambda & -1 & 0 \\ 0 & 0 & \lambda & -1 \\ 5 & 4 & 3 & \lambda+2 \end{pmatrix}$；"
            "\n"
            r"(3)（定理题） $\begin{pmatrix} \lambda & 0 & \cdots & 0 & a_{n} \\ -1 & \lambda & \cdots & 0 & a_{n-1} \\ 0 & -1 & \cdots & 0 & a_{n-2} \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & \cdots & -1 & \lambda+a_{1} \end{pmatrix}$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ $1,1,1,(\lambda+2)^{4}$；"
            "\n"
            r"$(2)$ $1,1,1,\lambda^{4}+2\lambda^{3}+3\lambda^{2}+4\lambda+5$；"
            "\n"
            r"$(3)$ $\underbrace{1,1,\dots,1}_{n-1\text{ 个}},\;\lambda^{n}+a_{1}\lambda^{n-1}+a_{2}\lambda^{n-2}+\cdots+a_{n-1}\lambda+a_{n}$。 $\square$"
            "\n\n"
            r"附：若尔当标准形九道练习题及解答（各阵均为 $n$ 阶或图中所示 $4$ 阶）："
            "\n"
            r"(1) $A=\begin{pmatrix} 1 & 2 & 3 & 4 \\ 0 & 1 & 2 & 3 \\ 0 & 0 & 1 & 2 \\ 0 & 0 & 0 & 1 \end{pmatrix}$；"
            r" (2) $A=\begin{pmatrix} a & 0 & \cdots & 0 \\ a & a & \cdots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ a & a & \cdots & a \end{pmatrix}$；"
            r" (3) $A=\begin{pmatrix} a & 0 & \cdots & 0 & 0 \\ b_{1} & a & \cdots & 0 & 0 \\ 0 & b_{2} & \ddots & \vdots & \vdots \\ \vdots & \vdots & \ddots & a & 0 \\ 0 & 0 & \cdots & b_{n-1} & a \end{pmatrix}\;(b_{1}b_{2}\cdots b_{n-1}\neq 0)$；"
            "\n"
            r"(4) $A=\begin{pmatrix} a & a_{12} & a_{13} & \cdots & a_{1n} \\ 0 & a & a_{23} & \cdots & a_{2n} \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & a & a_{n-1,n} \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}\;(a_{12}a_{23}\cdots a_{n-1,n}\neq 0)$；"
            r" (5) $A=\begin{pmatrix} a_{11} & a_{12} & \cdots & a_{1n} \\ 0 & a_{22} & \cdots & a_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & a_{nn} \end{pmatrix}\;(a_{ii}\text{ 互异})$；"
            "\n"
            r"(6) $A=\begin{pmatrix} 0 & 0 & \cdots & 0 & -a_{n} \\ 1 & 0 & \cdots & 0 & -a_{n-1} \\ 0 & 1 & \cdots & 0 & -a_{n-2} \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ 0 & 0 & \cdots & 1 & -a_{1} \end{pmatrix}$（特征多项式 $f(\lambda)=\lambda^{n}+a_{1}\lambda^{n-1}+\cdots+a_{n}$ 无重根）；"
            "\n"
            r"(7) $A=\begin{pmatrix} 0 & 1 & 0 & \cdots & 0 \\ 0 & 0 & 1 & \cdots & 0 \\ \vdots & \vdots & \ddots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 & 1 \\ 1 & 0 & \cdots & 0 & 0 \end{pmatrix}$；"
            r" (8) $A=\begin{pmatrix} 0 & 1 & 1 & 1 \\ 0 & 0 & 1 & 1 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 1 \end{pmatrix}$；"
            r" (9) $A=\begin{pmatrix} 1 & 5 & 0 & 0 \\ 0 & 2 & 0 & 0 \\ 0 & 0 & -3 & 0 \\ 0 & 0 & 4 & -3 \end{pmatrix}$。"
            "\n\n"
            r"**练习解答（取上三角若尔当块）.** $(1)$ $J_{4}(1)$；$(2)$ $a=0$ 时为零矩阵，$a\neq 0$ 时为 $J_{n}(a)$；$(3)$ $J_{n}(a)$；$(4)$ $J_{n}(a)$；$(5)$ $\operatorname{diag}\{a_{11},a_{22},\dots,a_{nn}\}$；"
            r"$(6)$ 由前 $(3)$ 知 $\lambda E-A$ 标准形为 $\operatorname{diag}\{1,\dots,1,f(\lambda)\}$，因无重根，故若尔当标准形为 $\operatorname{diag}\{\lambda_{1},\dots,\lambda_{n}\}$；"
            r"$(7)$ 参考例题 $5.9.8$，$\lambda E-A$ 标准形为 $\operatorname{diag}\{1,\dots,1,\lambda^{n}-1\}$，故在复数域上若尔当标准形为 $\operatorname{diag}\{1,\omega,\omega^{2},\dots,\omega^{n-1}\}$（$\omega$ 为 $n$ 次本原单位根）；"
            r"$(8)$ $\operatorname{diag}\{J_{3}(0),1\}$；$(9)$ $\operatorname{diag}\{1,2,J_{2}(-3)\}$。"
        ),
    },
    "AA-P-0538": {
        "secondary": (
            r"**解答.**"
            "\n"
            r"$$J_{n}(a)^{2}=(aE+J_{n}(0))^{2}=a^{2}E+2aJ_{n}(0)+J_{n}(0)^{2}=\begin{pmatrix} a^{2} & 2a & 1 & \cdots & 0 \\ 0 & a^{2} & 2a & \ddots & \vdots \\ 0 & 0 & a^{2} & \ddots & 1 \\ \vdots & \vdots & \ddots & \ddots & 2a \\ 0 & 0 & \cdots & 0 & a^{2} \end{pmatrix},$$"
            "\n"
            r"由 $a\neq 0$ 知 $r\bigl(J_{n}(a)^{2}-a^{2}E\bigr)=r\bigl(2aJ_{n}(0)+J_{n}(0)^{2}\bigr)=n-1$，故 $J_{n}(a)^{2}$ 的若尔当标准形为 $J_{n}(a^{2})$。"
            "\n\n"
            r"注 1. 同理对任意正整数 $k$，$J_{n}(a)^{k}$ 的若尔当标准形为 $J_{n}(a^{k})$。"
            "\n"
            r"注 2. 条件 $a\neq 0$ 不可缺；若 $a=0$，$J_{n}(0)^{2}$ 会分裂为两个若尔当块（见例题 $7.3.10$）。 $\square$"
        ),
    },
    "AA-P-0540": {
        "primary": (
            r"求 $n$ 阶矩阵"
            "\n"
            r"$$A=\begin{pmatrix} a & 0 & 1 & \cdots & 0 \\ 0 & a & 0 & \ddots & \vdots \\ 0 & 0 & a & \ddots & 1 \\ \vdots & \vdots & \ddots & \ddots & 0 \\ 0 & 0 & \cdots & 0 & a \end{pmatrix}$$"
            "\n"
            r"的若尔当标准形。"
        ),
    },
    "AA-P-0543": {
        "secondary": (
            r"**解答.** 注意到"
            "\n"
            r"$$A^{2}=\begin{pmatrix} O & E_{4} \\ -E_{4} & O \end{pmatrix}\begin{pmatrix} O & E_{4} \\ -E_{4} & O \end{pmatrix}=\begin{pmatrix} -E_{4} & O \\ O & -E_{4} \end{pmatrix}=-E_{8},$$"
            "\n"
            r"故 $x^{2}+1=(x-i)(x+i)$ 是 $A$ 的零化多项式，$A$ 在复数域上可对角化。又特征多项式为"
            "\n"
            r"$$|\lambda E_{8}-A|=\begin{vmatrix} \lambda E_{4} & -E_{4} \\ E_{4} & \lambda E_{4} \end{vmatrix}=\begin{vmatrix} O & -E_{4} \\ (\lambda^{2}+1)E_{4} & \lambda E_{4} \end{vmatrix}=(\lambda^{2}+1)^{4}=(\lambda-i)^{4}(\lambda+i)^{4},$$"
            "\n"
            r"（其中由 $\begin{pmatrix} E_{4} & -\lambda E_{4} \\ O & E_{4} \end{pmatrix}\begin{pmatrix} \lambda E_{4} & -E_{4} \\ E_{4} & \lambda E_{4} \end{pmatrix}=\begin{pmatrix} O & -(\lambda^{2}+1)E_{4} \\ E_{4} & \lambda E_{4} \end{pmatrix}$ 两端取行列式亦可），于是特征值为 $i$（$4$ 重）与 $-i$（$4$ 重），进而 $A$ 的若尔当标准形为 $\begin{pmatrix} iE_{4} & O \\ O & -iE_{4} \end{pmatrix}$。 $\square$"
        ),
    },
    "AA-P-0547": {
        "secondary": (
            r"**解答.** 因 $\mathcal{A}$ 有 $n$ 个互异特征值 $\lambda_{1},\dots,\lambda_{n}$，故 $V=V_{\lambda_{1}}\oplus\cdots\oplus V_{\lambda_{n}}$ 且每个 $\dim V_{\lambda_{i}}=1$。对任意 $\alpha\in V$，设 $\alpha=\sum_{i=1}^{n}\alpha_{i}\;(\alpha_{i}\in V_{\lambda_{i}})$，则 $\mathcal{A}^{k}(\alpha)=\sum_{i=1}^{n}\lambda_{i}^{k}\alpha_{i}\;(k=0,1,\dots,n-1)$，即"
            "\n"
            r"$$(\alpha,\mathcal{A}(\alpha),\dots,\mathcal{A}^{n-1}(\alpha))=(\alpha_{1},\alpha_{2},\dots,\alpha_{n})\begin{pmatrix} 1 & \lambda_{1} & \cdots & \lambda_{1}^{n-1} \\ 1 & \lambda_{2} & \cdots & \lambda_{2}^{n-1} \\ \vdots & \vdots & \ddots & \vdots \\ 1 & \lambda_{n} & \cdots & \lambda_{n}^{n-1} \end{pmatrix}.$$"
            "\n"
            r"由 Vandermonde 行列式非零知该过渡矩阵可逆，故 $\alpha,\mathcal{A}(\alpha),\dots,\mathcal{A}^{n-1}(\alpha)$ 线性无关等价于 $\alpha_{1},\alpha_{2},\dots,\alpha_{n}$ 线性无关，也即每个 $\alpha_{i}\neq 0$（皆为特征向量）。 $\square$"
        ),
    },
    "AA-P-0549": {
        "primary": r"设 $\mathcal{A}$ 是数域 $P$ 上 $n$ 维线性空间 $V$ 上的线性变换，$\mathcal{A}$ 的特征多项式等于最小多项式，且为 $f(\lambda)$。若 $f(\lambda)$ 在数域 $P$ 上可分解为两个次数大于 $0$ 的互素多项式之积，证明：存在 $V$ 的非平凡 $\mathcal{A}$-不变子空间分解 $V=V_{1}\oplus V_{2}$。",
    },
    "AA-P-0554": {
        "primary": (
            r"已知 $n$ 阶实矩阵"
            "\n"
            r"$$A=\begin{pmatrix} a_{1} & b_{2} & 0 & \cdots & 0 \\ c_{2} & a_{2} & b_{3} & \cdots & 0 \\ 0 & c_{3} & a_{3} & \ddots & \vdots \\ \vdots & \vdots & \ddots & \ddots & b_{n} \\ 0 & 0 & \cdots & c_{n} & a_{n} \end{pmatrix},$$"
            "\n"
            r"其中 $b_{i}c_{i}>0\;(i=2,3,\dots,n)$，证明："
            "\n"
            r"(1) $A$ 的特征值都为实数，且互不相等；"
            "\n"
            r"(2) 若 $n$ 阶矩阵 $B$ 满足 $AB=BA$，则存在多项式 $f(x)=l_{0}+l_{1}x+\cdots+l_{n-1}x^{n-1}$，使得 $B=f(A)$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ (i) 当 $A$ 为实对称矩阵时，特征值全为实数；由 $b_{i}c_{i}>0$ 知 $\lambda E-A$ 位于第 $2,\dots,n$ 行与第 $1,\dots,n-1$ 列的 $n-1$ 阶子式为非零常数 $(-1)^{n-1}c_{2}\cdots c_{n}\neq 0$，故 $D_{n-1}(\lambda)=1$，$A$ 的特征多项式等于最小多项式。又实对称阵可对角化，最小多项式无重根，故特征值互异。"
            "\n"
            r"(ii) 若 $A$ 非对称，取可逆对角阵 $P=\operatorname{diag}\{\lambda_{1},\lambda_{2},\dots,\lambda_{n}\}$ 使 $P^{-1}AP$ 为实对称阵，其中"
            "\n"
            r"$$P^{-1}AP=\begin{pmatrix} a_{1} & \frac{\lambda_{2}}{\lambda_{1}}b_{2} & 0 & \cdots & 0 \\ \frac{\lambda_{1}}{\lambda_{2}}c_{2} & a_{2} & \frac{\lambda_{3}}{\lambda_{2}}b_{3} & \cdots & 0 \\ 0 & \frac{\lambda_{2}}{\lambda_{3}}c_{3} & a_{3} & \ddots & \vdots \\ \vdots & \vdots & \ddots & \ddots & \frac{\lambda_{n}}{\lambda_{n-1}}b_{n} \\ 0 & 0 & \cdots & \frac{\lambda_{n-1}}{\lambda_{n}}c_{n} & a_{n} \end{pmatrix}.$$"
            "\n"
            r"令 $\frac{\lambda_{i}}{\lambda_{i+1}}c_{i+1}=\frac{\lambda_{i+1}}{\lambda_{i}}b_{i+1}\;(1\leq i\leq n-1)$，即 $\frac{\lambda_{i+1}}{\lambda_{i}}=\sqrt{\frac{c_{i+1}}{b_{i+1}}}$，可取 $\lambda_{1}=1,\; \lambda_{k}=\sqrt{\frac{c_{2}c_{3}\cdots c_{k}}{b_{2}b_{3}\cdots b_{k}}}\;(k=2,\dots,n)$。"
            r"则 $P^{-1}AP$ 为仍满足对应副对角线乘积为正的实对称三对角阵，由 (i) 知 $A$ 的特征值全为实数且互不相等。"
            "\n\n"
            r"$(2)$ 由 $(1)$ 知存在可逆阵 $C$ 使 $C^{-1}AC=\operatorname{diag}\{\lambda_{1},\dots,\lambda_{n}\}$ 且 $\lambda_{i}$ 互异。由 $AB=BA$ 得 $C^{-1}BC$ 与 $\operatorname{diag}\{\lambda_{1},\dots,\lambda_{n}\}$ 可交换，故 $C^{-1}BC=\operatorname{diag}\{\mu_{1},\dots,\mu_{n}\}$。"
            r"由 Lagrange 插值存在次数 $<n$ 的多项式 $f(x)$ 使 $f(\lambda_{i})=\mu_{i}$，即 $C^{-1}f(A)C=C^{-1}BC \implies B=f(A)$。 $\square$"
        ),
    },
    "AA-P-0555": {
        "secondary": (
            r"**解答.** 记 $J_{k}(\lambda)$ 为对角元为 $\lambda$ 的 $k$ 阶上三角形若尔当块，存在可逆矩阵 $P$ 使得 $A=P^{-1}\operatorname{diag}\{J_{r_{1}}(\lambda_{1}),\dots,J_{r_{s}}(\lambda_{s})\}P$。"
            "\n\n"
            r"$(1)$ 由 $J_{r_{i}}(\lambda_{i})=\lambda_{i}E_{r_{i}}+J_{r_{i}}(0)$，令 $B=P^{-1}\operatorname{diag}\{\lambda_{1}E_{r_{1}},\dots,\lambda_{s}E_{r_{s}}\}P$，$C=P^{-1}\operatorname{diag}\{J_{r_{1}}(0),\dots,J_{r_{s}}(0)\}P$，则 $A=B+C$，$B$ 可对角化，$C$ 幂零且 $BC=CB$。"
            "\n\n"
            r"$(2)$ 记 $k$ 阶对称置换矩阵 $T_{k}=E_{1k}+E_{2,k-1}+\cdots+E_{k1}$，则将 $J_{k}(\lambda)$ 列（或行）倒排均得对称矩阵 $S_{k}(\lambda)=J_{k}(\lambda)T_{k}$ 与 $\tilde{S}_{k}(\lambda)=T_{k}J_{k}(\lambda)$，即"
            "\n"
            r"$$J_{k}(\lambda)=\begin{pmatrix} \lambda & 1 & \cdots & 0 \\ 0 & \lambda & \ddots & \vdots \\ \vdots & \ddots & \ddots & 1 \\ 0 & \cdots & 0 & \lambda \end{pmatrix}=\begin{pmatrix} 0 & \cdots & 1 & \lambda \\ \vdots & \ddots & \lambda & 0 \\ 1 & \ddots & \vdots & \vdots \\ \lambda & 0 & \cdots & 0 \end{pmatrix}\begin{pmatrix} 0 & \cdots & 0 & 1 \\ \vdots & & 1 & 0 \\ 0 & \ddots & & \vdots \\ 1 & \cdots & 0 & 0 \end{pmatrix}=S_{k}(\lambda)T_{k}=T_{k}\tilde{S}_{k}(\lambda).$$"
            "\n"
            r"代回 $A$ 得"
            "\n"
            r"$$A=P^{-1}\operatorname{diag}\{S_{r_{1}}(\lambda_{1}),\dots,S_{r_{s}}(\lambda_{s})\}(P^{-1})^{T}\cdot P^{T}\operatorname{diag}\{T_{r_{1}},\dots,T_{r_{s}}\}P=BC,$$"
            "\n"
            r"其中 $B,C$ 均为对称矩阵且 $C$ 可逆；同样将 $T_{r_{i}}$ 与 $\tilde{S}_{r_{i}}(\lambda_{i})$ 互换位置可得 $B$ 可逆的分解。 $\square$"
        ),
    },
    "AA-P-0556": {
        "secondary": (
            r"**解答.** 记 $J=J_{4}(0)$，设 $B=aE+bJ+cJ^{2}+dJ^{3}$，则"
            "\n"
            r"$$B^{2}=a^{2}E+2abJ+(b^{2}+2ac)J^{2}+(2ad+2bc)J^{3}.$$"
            "\n"
            r"令 $B^{2}=A=E+J+2J^{2}+3J^{3}$，对比系数得 $a^{2}=1,\; 2ab=1,\; b^{2}+2ac=2,\; 2ad+2bc=3$。"
            r"取 $a=1$，依次解得 $b=\frac{1}{2},\; c=\frac{7}{8},\; d=\frac{17}{16}$，故实矩阵"
            "\n"
            r"$$B=E+\frac{1}{2}J+\frac{7}{8}J^{2}+\frac{17}{16}J^{3}=\begin{pmatrix} 1 & \frac{1}{2} & \frac{7}{8} & \frac{17}{16} \\ 0 & 1 & \frac{1}{2} & \frac{7}{8} \\ 0 & 0 & 1 & \frac{1}{2} \\ 0 & 0 & 0 & 1 \end{pmatrix}$$"
            "\n"
            r"满足 $B^{2}=A$。 $\square$"
        ),
    },
    "AA-P-0557": {
        "secondary": (
            r"**解答.** 反证法：假设存在矩阵 $B$ 使 $J_{n}(0)=B^{2}$，则 $B$ 亦幂零，特征值全为 $0$。设 $B$ 的若尔当标准形为 $J=\operatorname{diag}\{O_{s},J_{r_{1}}(0),\dots,J_{r_{t}}(0)\}$，其中 $s+r_{1}+\cdots+r_{t}=n$ 且 $r_{i}\geq 2$。"
            r"因 $r\bigl(J_{r_{i}}(0)^{2}\bigr)=r_{i}-2$，比较 $B^{2}\sim J^{2}$ 的秩得"
            "\n"
            r"$$n-1=r(J_{n}(0))=r(B^{2})=r(J^{2})=\sum_{i=1}^{t}(r_{i}-2)=n-s-2t,$$"
            "\n"
            r"从而 $s+2t=1$，只能 $s=1,t=0$，即 $n=1$，与 $n\geq 2$ 矛盾。故 $J_{n}(0)\;(n\geq 2)$ 不存在平方根。 $\square$"
        ),
    },
    "AA-P-0563": {
        "primary": (
            r"求矩阵 $A$ 的若尔当标准形 $J$，并求过渡矩阵 $P$ 使得 $P^{-1}AP=J$，其中"
            "\n"
            r"$$A=\begin{pmatrix} 2 & 3 & 2 \\ 1 & 8 & 2 \\ -2 & -14 & -3 \end{pmatrix}.$$"
        ),
        "secondary": (
            r"**解答.** 对特征矩阵作初等变换化为对角形："
            "\n"
            r"$$\lambda E-A=\begin{pmatrix} \lambda-2 & -3 & -2 \\ -1 & \lambda-8 & -2 \\ 2 & 14 & \lambda+3 \end{pmatrix}\to\begin{pmatrix} 0 & \lambda^{2}-10\lambda+13 & -2\lambda+2 \\ -1 & \lambda-8 & -2 \\ 0 & 2\lambda-2 & \lambda-1 \end{pmatrix}\to\begin{pmatrix} 0 & \lambda^{2}-10\lambda+13 & -2\lambda+2 \\ -1 & 0 & 0 \\ 0 & 2\lambda-2 & \lambda-1 \end{pmatrix}$$"
            "\n"
            r"$$\to\begin{pmatrix} 0 & \lambda^{2}-6\lambda+9 & 0 \\ 1 & 0 & 0 \\ 0 & 2\lambda-2 & \lambda-1 \end{pmatrix}\to\begin{pmatrix} 1 & 0 & 0 \\ 0 & \lambda-1 & 0 \\ 0 & 0 & (\lambda-3)^{2} \end{pmatrix}.$$"
            "\n"
            r"于是 $A$ 的初等因子为 $\lambda-1,(\lambda-3)^{2}$，若尔当标准形为 $J=\begin{pmatrix} 1 & 0 & 0 \\ 0 & 3 & 1 \\ 0 & 0 & 3 \end{pmatrix}$。"
            "\n"
            r"由 $AP=PJ$，设 $P=(x_{1},x_{2},x_{3})$，则 $Ax_{1}=x_{1},\; Ax_{2}=3x_{2},\; (A-3E)x_{3}=x_{2}$："
            "\n"
            r"解 $(A-E)x=0$ 得 $x_{1}=(2,0,-1)^{T}$；解 $(A-3E)x=0$ 得 $x_{2}=(1,-1,2)^{T}$。"
            "\n"
            r"解 $(A-3E)x=x_{2}$："
            "\n"
            r"$$\begin{pmatrix} 1 & 3 & 2 & 1 \\ 1 & 5 & 2 & -1 \\ -2 & -14 & -6 & 2 \end{pmatrix}\to\begin{pmatrix} 1 & 5 & 2 & -1 \\ 0 & 2 & 1 & 0 \\ 0 & 0 & 0 & 0 \end{pmatrix},$$"
            "\n"
            r"取特解 $x_{3}=(-1,0,0)^{T}$，则"
            "\n"
            r"$$P=(x_{1},x_{2},x_{3})=\begin{pmatrix} 2 & 1 & -1 \\ 0 & -1 & 0 \\ -1 & 2 & 0 \end{pmatrix}$$"
            "\n"
            r"可逆且满足 $P^{-1}AP=J$。 $\square$"
        ),
    },
    "AA-P-0564": {
        "secondary": (
            r"**解答.** 计算得 $|\lambda E-A|=(\lambda-2)^{3}$ 且 $r(A-2E)=1$，故 $A$ 对应特征值 $2$ 有 $3-1=2$ 个若尔当块，从而 $J=\begin{pmatrix} 2 & 0 & 0 \\ 0 & 2 & 1 \\ 0 & 0 & 2 \end{pmatrix}$。"
            "\n"
            r"设 $P=(x_{1},x_{2},x_{3})$ 使 $AP=PJ$，即 $(A-2E)x_{1}=0,\; (A-2E)x_{2}=0,\; (A-2E)x_{3}=x_{2}$。"
            r"由 $(A-2E)x=0$ 得一般特征向量 $x_{2}=\left(\frac{1}{2}y_{2},y_{2},y_{3}\right)^{T}$，化简 $(A-2E,\; x_{2})$ 得："
            "\n"
            r"$$\begin{pmatrix} -2 & 1 & 0 & \frac{1}{2}y_{2} \\ -4 & 2 & 0 & y_{2} \\ -2 & 1 & 0 & y_{3} \end{pmatrix}\to\begin{pmatrix} 1 & -\frac{1}{2} & 0 & -\frac{1}{4}y_{2} \\ 0 & 0 & 0 & y_{3}-\frac{1}{2}y_{2} \\ 0 & 0 & 0 & 0 \end{pmatrix}.$$"
            "\n"
            r"要使方程有解必有 $y_{3}=\frac{1}{2}y_{2}$，不妨取 $x_{2}=(1,2,1)^{T}$，另取与之无关的特征向量 $x_{1}=(0,0,1)^{T}$，再解得特解 $x_{3}=\left(-\frac{1}{2},0,0\right)^{T}$，即得"
            "\n"
            r"$$P=\begin{pmatrix} 0 & 1 & -\frac{1}{2} \\ 0 & 2 & 0 \\ 1 & 1 & 0 \end{pmatrix}$$"
            "\n"
            r"可逆且满足 $P^{-1}AP=J$。 $\square$"
        ),
    },
    "AA-P-0574": {
        "primary": (
            r"已知"
            "\n"
            r"$$A=\begin{pmatrix} 0 & \frac{1}{2} & \frac{1}{2} \\ 1 & -\frac{1}{2} & \frac{1}{2} \\ 1 & -\frac{1}{2} & \frac{1}{2} \end{pmatrix},$$"
            "\n"
            r"求 $A^{n}$。"
        ),
        "secondary": (
            r"**解答.** 易知 $|\lambda E-A|=\lambda(\lambda-1)(\lambda+1)$，从而 $A$ 有三个互异特征值 $0,1,-1$，可对角化。"
            r"解方程组 $(-A)x=0,\; (E-A)x=0,\; (-E-A)x=0$ 分别得特征向量"
            "\n"
            r"$$\eta_{1}=\begin{pmatrix} -1 \\ -1 \\ 1 \end{pmatrix},\qquad \eta_{2}=\begin{pmatrix} 1 \\ 1 \\ 1 \end{pmatrix},\qquad \eta_{3}=\begin{pmatrix} -1 \\ 1 \\ 1 \end{pmatrix}.$$"
            "\n"
            r"令 $P=(\eta_{1},\eta_{2},\eta_{3})=\begin{pmatrix} -1 & 1 & -1 \\ -1 & 1 & 1 \\ 1 & 1 & 1 \end{pmatrix}$，求逆得 $P^{-1}=\begin{pmatrix} 0 & -\frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & 0 & \frac{1}{2} \\ -\frac{1}{2} & \frac{1}{2} & 0 \end{pmatrix}$，于是"
            "\n"
            r"$$A^{n}=P\operatorname{diag}\{0,1,(-1)^{n}\}P^{-1}=\begin{pmatrix} 0 & 1 & (-1)^{n+1} \\ 0 & 1 & (-1)^{n} \\ 0 & 1 & (-1)^{n} \end{pmatrix}\begin{pmatrix} 0 & -\frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & 0 & \frac{1}{2} \\ -\frac{1}{2} & \frac{1}{2} & 0 \end{pmatrix}$$"
            "\n"
            r"$$=\frac{1}{2}\begin{pmatrix} 1+(-1)^{n} & (-1)^{n+1} & 1 \\ 1+(-1)^{n+1} & (-1)^{n} & 1 \\ 1+(-1)^{n+1} & (-1)^{n} & 1 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0576": {
        "secondary": (
            r"**解答.** 容易计算 $A$ 的特征多项式为 $f(x)=(x+1)(x-1)^{2}$。设 $x^{100}=q(x)f(x)+ax^{2}+bx+c$，代入 $f(-1)=f(1)=f'(1)=0$ 得"
            "\n"
            r"$$\begin{cases} (-1)^{100}=a-b+c, \\ 1^{100}=a+b+c, \\ 100\times 1^{99}=2a+b. \end{cases}$$"
            "\n"
            r"解得 $a=50,\; b=0,\; c=-49$，于是"
            "\n"
            r"$$A^{100}=50A^{2}-49E=\begin{pmatrix} 1 & 0 & 0 \\ 50 & 1 & 0 \\ 50 & 0 & 1 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0585": {
        "primary": (
            r"设 $A$ 是 $3n$ 阶复矩阵 $(n\geq 2)$，$m(x)$ 是 $A$ 的最小多项式，$f(x)$ 是 $A$ 的特征多项式，且满足 $f(x)=m(x)^{3}$。设 $A$ 的全体互异特征值的个数为 $k$，$A$ 的线性无关的特征向量的最大个数为 $s$。"
            "\n"
            r"(1) 证明：$A$ 可对角化当且仅当 $k=n$；"
            "\n"
            r"(2) 证明：$3k\leq s\leq 2n+k$。"
        ),
    },
    "AA-P-0587": {
        "primary": r"设 $A$ 为 $n$ 阶复方阵，试找出 $\lim_{k\to\infty}A^{k}$ 存在的充分必要条件。",
        "secondary": (
            r"**解答.** 对任意可逆复矩阵 $P$，$\lim_{k\to\infty}A^{k}$ 存在当且仅当 $\lim_{k\to\infty}(P^{-1}AP)^{k}$ 存在，故可设 $A$ 为若尔当形矩阵，只需考察每个若尔当块 $\lim_{k\to\infty}J_{m}(\lambda)^{k}$ 的存在性。"
            r"当 $k\geq m$ 时，有"
            "\n"
            r"$$J_{m}(\lambda)^{k}=(\lambda E_{m}+J_{m}(0))^{k}=\lambda^{k}E_{m}+C_{k}^{1}\lambda^{k-1}J_{m}(0)+\cdots+C_{k}^{m-1}\lambda^{k-m+1}J_{m}(0)^{m-1}.$$"
            "\n"
            r"若 $\lim_{k\to\infty}J_{m}(\lambda)^{k}$ 存在，则主对角元 $\lim_{k\to\infty}\lambda^{k}$ 必存在，因此 $|\lambda|<1$ 或 $\lambda=1$。"
            r"当 $|\lambda|<1$ 时，显然 $\lim_{k\to\infty}C_{k}^{i}\lambda^{k-i}=0\;(0\leq i\leq m-1)$，从而 $\lim_{k\to\infty}J_{m}(\lambda)^{k}=O$ 存在；"
            r"当 $\lambda=1$ 且 $m=1$ 时，$\lim_{k\to\infty}J_{1}(1)^{k}=(1)$ 存在；若 $\lambda=1$ 且 $m\geq 2$，由于 $\lim_{k\to\infty}C_{k}^{1}\lambda^{k-1}=\lim_{k\to\infty}k$ 不存在，故极限不存在。"
            "\n\n"
            r"综上可知，$\lim_{k\to\infty}A^{k}$ 存在的充要条件是：$A$ 的特征值模长均 $\leq 1$；若有模长为 $1$ 的特征值则只能为 $1$，且特征值 $1$ 的代数重数等于几何重数（即对应 $1$ 的若尔当块均为 $1$ 阶）。 $\square$"
        ),
    },
    "AA-P-0588": {
        "secondary": (
            r"**解答.** 设 $A$ 的全部互异特征值为 $\lambda_{1},\dots,\lambda_{s}$，若尔当标准形 $J=\operatorname{diag}\{J_{1},\dots,J_{s}\}$ 并令 $P^{-1}AP=J$。"
            r"由 $AB=BA$ 得 $J(P^{-1}BP)=(P^{-1}BP)J$，结合例题 $5.12.4$ 知 $P^{-1}BP=\operatorname{diag}\{B_{11},B_{22},\dots,B_{ss}\}$ 且 $B_{ii}J_{i}=J_{i}B_{ii}$。"
            r"对单个特征值块 $J_{1}-\lambda_{1}E=\operatorname{diag}\{K_{1},K_{2},\dots,K_{t}\}$（$K_{i}=J_{p_{i}}(0)$），将 $B_{11}$ 相应分块 $B_{11}=(C_{ij})$，其中 $C_{ij}=(c_{uv})$ 为 $p_{i}\times p_{j}$ 矩阵。由 $K_{i}C_{ij}=C_{ij}K_{j}$ 得"
            "\n"
            r"$$\begin{pmatrix} c_{21} & c_{22} & \cdots & c_{2,p_{j}} \\ c_{31} & c_{32} & \cdots & c_{3,p_{j}} \\ \vdots & \vdots & \ddots & \vdots \\ c_{p_{i},1} & c_{p_{i},2} & \cdots & c_{p_{i},p_{j}} \\ 0 & 0 & \cdots & 0 \end{pmatrix}=\begin{pmatrix} 0 & c_{11} & c_{12} & \cdots & c_{1,p_{j}-1} \\ 0 & c_{21} & c_{22} & \cdots & c_{2,p_{j}-1} \\ 0 & c_{31} & c_{32} & \cdots & c_{3,p_{j}-1} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & c_{p_{i},1} & c_{p_{i},2} & \cdots & c_{p_{i},p_{j}-1} \end{pmatrix}.$$"
            "\n"
            r"由此可知 $c_{uv}=c_{u+1,v+1}$，且最后一行与第一列补 $0$ 约束使 $C_{ij}$ 成为上斜对角 Toeplitz 形矩阵"
            "\n"
            r"$$\begin{pmatrix} 0 & \cdots & 0 & c_{1} & c_{2} & \cdots & c_{p_{i}} \\ 0 & \cdots & 0 & 0 & c_{1} & \cdots & c_{p_{i}-1} \\ \vdots & & \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & \cdots & 0 & 0 & 0 & \cdots & c_{1} \end{pmatrix}\quad\text{或}\quad\begin{pmatrix} c_{1} & c_{2} & \cdots & c_{p_{j}} \\ 0 & c_{1} & \cdots & c_{p_{j}-1} \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & c_{1} \\ 0 & 0 & \cdots & 0 \\ \vdots & \vdots & & \vdots \\ 0 & 0 & \cdots & 0 \end{pmatrix}.$$"
            "\n"
            r"同理确定其余 $B_{ii}$，即得全部与 $A$ 可交换的矩阵 $B$。 $\square$"
            "\n\n"
            r"注. 例如与 $\begin{pmatrix} 1 & 1 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}$ 可交换的矩阵为 $\begin{pmatrix} a & b & d \\ 0 & a & 0 \\ 0 & e & c \end{pmatrix}\;(a,b,c,d,e\in\mathbb{C})$。"
        ),
    },
    "AA-P-0589": {
        "secondary": (
            r"**解答.** 由 $A$ 为实矩阵且 $A^{2}=-E_{n}$，得 $\lambda^{2}+1$ 为 $A$ 的最小多项式，$A$ 的虚特征值 $\pm i$ 成对出现，故 $n=2m$ 为偶数。"
            r"从而 $A$ 的特征多项式为 $(\lambda^{2}+1)^{m}$，不变因子组为 $\underbrace{1,\dots,1}_{m\text{ 个}},\underbrace{\lambda^{2}+1,\dots,\lambda^{2}+1}_{m\text{ 个}}$。"
            r"考察矩阵 $J=\begin{pmatrix} O & E_{m} \\ -E_{m} & O \end{pmatrix}$，因"
            "\n"
            r"$$\lambda E_{2m}-J=\begin{pmatrix} \lambda E_{m} & -E_{m} \\ E_{m} & \lambda E_{m} \end{pmatrix}\to\begin{pmatrix} \lambda E_{m} & -E_{m} \\ (\lambda^{2}+1)E_{m} & O \end{pmatrix}\to\begin{pmatrix} E_{m} & O \\ O & (\lambda^{2}+1)E_{m} \end{pmatrix},$$"
            "\n"
            r"故 $J$ 与 $A$ 有相同的不变因子，存在可逆实矩阵 $P$ 使 $P^{-1}AP=J$。"
            r"由 $AB=BA$ 得 $J(P^{-1}BP)=(P^{-1}BP)J$，记 $P^{-1}BP=\begin{pmatrix} B_{1} & B_{2} \\ B_{3} & B_{4} \end{pmatrix}\;(B_{i}\in\mathbb{R}^{m\times m})$，乘开比较得 $B_{3}=-B_{2},\; B_{4}=B_{1}$。"
            r"仿照例题 $6.1.1$ 作分块初等变换，得"
            "\n"
            r"$$|B|=|P^{-1}BP|=\begin{vmatrix} B_{1} & B_{2} \\ -B_{2} & B_{1} \end{vmatrix}=\begin{vmatrix} B_{1}+iB_{2} & B_{2} \\ iB_{1}-B_{2} & B_{1} \end{vmatrix}=\begin{vmatrix} B_{1}+iB_{2} & B_{2} \\ O & B_{1}-iB_{2} \end{vmatrix}=|B_{1}+iB_{2}||B_{1}-iB_{2}|=\bigl||B_{1}+iB_{2}|\bigr|^{2}\geq 0. \quad \square$$"
        ),
    },

    # ======================== Chapter 8: 欧氏空间与酉空间 ========================
    "AA-K-0302": {
        "primary": (
            r"对数域 $P$ 上的两个线性空间 $V,U$，映射 $\sigma:V\to U$ 若满足对任意 $\alpha,\beta\in V$ 及 $k\in P$ 都有"
            "\n"
            r"$$\sigma(\alpha+\beta)=\sigma(\alpha)+\sigma(\beta),\qquad \sigma(k\alpha)=k\sigma(\alpha),$$"
            "\n"
            r"则 $\sigma$ 称为 $V$ 到 $U$ 的线性映射。当 $P=\mathbb{R}$ 且 $V,U$ 为欧氏空间时，我们进一步要求 $\sigma$ 保持内积不变，即 $(\alpha,\beta)=(\sigma(\alpha),\sigma(\beta))$，从而引出欧氏空间的同构概念。"
        ),
    },
    "AA-K-0304": {
        "primary": r"欧氏空间中，在标准正交基下，正交变换与正交矩阵一一对应。",
    },
    "AA-K-0308": {
        "secondary": (
            r"**解答.** 任取 $\alpha\in W^{\perp},\; \beta\in W$，因 $\mathcal{A}|_{W}$ 是 $W$ 上的正交变换，故可逆，存在 $\gamma\in W$ 使 $\mathcal{A}\gamma=\beta$，于是 $(\mathcal{A}\alpha,\beta)=(\mathcal{A}\alpha,\mathcal{A}\gamma)=(\alpha,\gamma)=0$，故 $\mathcal{A}\alpha\in W^{\perp}$，即 $W^{\perp}$ 为 $\mathcal{A}$-子空间。 $\square$"
            "\n\n"
            r"注. 取 $W$ 的一组标准正交基 $\eta_{1},\dots,\eta_{s}$ 扩充为 $V$ 的一组标准正交基 $\eta_{1},\dots,\eta_{n}$，则 $W^{\perp}=L(\eta_{s+1},\dots,\eta_{n})$，$\mathcal{A}$ 在该基下的矩阵为分块上三角形矩阵"
            "\n"
            r"$$A=\begin{pmatrix} A_{1} & A_{2} \\ O & A_{4} \end{pmatrix}.$$"
            "\n"
            r"因 $A_{1},A$ 皆正交，由定理 $4.1.9$ 知 $A_{2}=O$ 且 $A_{4}$ 亦为正交矩阵，从而 $W^{\perp}$ 为 $\mathcal{A}$-子空间。"
        ),
    },
    "AA-K-0313": {
        "primary": r"在欧氏空间 $V$ 中，定义两个向量的距离为 $d(\alpha,\beta)=|\alpha-\beta|$，由此可建立点到子空间的最小距离（正交投影）与线性方程组最小二乘解的几何刻画。",
    },
    "AA-K-0315": {
        "secondary": (
            r"**解答.** 必要性：由于 $\beta-\gamma\perp W$ 且 $\gamma-\delta\in W$，由勾股定理得 $|\beta-\delta|^{2}=|\beta-\gamma|^{2}+|\gamma-\delta|^{2}\geq|\beta-\gamma|^{2}$，即 $|\beta-\gamma|\leq|\beta-\delta|$。"
            "\n"
            r"充分性：取 $\delta_{0}\in W$ 使 $\beta-\delta_{0}\perp W$，由已知 $|\beta-\gamma|\leq|\beta-\delta_{0}|$；另一方面由必要性有 $|\beta-\delta_{0}|\leq|\beta-\gamma|$，故 $|\beta-\delta_{0}|=|\beta-\gamma|$。由 $|\beta-\gamma|^{2}=|\beta-\delta_{0}|^{2}+|\delta_{0}-\gamma|^{2}$ 得 $\gamma=\delta_{0}$，于是 $\beta-\gamma\perp W$。 $\square$"
            "\n\n"
            r"**应用（最小二乘法）**：欲使实方程组 $A_{s\times n}x=b$ 的残差 $|Ax_{0}-b|$ 最小，等价于 $Ax_{0}-b\perp L(\alpha_{1},\dots,\alpha_{n})$（$\alpha_{i}$ 为 $A$ 的列向量），即"
            "\n"
            r"$$\alpha_{i}^{T}(Ax_{0}-b)=0\;(1\leq i\leq n) \Longleftrightarrow \begin{pmatrix} \alpha_{1}^{T} \\ \vdots \\ \alpha_{n}^{T} \end{pmatrix}(Ax_{0}-b)=0 \Longleftrightarrow A^{T}Ax_{0}=A^{T}b.$$"
            "\n"
            r"由于 $r(A^{T}A)\leq r(A^{T}A,A^{T}b)=r(A^{T}(A,b))\leq r(A^{T})=r(A)=r(A^{T}A)$，法方程 $A^{T}Ax=A^{T}b$ 总有解。"
        ),
    },
    "AA-K-0316": {
        "secondary": (
            r"内积公理："
            "\n"
            r"(1) 共轭对称性：$(\alpha,\beta)=\overline{(\beta,\alpha)}$；"
            "\n"
            r"(2) 第一变元线性性：$(k\alpha,\beta)=k(\alpha,\beta)$，以及 $(\alpha+\beta,\gamma)=(\alpha,\gamma)+(\beta,\gamma)$；"
            "\n"
            r"(3) 正定性：$(\alpha,\alpha)$ 为非负实数，且 $(\alpha,\alpha)=0 \iff \alpha=0$（其中 $\alpha,\beta,\gamma\in V,\; k\in\mathbb{C}$）。"
            "\n\n"
            r"常见例子是在 $\mathbb{C}^{n}$ 中对行向量 $\alpha=(a_{1},\dots,a_{n}),\; \beta=(b_{1},\dots,b_{n})$ 定义标准内积 $(\alpha,\beta)=\alpha\overline{\beta}^{T}=a_{1}\overline{b_{1}}+a_{2}\overline{b_{2}}+\cdots+a_{n}\overline{b_{n}}$。"
            r"在 $n$ 维酉空间 $V$ 的基 $\alpha_{1},\dots,\alpha_{n}$ 下，设 $\alpha=\sum x_{i}\alpha_{i},\; \beta=\sum y_{j}\alpha_{j}$，则 $(\alpha,\beta)=\sum_{i,j=1}^{n}x_{i}\overline{y_{j}}(\alpha_{i},\alpha_{j})=x^{T}A\overline{y}$，其中 $A=\bigl((\alpha_{i},\alpha_{j})\bigr)$。"
            "\n\n"
            r"**补充性质**："
            "\n"
            r"1. 第二变元共轭线性：$(\alpha,k\beta)=\overline{k}(\alpha,\beta)$，$(\alpha,\beta+\gamma)=(\alpha,\beta)+(\alpha,\gamma)$；"
            "\n"
            r"2. 向量长度：$|\alpha|=\sqrt{(\alpha,\alpha)}$；"
            "\n"
            r"3. Cauchy–Bunyakovsky 不等式：$|(\alpha,\beta)|\leq|\alpha||\beta|$。"
            r"（证明：对任意 $t\in\mathbb{C}$，$(\alpha+t\beta,\alpha+t\beta)=(\alpha,\alpha)+t(\beta,\alpha)+\overline{t}(\alpha,\beta)+t\overline{t}(\beta,\beta)\geq 0$；当 $\beta\neq 0$ 时取 $t=-\frac{(\alpha,\beta)}{(\beta,\beta)}$，代入化简得 $(\alpha,\alpha)-\frac{|(\alpha,\beta)|^{2}}{(\beta,\beta)}\geq 0$，即 $|(\alpha,\beta)|^{2}\leq(\alpha,\alpha)(\beta,\beta)$。）"
            "\n\n"
            r"**酉矩阵**：复方阵 $A$ 若满足 $A^{H}A=\overline{A}^{T}A=E$，则称 $A$ 为酉矩阵。酉矩阵的列（行）向量构成 $\mathbb{C}^{n}$ 的标准正交基；酉矩阵的乘积与逆仍为酉矩阵；特征值模长皆为 $1$（虚特征值不一定成对出现，如 $\operatorname{diag}(1,i)$），行列式模长为 $1$；酉空间中任意两组标准正交基的过渡矩阵皆为酉矩阵。 $\square$"
        ),
    },
    "AA-K-0319": {
        "primary": (
            r"(1) 酉变换的乘积仍然是酉变换；酉变换的逆仍然是酉变换；"
            "\n"
            r"(2) 酉变换的特征值模长为 $1$，其实特征值只有 $\pm 1$，但虚特征值不一定成对出现；"
            "\n"
            r"(3) 已知 $\mathcal{A}$ 是有限维酉空间 $V$ 上的酉变换，如果子空间 $W$ 是 $\mathcal{A}$-不变子空间，则 $W^{\perp}$ 也是 $\mathcal{A}$-不变子空间。"
            "\n\n"
            r"对应实对称矩阵，定义：若 $n$ 阶复矩阵 $A$ 满足 $\overline{A}^{T}=A$（即 $A^{H}=A$），则称 $A$ 为埃尔米特（Hermite）矩阵。"
        ),
    },
    "AA-K-0320": {
        "primary": (
            r"设 $A=(a_{ij})$ 是一个 $n$ 阶埃尔米特矩阵（即 $\overline{A}^{T}=A$），则："
            "\n"
            r"(1) $A$ 的特征值都是实数；"
            "\n"
            r"(2) $A$ 的属于不同特征值的特征向量正交；"
            "\n"
            r"(3) $A$ 一定酉相似于一个实对角矩阵，即存在酉矩阵 $C$ 使得 $C^{-1}AC=\overline{C}^{T}AC=B$（实对角阵）；"
            "\n"
            r"(4) 称 $f(x_{1},\dots,x_{n})=\sum_{i,j=1}^{n}a_{ij}\overline{x_{i}}x_{j}=\overline{x}^{T}Ax$ 为埃尔米特二次型，必存在酉变换 $x=Cy$ 使 $f=d_{1}\overline{y_{1}}y_{1}+d_{2}\overline{y_{2}}y_{2}+\cdots+d_{n}\overline{y_{n}}y_{n}\;(d_{i}\in\mathbb{R})$。"
            "\n\n"
            r"相应地，酉空间 $V$ 上满足 $(\mathcal{A}\alpha,\beta)=(\alpha,\mathcal{A}\beta)\;(\forall\alpha,\beta\in V)$ 的线性变换 $\mathcal{A}$ 称为埃尔米特变换。"
        ),
    },
    "AA-K-0321": {
        "primary": (
            r"设 $\mathcal{A}$ 是 $n$ 维酉空间 $V$ 上的埃尔米特变换（对称变换），则："
            "\n"
            r"(1) $\mathcal{A}$ 在任意一组标准正交基下的矩阵为埃尔米特矩阵；"
            "\n"
            r"(2) $\mathcal{A}$ 的特征值都是实数；"
            "\n"
            r"(3) 若 $W$ 是 $\mathcal{A}$-不变子空间，则 $W^{\perp}$ 也是 $\mathcal{A}$-不变子空间；"
            "\n"
            r"(4) $\mathcal{A}$ 的属于不同特征值的特征向量正交；"
            "\n"
            r"(5) $\mathcal{A}$ 在某一组标准正交基下的矩阵为实对角矩阵。"
        ),
    },
    "AA-K-0326": {
        "secondary": (
            r"**解答.** 任取 $\alpha\in W,\; \beta\in W^{\perp}$，因 $W$ 是 $\mathcal{A}$ 的不变子空间，有 $\mathcal{A}\alpha\in W$，从而 $0=(\mathcal{A}\alpha,\beta)=(\alpha,\mathcal{A}^{*}\beta)$，故 $\mathcal{A}^{*}\beta\in W^{\perp}$，即 $W^{\perp}$ 是 $\mathcal{A}^{*}$ 的不变子空间。 $\square$"
            "\n\n"
            r"注. 设 $\mathcal{A}$ 是 $n$ 维酉空间 $V$ 上的线性变换，若 $\mathcal{A}^{*}\mathcal{A}=\mathcal{A}\mathcal{A}^{*}$，则称 $\mathcal{A}$ 是正规变换（正交变换、对称/反称变换、酉变换、埃尔米特/反埃尔米特变换皆为正规变换）。"
            r"相应地，若 $n$ 阶复矩阵 $A$ 满足 $\overline{A}^{T}A=A\overline{A}^{T}$（即 $A^{H}A=AA^{H}$），则称 $A$ 为正规矩阵。"
        ),
    },
    "AA-K-0331": {
        "primary": r"设 $\mathcal{A}$ 是 $n$ 维酉空间 $V$ 上的正规变换，若 $\alpha$ 是 $\mathcal{A}$ 的属于特征值 $\lambda$ 的特征向量，则 $\alpha$ 一定是 $\mathcal{A}^{*}$ 的属于特征值 $\overline{\lambda}$ 的特征向量。",
        "secondary": (
            r"**解答.** 由于 $\mathcal{A}$ 是正规变换，$\mathcal{A}-\lambda\mathcal{E}$ 也是正规变换，根据命题 $8.6.5$ 有"
            "\n"
            r"$$\operatorname{Ker}(\mathcal{A}-\lambda\mathcal{E})=\operatorname{Ker}(\mathcal{A}-\lambda\mathcal{E})^{*}=\operatorname{Ker}(\mathcal{A}^{*}-\overline{\lambda}\mathcal{E}),$$"
            "\n"
            r"即 $\mathcal{A}$ 属于特征值 $\lambda$ 的特征子空间与 $\mathcal{A}^{*}$ 属于特征值 $\overline{\lambda}$ 的特征子空间相等。 $\square$"
        ),
    },
    "AA-K-0332": {
        "primary": r"设 $\mathcal{A}$ 是 $n$ 维酉空间 $V$ 上的正规变换，则存在 $V$ 的一组标准正交基，使得 $\mathcal{A}$ 在该组基下的矩阵为对角矩阵。",
    },
    "AA-P-0590": {
        "secondary": (
            r"**解答.** $(1)$ 反证法：若 $\alpha_{1},\dots,\alpha_{p}$ 线性相关，不妨设 $\alpha_{p}=\sum_{i=1}^{p-1}\lambda_{i}\alpha_{i}$。将正系数归入 $\beta=\sum'\lambda_{i}\alpha_{i}$，非正系数归入 $\gamma=\sum''\lambda_{i}\alpha_{i}$，则 $\alpha_{p}=\beta+\gamma$。"
            r"由 $(\alpha_{p},\alpha)=(\beta,\alpha)+(\gamma,\alpha)>0$ 且 $(\gamma,\alpha)\leq 0$ 知 $\beta\neq 0$；又 $(\beta,\gamma)=\sum'\sum''\lambda_{i}\lambda_{j}(\alpha_{i},\alpha_{j})\geq 0$，从而 $(\alpha_{p},\beta)=(\beta,\beta)+(\beta,\gamma)>0$；但另一方面 $(\alpha_{p},\beta)=\sum'\lambda_{i}(\alpha_{p},\alpha_{i})\leq 0$，矛盾！"
            "\n\n"
            r"$(2)$ 若 $\alpha_{1},\dots,\alpha_{m}\in V$ 两两夹角为钝角，取 $\alpha=-\alpha_{m}$，由 $(1)$ 知 $\alpha_{1},\dots,\alpha_{m-1}$ 线性无关，故 $m-1\leq n \implies m\leq n+1$。"
            "\n\n"
            r"$(3)$ 归纳法：$n=1$ 时显然；设 $n-1$ 维子空间 $W$ 中有两两成钝角的 $\alpha_{1},\dots,\alpha_{n}$，取单位向量 $\beta\in W^{\perp}$，令"
            "\n"
            r"$$\beta,\; \alpha_{1}-t\beta,\; \alpha_{2}-t\beta,\; \dots,\; \alpha_{n}-t\beta.$$"
            "\n"
            r"只需同时满足 $(\beta,\alpha_{i}-t\beta)=-t<0$ 且 $(\alpha_{i}-t\beta,\alpha_{j}-t\beta)=(\alpha_{i},\alpha_{j})+t^{2}<0\;(1\leq i<j\leq n)$。取 $a=\min_{1\leq i<j\leq n}\{-(\alpha_{i},\alpha_{j})\}>0$ 并任取 $t\in(0,\sqrt{a})$，此 $n+1$ 个向量即两两成钝角。 $\square$"
        ),
    },
    "AA-P-0597": {
        "secondary": (
            r"**解答.** 对任意 $\alpha=\sum_{i=1}^{4}x_{i}\varepsilon_{i}\in W^{\perp}$，有 $(\alpha,\alpha_{1})=(\alpha,\alpha_{2})=(\alpha,\alpha_{3})=0$，即"
            "\n"
            r"$$\begin{cases} x_{1}+x_{2}-x_{3}+2x_{4}=0, \\ x_{1}-x_{2}-x_{3}+4x_{4}=0, \\ x_{1}+3x_{2}-x_{3}+8x_{4}=0. \end{cases}$$"
            "\n"
            r"系数矩阵化阶梯形："
            "\n"
            r"$$\begin{pmatrix} 1 & 1 & -1 & 2 \\ 1 & -1 & -1 & 4 \\ 1 & 3 & -1 & 8 \end{pmatrix}\to\begin{pmatrix} 1 & 1 & -1 & 2 \\ 0 & -2 & 0 & 2 \\ 0 & 2 & 0 & 6 \end{pmatrix}\to\begin{pmatrix} 1 & 1 & -1 & 2 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 0 & 1 \end{pmatrix},$$"
            "\n"
            r"得基础解系 $(1,0,1,0)^{T}$，即 $W^{\perp}$ 的标准正交基为 $\frac{1}{\sqrt{2}}(\varepsilon_{1}+\varepsilon_{3})$。"
            "\n\n"
            r"因 $\dim W=4-1=3$，$\alpha_{1},\alpha_{2},\alpha_{3}$ 构成 $W$ 的一组基。施密特正交化："
            "\n"
            r"$$\beta_{1}=\alpha_{1}=\varepsilon_{1}+\varepsilon_{2}-\varepsilon_{3}+2\varepsilon_{4},$$"
            "\n"
            r"$$\beta_{2}=\alpha_{2}-\frac{(\alpha_{2},\beta_{1})}{(\beta_{1},\beta_{1})}\beta_{1}=\alpha_{2}-\frac{9}{7}\beta_{1}=\frac{2}{7}(-\varepsilon_{1}-8\varepsilon_{2}+\varepsilon_{3}+5\varepsilon_{4}),$$"
            "\n"
            r"$$\beta_{3}=\alpha_{3}-\frac{(\alpha_{3},\beta_{1})}{(\beta_{1},\beta_{1})}\beta_{1}-\frac{(\alpha_{3},\beta_{2})}{(\beta_{2},\beta_{2})}\beta_{2}=\alpha_{3}-3\beta_{1}-\frac{8}{13}\cdot\frac{7}{2}\beta_{2}=\frac{8}{13}(-3\varepsilon_{1}+2\varepsilon_{2}+3\varepsilon_{3}+2\varepsilon_{4}).$$"
            "\n"
            r"再单位化，得 $W$ 的一组标准正交基："
            "\n"
            r"$$\eta_{1}=\frac{\beta_{1}}{|\beta_{1}|}=\frac{1}{\sqrt{7}}(\varepsilon_{1}+\varepsilon_{2}-\varepsilon_{3}+2\varepsilon_{4}),\qquad \eta_{2}=\frac{\beta_{2}}{|\beta_{2}|}=\frac{1}{\sqrt{91}}(-\varepsilon_{1}-8\varepsilon_{2}+\varepsilon_{3}+5\varepsilon_{4}),\qquad \eta_{3}=\frac{\beta_{3}}{|\beta_{3}|}=\frac{1}{\sqrt{26}}(-3\varepsilon_{1}+2\varepsilon_{2}+3\varepsilon_{3}+2\varepsilon_{4}). \quad \square$$"
        ),
    },
    "AA-P-0600": {
        "secondary": (
            r"**解答.** $(1)$ 由 $A$ 实对称及顺序主子式均大于 $0$ 知 $A$ 正定，双线性性与对称性由迹的性质 $\operatorname{tr}(M^{T})=\operatorname{tr}(M)$ 立得；"
            r"令 $A=C^{T}C$（$C$ 可逆），记 $Y=CX=(y_{ij})$，则 $(X,X)=\operatorname{tr}(Y^{T}Y)=\sum_{i,j=1}^{2}y_{ij}^{2}\geq 0$，且等号成立当且仅当 $Y=O \iff X=O$，故为内积。"
            "\n\n"
            r"$(2)$ 取标准基 $E_{11},E_{12},E_{21},E_{22}$，算得"
            "\n"
            r"$$\mathcal{A}(E_{11})=\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix},\quad \mathcal{A}(E_{12})=\begin{pmatrix} -1 & -1 \\ 0 & 1 \end{pmatrix},\quad \mathcal{A}(E_{21})=\begin{pmatrix} 1 & 0 \\ 1 & -1 \end{pmatrix}=\mathcal{A}(E_{11})-\mathcal{A}(E_{12}),\quad \mathcal{A}(E_{22})=-\mathcal{A}(E_{11}).$$"
            "\n"
            r"故 $\mathcal{A}(E_{11}),\mathcal{A}(E_{12})$ 是 $\operatorname{Im}\mathcal{A}$ 的一组基。正交化："
            "\n"
            r"$$B_{1}=\mathcal{A}(E_{11})=\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix},\qquad B_{2}=\mathcal{A}(E_{12})-\frac{(\mathcal{A}(E_{12}),B_{1})}{(B_{1},B_{1})}B_{1}=\begin{pmatrix} -1 & -1 \\ 0 & 1 \end{pmatrix}+\frac{1}{3}\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}=\frac{1}{3}\begin{pmatrix} -3 & -4 \\ 1 & 3 \end{pmatrix}.$$"
            "\n"
            r"又 $(B_{1},B_{1})=3,\; (B_{2},B_{2})=\frac{5}{3}$，单位化得标准正交基"
            "\n"
            r"$$C_{1}=\frac{B_{1}}{\sqrt{(B_{1},B_{1})}}=\frac{\sqrt{3}}{3}\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix},\qquad C_{2}=\frac{B_{2}}{\sqrt{(B_{2},B_{2})}}=\frac{\sqrt{15}}{15}\begin{pmatrix} -3 & -4 \\ 1 & 3 \end{pmatrix}. \quad \square$$"
        ),
    },
    "AA-P-0605": {
        "primary": r"（判断题）正交变换在任意一组基下的矩阵为正交矩阵。（答案：错；仅在标准正交基下矩阵才为正交矩阵。）",
    },
    "AA-P-0610": {
        "secondary": (
            r"**解答.** $(1)$ 由 $V=V_{1}\oplus V_{1}^{\perp}=V_{2}\oplus V_{2}^{\perp}$，对任意 $v_{1}\in V_{1},\; v_{2}\in V_{2}$，设 $v_{1}=u_{1}+u_{2}\;(u_{1}\in V_{2},u_{2}\in V_{2}^{\perp})$ 及 $v_{2}=w_{1}+w_{2}\;(w_{1}\in V_{1},w_{2}\in V_{1}^{\perp})$，则 $v_{1}-\sigma_{2}(v_{1})=u_{2}\in V_{2}^{\perp}$，且 $v_{2}-\sigma_{1}(v_{2})=w_{2}\in V_{1}^{\perp}$。"
            "\n\n"
            r"$(2)$ 设 $\lambda$ 为 $\sigma_{2}\sigma_{1}|_{V_{2}}$ 的任一特征值，$\alpha\in V_{2}$ 为对应特征向量（$\alpha\neq 0$）。分拆 $\alpha=\beta+\gamma\;(\beta\in V_{1},\gamma\in V_{1}^{\perp})$，则 $\sigma_{2}(\beta)=\sigma_{2}\sigma_{1}(\alpha)=\lambda(\beta+\gamma)$。"
            r"由 $(1)$ 知 $\beta-\sigma_{2}(\beta)\in V_{2}^{\perp}$，故 $\bigl((1-\lambda)\beta-\lambda\gamma,\; \beta+\gamma\bigr)=0$。"
            r"结合 $(\beta,\gamma)=0$ 化简得 $(1-\lambda)(\beta,\beta)=\lambda(\gamma,\gamma)$。"
            r"若 $\gamma=0$，则 $\alpha=\beta\in V_{1}\cap V_{2}=\{0\}$，矛盾，故 $\gamma\neq 0$，于是 $\lambda\neq 1$ 且"
            "\n"
            r"$$\frac{\lambda}{1-\lambda}=\frac{(\beta,\beta)}{(\gamma,\gamma)}\geq 0 \implies 0\leq\lambda<1. \quad \square$$"
        ),
    },
    "AA-P-0613": {
        "primary": r"已知 $\mathcal{A}$ 是 $n$ 维欧氏空间 $V$ 上的一个线性变换，证明 $\mathcal{A}$ 为镜面反射的充要条件是：在 $V$ 的任意一组标准正交基下，$\mathcal{A}$ 的矩阵均形如 $E-2\delta\delta^{T}$（其中 $\delta\in\mathbb{R}^{n}$ 为单位列向量）。",
        "secondary": (
            r"**解答.** 必要性. 若 $\mathcal{A}$ 是镜面反射，存在单位向量 $\eta\in V$ 使 $\mathcal{A}\alpha=\alpha-2(\alpha,\eta)\eta\;(\forall\alpha\in V)$。"
            r"将 $\eta$ 扩为标准正交基 $\eta,\eta_{2},\dots,\eta_{n}$，由 $\mathcal{A}\eta=-\eta$ 且 $\mathcal{A}\eta_{i}=\eta_{i}\;(i=2,\dots,n)$ 知 $\mathcal{A}$ 在该基下的矩阵为"
            "\n"
            r"$$A=\operatorname{diag}\{-1,1,\dots,1\}=E-2E_{11}=E-2\varepsilon_{1}\varepsilon_{1}^{T}.$$"
            "\n"
            r"对任意标准正交基 $\alpha_{1},\dots,\alpha_{n}$，过渡矩阵 $T$ 正交，故 $\mathcal{A}$ 在该基下的矩阵为 $B=T^{T}AT=E-2(T^{T}\varepsilon_{1})(T^{T}\varepsilon_{1})^{T}=E-2\delta\delta^{T}$，其中 $\delta=T^{T}\varepsilon_{1}$ 为单位向量。"
            "\n\n"
            r"充分性. 任取标准正交基 $\alpha_{1},\dots,\alpha_{n}$，设 $\mathcal{A}$ 在此基下矩阵为 $A=E-2\delta\delta^{T}\;(\delta^{T}\delta=1)$。因 $\delta\delta^{T}$ 特征值为 $1$（$1$ 重）和 $0$（$n-1$ 重），故实对称阵 $A$ 特征值为 $-1$（$1$ 重）和 $1$（$n-1$ 重），存在正交阵 $T$ 使 $T^{T}AT=\operatorname{diag}\{-1,1,\dots,1\}$。"
            r"令 $(\beta_{1},\dots,\beta_{n})=(\alpha_{1},\dots,\alpha_{n})T$，则在标准正交基 $\beta_{1},\dots,\beta_{n}$ 下 $\mathcal{A}\beta_{1}=-\beta_{1}$ 且 $\mathcal{A}\beta_{i}=\beta_{i}\;(i=2,\dots,n)$，对任意 $\alpha=\sum_{i=1}^{n}k_{i}\beta_{i}$ 即有 $\mathcal{A}\alpha=\alpha-2k_{1}\beta_{1}=\alpha-2(\alpha,\beta_{1})\beta_{1}$，即镜面反射。 $\square$"
        ),
    },
    "AA-P-0618": {
        "secondary": (
            r"**解答.** 设 $\alpha=(\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n})x,\; \beta=(\varepsilon_{1},\varepsilon_{2},\dots,\varepsilon_{n})y$，则 $\mathcal{A}\alpha=(\varepsilon_{1},\dots,\varepsilon_{n})Ax$，$\mathcal{A}\beta=(\varepsilon_{1},\dots,\varepsilon_{n})Ay$。"
            r"于是"
            "\n"
            r"$$\mathcal{A}\text{ 为对称变换}\Longleftrightarrow \forall\alpha,\beta\in V,\;(\mathcal{A}\alpha,\beta)=(\alpha,\mathcal{A}\beta) \Longleftrightarrow \forall x,y\in\mathbb{R}^{n},\;(Ax)^{T}Gy=x^{T}G(Ay)$$"
            "\n"
            r"$$\Longleftrightarrow \forall x,y\in\mathbb{R}^{n},\; x^{T}(A^{T}G)y=x^{T}(GA)y \Longleftrightarrow A^{T}G=GA. \quad \square$$"
        ),
    },
    "AA-P-0622": {
        "primary": (
            r"设 $x_{0}$ 是 $n$ 维欧氏空间 $V$ 中的非零向量，$k$ 为非零实数，定义线性变换"
            "\n"
            r"$$\mathcal{A}(x)=x+k(x,x_{0})x_{0},\qquad \forall x\in V,$$"
            "\n"
            r"其中 $(\cdot,\cdot)$ 表示 $V$ 上的内积，证明："
            "\n"
            r"(1) $\mathcal{A}$ 为 $V$ 上的一个对称变换；"
            "\n"
            r"(2) $\mathcal{A}$ 为 $V$ 上的正交变换的充要条件是 $k=-\frac{2}{(x_{0},x_{0})}$。"
        ),
        "secondary": (
            r"**解答.** $(1)$ 对任意 $x,y\in V$，有 $(\mathcal{A}(x),y)=(x,y)+k(x,x_{0})(x_{0},y)=(x,y)+k(y,x_{0})(x,x_{0})=(x,\mathcal{A}(y))$，故 $\mathcal{A}$ 为对称变换。"
            "\n\n"
            r"$(2)$ 对任意 $x,y\in V$，有"
            "\n"
            r"$$(\mathcal{A}(x),\mathcal{A}(y))=\bigl(x+k(x,x_{0})x_{0},\; y+k(y,x_{0})x_{0}\bigr)=(x,y)+k(x,x_{0})(y,x_{0})\bigl(2+k(x_{0},x_{0})\bigr). \tag{8.7}$$"
            "\n"
            r"充分性：当 $k=-\frac{2}{(x_{0},x_{0})}$ 时，由 $(8.7)$ 式得 $(\mathcal{A}(x),\mathcal{A}(y))=(x,y)$，故 $\mathcal{A}$ 为正交变换。"
            "\n"
            r"必要性：若 $\mathcal{A}$ 为正交变换，将 $x=y=x_{0}$ 代入 $(8.7)$ 式得 $k(x_{0},x_{0})^{2}\bigl(2+k(x_{0},x_{0})\bigr)=0$。因 $k\neq 0$ 且 $(x_{0},x_{0})>0$，必有 $k=-\frac{2}{(x_{0},x_{0})}$。 $\square$"
        ),
    },
    "AA-P-0630": {
        "primary": (
            r"设欧氏空间 $V=\{ax^{2}+bx+c\mid a,b,c\in\mathbb{R}\}$ 上的内积为"
            "\n"
            r"$$(f,g)=\int_{0}^{1}f(x)g(x)\,dx.$$"
            "\n"
            r"定义线性变换 $\mathcal{A}(f(x))=f(1-x)$，证明 $\mathcal{A}^{*}=\mathcal{A}$ 并求 $\mathcal{A}^{*}$ 在基 $1,x,x^{2}$ 下的矩阵。"
        ),
        "secondary": (
            r"**解答.** 对任意 $f(x),g(x)\in V$，作换元 $t=1-x$ 得"
            "\n"
            r"$$\bigl(\mathcal{A}(f(x)),g(x)\bigr)=\int_{0}^{1}f(1-x)g(x)\,dx=\int_{0}^{1}f(t)g(1-t)\,dt=\bigl(f(x),\mathcal{A}(g(x))\bigr).$$"
            "\n"
            r"这说明 $\mathcal{A}$ 是 $V$ 上的对称变换，因此 $\mathcal{A}^{*}=\mathcal{A}$。"
            r"又 $\mathcal{A}(1)=1,\; \mathcal{A}(x)=1-x,\; \mathcal{A}(x^{2})=(1-x)^{2}=1-2x+x^{2}$，故 $\mathcal{A}^{*}$ 在基 $1,x,x^{2}$ 下的矩阵为"
            "\n"
            r"$$A=\begin{pmatrix} 1 & 1 & 1 \\ 0 & -1 & -2 \\ 0 & 0 & 1 \end{pmatrix}. \quad \square$$"
        ),
    },

    # ======================== Chapter 1 Deep Audit Fixes ========================
    "AA-K-0005": {
        "secondary": (
            r"**解答.** 显然本原多项式 $qx-p$ 整除 $f(x)$，设 $f(x)=(qx-p)g(x)$，则 $g(x)$ 是一个整系数多项式。"
            r"不妨设 $g(x)=b_{n-1}x^{n-1}+\cdots+b_{1}x+b_{0}$，比较首末项系数得 $qb_{n-1}=a_{n},\; -pb_{0}=a_{0}$，从而 $p\mid a_{0},\; q\mid a_{n}$。 $\square$"
            "\n\n"
            r"注. $p\mid a_{0},\; q\mid a_{n}$ 是 $\frac{p}{q}$ 为 $f(x)$ 有理根的必要非充分条件；进一步将 $x=\pm 1$ 代入 $f(x)=(qx-p)g(x)$ 即得定理 $1.2.3$（$p+q\mid f(-1)$ 且 $p-q\mid f(1)$）。"
        ),
    },
    "AA-K-0023": {
        "primary": (
            r"对于三角函数形式的复数 $z_{1}=r_{1}(\cos\alpha+i\sin\alpha),\; z_{2}=r_{2}(\cos\beta+i\sin\beta)$，有"
            "\n"
            r"$$z_{1}z_{2}=r_{1}r_{2}\bigl(\cos(\alpha+\beta)+i\sin(\alpha+\beta)\bigr).$$"
            "\n\n---\n\n"
            r"**【附：直接推论】**"
            "\n\n"
            r"- **推论 1.7-1（De Moivre 公式）**：$\bigl[r(\cos\theta+i\sin\theta)\bigr]^{n}=r^{n}(\cos n\theta+i\sin n\theta)$。"
            "\n\n"
            r"- **推论 1.7-2**：$x^{n}-a^{n}\;(a>0)$ 在 $\mathbb{R}[x]$ 上的标准分解式为："
            "\n"
            r"  ① 当 $n=2m+1$ 时，$x^{2m+1}-a^{2m+1}=(x-a)\prod_{k=1}^{m}\left(x^{2}-2ax\cos\frac{2k\pi}{2m+1}+a^{2}\right)$；"
            "\n"
            r"  ② 当 $n=2m$ 时，$x^{2m}-a^{2m}=(x-a)(x+a)\prod_{k=1}^{m-1}\left(x^{2}-2ax\cos\frac{k\pi}{m}+a^{2}\right)$。"
            "\n\n"
            r"- **推论 1.7-3**：$x^{n}+a^{n}\;(a>0)$ 在 $\mathbb{R}[x]$ 上的标准分解式为："
            "\n"
            r"  ① 当 $n=2m+1$ 时，$x^{2m+1}+a^{2m+1}=(x+a)\prod_{k=0}^{m-1}\left[x^{2}-2ax\cos\frac{(2k+1)\pi}{2m+1}+a^{2}\right]$；"
            "\n"
            r"  ② 当 $n=2m$ 时，$x^{2m}+a^{2m}=\prod_{k=0}^{m-1}\left[x^{2}-2ax\cos\frac{(2k+1)\pi}{2m}+a^{2}\right]$。"
        ),
    },
    "AA-K-0028": {
        "primary": (
            r"已知 $f(x)$ 是一个次数大于 $0$ 的多项式，则："
            "\n"
            r"(1) 如果不可约多项式 $p(x)$ 是 $f(x)$ 的 $k\;(k\geq 1)$ 重因式，则它是 $f'(x)$ 的 $k-1$ 重因式；"
            "\n"
            r"(2) 如果不可约多项式 $p(x)$ 是 $f(x)$ 的 $k\;(k\geq 1)$ 重因式，则它是 $f(x),f'(x),\dots,f^{(k-1)}(x)$ 的公因式，但不是 $f^{(k)}(x)$ 的因式；"
            "\n"
            r"(3) $x_{0}$ 是 $f(x)$ 的 $k$ 重根的充要条件是 $f(x_{0})=f'(x_{0})=\cdots=f^{(k-1)}(x_{0})=0$ 而 $f^{(k)}(x_{0})\neq 0$；"
            "\n"
            r"(4) 不可约多项式 $p(x)$ 是 $f(x)$ 的重因式的充要条件为 $p(x)$ 是 $f(x)$ 与 $f'(x)$ 的公因式；"
            "\n"
            r"(5) 多项式 $f(x)$ 无重因式的充分必要条件是 $f(x)$ 与 $f'(x)$ 互素，即 $(f(x),f'(x))=1$；"
            "\n"
            r"(6) $\dfrac{f(x)}{(f(x),f'(x))}$ 是 $f(x)$ 的所有首一不可约因式（重数均降为 $1$）乘积的常数倍。"
        ),
    },
    "AA-P-0007": {
        "secondary": (
            r"**解答.** 反证法：记 $c=c_{1}+c_{2}$，若 $c\in\mathbb{Q}$，则由 $0=f(c_{2})=f(c-c_{1})$ 可知 $c_{1}$ 是 $g(x)\stackrel{\text{def}}{=}f(c-x)\in\mathbb{Q}[x]$ 的复根，"
            r"故 $f(x)$ 与 $g(x)$ 在复数域上不互素，进而在有理数域上也不互素。"
            r"结合 $f(x)$ 在 $\mathbb{Q}$ 上不可约，有 $f(x)\mid g(x)$。"
            r"又 $\partial(f)=\partial(g)=n$ 为奇数，两者首项系数互为相反数，必有 $g(x)=-f(x)$，即 $f(c-x)=-f(x)$。"
            r"令 $x=\frac{c}{2}$ 得 $f\left(\frac{c}{2}\right)=0$，故 $f(x)$ 在 $\mathbb{Q}$ 上有一次因式 $x-\frac{c}{2}$，与 $n>1$ 且 $f(x)$ 在 $\mathbb{Q}$ 上不可约矛盾。所以 $c_{1}+c_{2}\notin\mathbb{Q}$。 $\square$"
        ),
    },
    "AA-P-0010": {
        "secondary": (
            r"**解答.** 由于 $f(x)$ 为整系数多项式，故 $f(i)$ 的实部与虚部均为整数，设 $f(i)=a+bi\;(a,b\in\mathbb{Z})$，则"
            "\n"
            r"$$f(-i)=\overline{f(i)}=\overline{a+bi}=a-bi.$$"
            "\n"
            r"因此 $f(i)f(-i)=a^{2}+b^{2}\in\mathbb{Z}$。又由 $\frac{5}{11}$ 是 $f(x)$ 的根得 $(11x-5)\mid f(x)$，因 $11x-5$ 为本原多项式，故存在整系数多项式 $g(x)$ 使 $f(x)=(11x-5)g(x)$。"
            r"代入 $x=\pm i$ 得"
            "\n"
            r"$$f(i)f(-i)=(11i-5)(-11i-5)g(i)g(-i)=146g(i)g(-i),$$"
            "\n"
            r"同理 $g(i)g(-i)\in\mathbb{Z}$，于是 $146\mid f(i)f(-i)$。 $\square$"
        ),
    },
    "AA-P-0014": {
        "secondary": (
            r"**解答.** $(1)$ 取素数 $p=2$，由 Eisenstein 判别法立得 $x^{n}+2$ 在 $\mathbb{Q}$ 上不可约。"
            "\n"
            r"$(2)$ 三次整系数多项式在 $\mathbb{Q}$ 上可约等价于有有理根；依次检验 $\pm 1,\pm 2$ 皆非根，故不可约。"
            "\n"
            r"$(3)$ 令 $x=y-1$，得 $y^{5}-5y^{4}+15y^{3}-25y^{2}+20y-5$，取 $p=5$ 由 Eisenstein 判别法知其在 $\mathbb{Q}$ 上不可约。"
            "\n"
            r"$(4)$ 因 $p\geq 3$ 为奇素数，令 $x=y-1$ 得 $(y-1)^{p}+p(y-1)^{2}+1=y^{p}+pf(y)+p$（其中 $f(y)\in\mathbb{Z}[y]$ 次数 $<p$ 且常数项为 $0$），由 Eisenstein 判别法知不可约。"
            "\n"
            r"$(5)$ 令 $x=y+1$，得 $(y+1)^{4}-2(y+1)^{3}+2(y+1)-3=y^{4}+2y^{3}-2$，取 $p=2$ 由 Eisenstein 判别法知不可约。"
            "\n"
            r"$(6)$ $\pm 1$ 均不是 $x^{4}-5x+1$ 的根，故无有理一次因式。若可分解为两个二次整系数多项式之积，必形如 $(x^{2}+ax+1)(x^{2}+bx+1)$ 或 $(x^{2}+ax-1)(x^{2}+bx-1)\;(a,b\in\mathbb{Z})$："
            r"前者比较 $x^{3}$ 与 $x$ 系数得 $a+b=0$ 且 $a+b=-5$，矛盾；后者比较得 $a+b=0$ 且 $-(a+b)=-5$，仍矛盾（或同理消去即得无整数解），故在 $\mathbb{Q}$ 上不可约。"
            "\n"
            r"$(7)$ 注意到 $x^{p-1}+x^{p-2}+\cdots+x+1=\dfrac{x^{p}-1}{x-1}$，令 $x=y+1$ 得"
            "\n"
            r"$$\frac{(y+1)^{p}-1}{y}=y^{p-1}+C_{p}^{1}y^{p-2}+\cdots+C_{p}^{p-2}y+p=y^{p-1}+pf(y)+p,$$"
            "\n"
            r"其中 $f(y)\in\mathbb{Z}[y]$，且 $p$ 整除所有低次项系数而 $p^{2}\nmid p$，由 Eisenstein 判别法知其不可约。 $\square$"
        ),
    },
    "AA-P-0022": {
        "primary": (
            r"已知 $f(x)=x^{4}+3x-2,\; g(x)=3x^{3}-x^{2}-7x+4$，求 $(f(x),g(x))$，并找出一组 $u(x),v(x)$ 使得 $u(x)f(x)+v(x)g(x)=(f(x),g(x))$。"
            "\n"
            r"答案：$(f(x),g(x))=x^{2}+x-1$。"
        ),
        "secondary": (
            r"可通过辗转相除法求得最大公因式 $(f(x),g(x))=x^{2}+x-1$ 及对应 Bézout 系数 $u(x),v(x)$。"
            "\n\n"
            r"**补充（利用标准分解式求 $(f,g)$ 与 $[f,g]$）**：设 $f(x),g(x)$ 在 $P[x]$ 中的标准分解式为"
            "\n"
            r"$$f(x)=cp_{1}^{r_{1}}(x)p_{2}^{r_{2}}(x)\cdots p_{s}^{r_{s}}(x),\qquad g(x)=dp_{1}^{t_{1}}(x)p_{2}^{t_{2}}(x)\cdots p_{s}^{t_{s}}(x),$$"
            "\n"
            r"其中 $p_{1}(x),\dots,p_{s}(x)$ 为两两互异的首一不可约多项式，$r_{i},t_{i}\geq 0$ 不同时为 $0$，则"
            "\n"
            r"$$(f(x),g(x))=\prod_{i=1}^{s}p_{i}^{\min\{r_{i},t_{i}\}}(x),\qquad [f(x),g(x)]=\prod_{i=1}^{s}p_{i}^{\max\{r_{i},t_{i}\}}(x).$$"
        ),
    },
    "AA-P-0023": {
        "secondary": (
            r"**解答.** 当 $f(x)$ 或 $g(x)$ 为常数时，结论显然成立。下面假设 $\partial(f),\partial(g)>0$，由因式分解定理设"
            "\n"
            r"$$f(x)=cp_{1}^{r_{1}}(x)p_{2}^{r_{2}}(x)\cdots p_{s}^{r_{s}}(x),\qquad g(x)=dp_{1}^{t_{1}}(x)p_{2}^{t_{2}}(x)\cdots p_{s}^{t_{s}}(x),$$"
            "\n"
            r"其中 $c,d$ 为首项系数，$p_{1}(x),\dots,p_{s}(x)$ 为两两互异的首一不可约多项式，$r_{i},t_{i}\;(i=1,\dots,s)$ 是不同时为 $0$ 的非负整数。于是"
            "\n"
            r"$$f^{n}(x)=c^{n}p_{1}^{nr_{1}}(x)p_{2}^{nr_{2}}(x)\cdots p_{s}^{nr_{s}}(x),\qquad g^{n}(x)=d^{n}p_{1}^{nt_{1}}(x)p_{2}^{nt_{2}}(x)\cdots p_{s}^{nt_{s}}(x),$$"
            "\n"
            r"从而 $(f^{n}(x),g^{n}(x))=\prod_{i=1}^{s}p_{i}^{\min\{nr_{i},nt_{i}\}}(x)=\left[\prod_{i=1}^{s}p_{i}^{\min\{r_{i},t_{i}\}}(x)\right]^{n}=(f(x),g(x))^{n}$。 $\square$"
        ),
    },
    "AA-P-0024": {
        "primary": (
            r"设 $f(x),g(x)$ 都是数域 $P$ 上的首一多项式，且存在正整数 $k$，满足 $(f^{k},g^{k+1})=(f^{k+1},g^{k})$。证明：对任意正整数 $m,n$，有"
            "\n"
            r"$$(f^{m},g^{n})=(f^{n},g^{m}).$$"
        ),
        "secondary": (
            r"**解答.** 当 $f(x)=1$ 或 $g(x)=1$ 时，结论显然成立。下面假设 $\partial(f),\partial(g)>0$，设标准分解式为"
            "\n"
            r"$$f(x)=p_{1}^{r_{1}}(x)p_{2}^{r_{2}}(x)\cdots p_{s}^{r_{s}}(x),\qquad g(x)=p_{1}^{t_{1}}(x)p_{2}^{t_{2}}(x)\cdots p_{s}^{t_{s}}(x),$$"
            "\n"
            r"其中 $p_{1}(x),\dots,p_{s}(x)$ 为数域 $P$ 上两两互异的首一不可约多项式，$r_{i},t_{i}$ 是不同时为 $0$ 的非负整数。"
            r"由 $(f^{k},g^{k+1})=(f^{k+1},g^{k})$ 对比各不可约因式重数得 $\min\{kr_{i},(k+1)t_{i}\}=\min\{(k+1)r_{i},kt_{i}\}\;(i=1,\dots,s)$。"
            r"分 $r_{i}>t_{i}$、$r_{i}<t_{i}$ 与 $r_{i}=t_{i}$ 检验即知必有 $r_{i}=0$ 或 $t_{i}=0$ 或 $r_{i}=t_{i}$，从而对任意正整数 $m,n$ 都有 $\min\{mr_{i},nt_{i}\}=\min\{nr_{i},mt_{i}\}$。于是 $(f^{m},g^{n})=(f^{n},g^{m})$。 $\square$"
        ),
    },
    "AA-P-0027": {
        "secondary": (
            r"**解答.** 充分性显然。必要性：当 $f(x)$ 或 $g(x)$ 为常数时结论显然；当 $\partial(f),\partial(g)>0$ 时，设"
            "\n"
            r"$$f(x)=cp_{1}^{r_{1}}(x)p_{2}^{r_{2}}(x)\cdots p_{s}^{r_{s}}(x),\qquad g(x)=dp_{1}^{t_{1}}(x)p_{2}^{t_{2}}(x)\cdots p_{s}^{t_{s}}(x),$$"
            "\n"
            r"其中 $p_{1}(x),\dots,p_{s}(x)$ 为两两互异的首一不可约多项式，$r_{i},t_{i}$ 是不同时为 $0$ 的非负整数。"
            r"比较 $f^{m}(x)$ 与 $g^{m}(x)$ 中各不可约因式的次数，由 $g^{m}(x)\mid f^{m}(x)$ 得 $mt_{i}\leq mr_{i}\;(i=1,\dots,s)$，即 $t_{i}\leq r_{i}$，故 $g(x)\mid f(x)$。 $\square$"
            "\n\n"
            r"注. 本题其实也是例题 $1.4.7$ 的推论。"
        ),
    },
    "AA-P-0038": {
        "secondary": (
            r"**解答.** 必要性. 设 $f(x)=q^{k}(x)$（$q(x)$ 为首一不可约多项式）。若 $(f(x),g(x))\neq 1$，则存在次数 $>0$ 的公因式 $d(x)$，取 $d(x)$ 的首一不可约因式 $p(x)$，则 $p(x)\mid q^{k}(x)$ 且 $p(x)\mid g(x)$，由不可约性得 $p(x)=q(x)$，从而 $q(x)\mid g(x)$，故 $f(x)=q^{k}(x)\mid g^{k}(x)$。"
            "\n\n"
            r"充分性. 反证法：若 $f(x)$ 不是不可约多项式的方幂，则可设 $f(x)=p_{1}^{k_{1}}(x)p_{2}^{k_{2}}(x)f_{1}(x)$，其中 $p_{1}(x),p_{2}(x)$ 为不同首一不可约多项式，$k_{1},k_{2}\geq 1$ 且 $p_{1}(x)\nmid f_{1}(x),\; p_{2}(x)\nmid f_{1}(x)$。"
            r"取 $g(x)=p_{1}(x)$，则 $(f(x),g(x))=p_{1}(x)\neq 1$，但对任意正整数 $m$ 均有 $p_{2}(x)\nmid p_{1}^{m}(x)$，故 $f(x)\nmid g^{m}(x)$，矛盾！因此 $f(x)$ 必为某不可约多项式的方幂。 $\square$"
        ),
    },
    "AA-P-0039": {
        "secondary": (
            r"**解答.** 必要性. 设 $f(x)=p^{k}(x)$（$p(x)$ 为首一不可约多项式）。由 $f(x)\mid g(x)h(x)$，若 $p(x)\mid h(x)$ 则 $f(x)=p^{k}(x)\mid h^{k}(x)$；若 $p(x)\nmid h(x)$ 则 $(p(x),h(x))=1$，从而 $(f(x),h(x))=1$，由互素性质即得 $f(x)\mid g(x)$。"
            "\n\n"
            r"充分性. 反证法：若 $f(x)$ 至少有两个不同首一不可约因式，设 $f(x)=p_{1}^{k_{1}}(x)p_{2}^{k_{2}}(x)f_{1}(x)\;(k_{1},k_{2}\geq 1,\; p_{1},p_{2}\nmid f_{1})$。"
            r"取 $g(x)=p_{2}^{k_{2}}(x)f_{1}(x),\; h(x)=p_{1}^{k_{1}}(x)$，则 $f(x)\mid g(x)h(x)$，但 $f(x)\nmid g(x)$ 且对一切正整数 $m$ 皆有 $f(x)\nmid h^{m}(x)$，矛盾！故 $f(x)$ 必为不可约多项式的方幂。 $\square$"
        ),
    },
    "AA-P-0040": {
        "secondary": (
            r"**解答.** $(1)$ 取素数 $p=3$，由于 $3\nmid 1,\; 3\mid 3,\; 3\mid 3$ 且 $3^{2}\nmid 3$，由 Eisenstein 判别法知 $f(x)$ 在 $\mathbb{Q}$ 上不可约。"
            "\n"
            r"$(2)$ 对任意 $g(x)\in\mathbb{Q}[x]$，作带余除法 $g(x)=q(x)f(x)+r(x)$，其中 $r(x)=b_{0}+b_{1}x+b_{2}x^{2}\in\mathbb{Q}[x]$。"
            r"代入 $x=\alpha$ 并利用 $f(\alpha)=0$ 得 $g(\alpha)=r(\alpha)=b_{0}+b_{1}\alpha+b_{2}\alpha^{2}\in\mathbb{Q}[\alpha]$。"
            "\n"
            r"$(3)$ 对任意 $0\neq\beta=c_{0}+c_{1}\alpha+c_{2}\alpha^{2}\in\mathbb{Q}[\alpha]$，记 $h(x)=c_{0}+c_{1}x+c_{2}x^{2}\in\mathbb{Q}[x]$（非零且次数 $\leq 2<3=\partial(f)$）。"
            r"因 $f(x)$ 在 $\mathbb{Q}$ 上不可约且 $f(x)\nmid h(x)$，故 $(f(x),h(x))=1$，存在 $u(x),v(x)\in\mathbb{Q}[x]$ 使 $u(x)f(x)+v(x)h(x)=1$。"
            r"代入 $x=\alpha$ 得 $v(\alpha)\beta=1$，令 $\gamma=v(\alpha)$，由 $(2)$ 知 $\gamma\in\mathbb{Q}[\alpha]$ 且 $\beta\gamma=1$。 $\square$"
        ),
    },
    "AA-P-0041": {
        "secondary": (
            r"**解答.** 在 $\mathbb{C}[x]$ 上，设 $c=r(\cos\theta+i\sin\theta)$ 为 $x^{n}-1$ 的根，则 $c^{n}=r^{n}(\cos n\theta+i\sin n\theta)=1$，等价于 $r=1,\; \theta=\frac{2k\pi}{n}\;(k\in\mathbb{Z})$。"
            r"记 $\omega=\cos\frac{2\pi}{n}+i\sin\frac{2\pi}{n}$，则 $1,\omega,\omega^{2},\dots,\omega^{n-1}$ 为 $x^{n}-1$ 的全部 $n$ 个互异复根，即 $\mathbb{C}[x]$ 上的标准分解式为"
            "\n"
            r"$$x^{n}-1=(x-1)(x-\omega)(x-\omega^{2})\cdots(x-\omega^{n-1}),$$"
            "\n"
            r"两边约去 $x-1$ 亦得 $x^{n-1}+\cdots+x+1=\prod_{k=1}^{n-1}(x-\omega^{k})$。"
            "\n\n"
            r"注意到对 $1\leq k\leq n-1$ 有 $\omega^{k}\omega^{n-k}=\omega^{n}=1$，即 $\omega^{n-k}=\overline{\omega^{k}}$，于是"
            "\n"
            r"$$(x-\omega^{k})(x-\omega^{n-k})=(x-\omega^{k})(x-\overline{\omega^{k}})=x^{2}-2x\cos\frac{2k\pi}{n}+1\in\mathbb{R}[x].$$"
            "\n"
            r"由此得 $x^{n}-1$ 在 $\mathbb{R}[x]$ 上的标准分解式："
            "\n"
            r"① 当 $n=2m+1$ 时，$x^{2m+1}-1=(x-1)\prod_{k=1}^{m}\left(x^{2}-2x\cos\frac{2k\pi}{2m+1}+1\right)$；"
            "\n"
            r"② 当 $n=2m$ 时，$x^{2m}-1=(x-1)(x+1)\prod_{k=1}^{m-1}\left(x^{2}-2x\cos\frac{k\pi}{m}+1\right)$。 $\square$"
        ),
    },
    "AA-P-0042": {
        "secondary": (
            r"**解答.** 同例题 $1.7.1$，若 $c=r(\cos\theta+i\sin\theta)$ 为 $x^{n}+1$ 的根，则 $c^{n}=r^{n}(\cos n\theta+i\sin n\theta)=-1$，故 $r=1,\; \theta=\frac{(2k+1)\pi}{n}$。"
            r"记 $\omega_{k}=\cos\frac{(2k+1)\pi}{n}+i\sin\frac{(2k+1)\pi}{n}\;(k=0,1,\dots,n-1)$，它们两两互异，故 $x^{n}+1$ 在 $\mathbb{C}[x]$ 上的标准分解式为"
            "\n"
            r"$$x^{n}+1=(x-\omega_{0})(x-\omega_{1})\cdots(x-\omega_{n-1}).$$"
            "\n"
            r"当 $0\leq k<n$ 时，有"
            "\n"
            r"$$\omega_{n-k-1}=\cos\frac{[2(n-k-1)+1]\pi}{n}+i\sin\frac{[2(n-k-1)+1]\pi}{n}=\cos\frac{(2k+1)\pi}{n}-i\sin\frac{(2k+1)\pi}{n}=\overline{\omega_{k}},$$"
            "\n"
            r"从而 $(x-\omega_{k})(x-\omega_{n-k-1})=x^{2}-2x\cos\frac{(2k+1)\pi}{n}+1\in\mathbb{R}[x]$。由此得 $x^{n}+1$ 在 $\mathbb{R}[x]$ 上的标准分解式："
            "\n"
            r"① 当 $n=2m+1$ 时，$x^{2m+1}+1=(x+1)\prod_{k=0}^{m-1}\left[x^{2}-2x\cos\frac{(2k+1)\pi}{2m+1}+1\right]$；"
            "\n"
            r"② 当 $n=2m$ 时，$x^{2m}+1=\prod_{k=0}^{m-1}\left[x^{2}-2x\cos\frac{(2k+1)\pi}{2m}+1\right]$。 $\square$"
        ),
    },
    "AA-P-0044": {
        "secondary": (
            r"**解答.** 由于 $(x^{2}+x+1)\mid\bigl(f_{1}(x^{3})+xf_{2}(x^{3})\bigr)$，故 $x^{2}+x+1$ 的两个共轭复根 $\omega,\omega^{2}$（$\omega^{3}=1,\; \omega^{2}=\overline{\omega}$）均为 $f_{1}(x^{3})+xf_{2}(x^{3})$ 的根，代入得"
            "\n"
            r"$$\begin{cases} f_{1}(1)+\omega f_{2}(1)=0, \\ f_{1}(1)+\omega^{2}f_{2}(1)=0. \end{cases}$$"
            "\n"
            r"因 $\omega\neq\omega^{2}$，解得 $f_{1}(1)=f_{2}(1)=0$，即 $(x-1)\mid f_{1}(x)$ 且 $(x-1)\mid f_{2}(x)$。 $\square$"
        ),
    },
    "AA-P-0045": {
        "secondary": (
            r"**解答.** 由 $x^{6}-1=(x^{2}-1)(x^{4}+x^{2}+1)$，方程 $x^{6}-1=0$ 的根为 $\omega,\omega^{2},\dots,\omega^{6}\;\left(\omega=e^{\frac{2\pi i}{6}}=e^{\frac{\pi i}{3}}\right)$。"
            r"其中 $\omega^{3}=-1,\; \omega^{6}=1$ 为 $x^{2}-1$ 的根，余下 $\omega,\omega^{2},\omega^{4},\omega^{5}$ 即为 $x^{4}+x^{2}+1$ 的四个根，代入 $f(x^{3})+x^{4}g(x^{3})=0$ 得："
            "\n"
            r"$$\begin{cases} f(-1)+\omega^{4}g(-1)=0, \\ f(-1)+\omega^{2}g(-1)=0, \end{cases}\qquad \begin{cases} f(1)+\omega^{2}g(1)=0, \\ f(1)+\omega^{4}g(1)=0. \end{cases}$$"
            "\n"
            r"因系数行列式 $\begin{vmatrix} 1 & \omega^{2} \\ 1 & \omega^{4} \end{vmatrix}=\omega^{4}-\omega^{2}\neq 0$，两组方程组均只有零解，故 $f(\pm 1)=g(\pm 1)=0$。"
            r"因此 $x^{2}-1=(x-1)(x+1)$ 是 $f(x),g(x)$ 的公因式；又 $f,g$ 为次数 $\leq 3$ 的首一互异多项式，其最大公因式次数必 $\leq 2$，故 $(f(x),g(x))=x^{2}-1$。 $\square$"
        ),
    },
    "AA-P-0051": {
        "secondary": (
            r"**解答.** 由已知可得 $(x-a)(x-a-1)(x-a-2)\mid (f(x)-1)$，设整系数多项式 $h(x)$ 满足 $f(x)-1=(x-a)(x-a-1)(x-a-2)h(x)$。"
            r"若存在整数 $c$ 使得 $f(c)=-1$，代入上式得"
            "\n"
            r"$$(c-a)(c-a-1)(c-a-2)h(c)=-2. \tag{1.2}$$"
            "\n"
            r"其中 $c-a,\; c-a-1,\; c-a-2$ 是三个相邻的非零整数，且 $h(c)\in\mathbb{Z}$，于是"
            "\n"
            r"$$|(c-a)(c-a-1)(c-a-2)h(c)|\geq 3!=6,$$"
            "\n"
            r"这与 $(1.2)$ 式右端等于 $-2$ 矛盾！故对任意整数 $c$ 均有 $f(c)\neq -1$。 $\square$"
        ),
    },
    "AA-P-0054": {
        "secondary": (
            r"**解答.** 由 $f(0)=0$ 得 $f(1)=f^{2}(0)+1=1$，再得 $f(2)=f(1^{2}+1)=f^{2}(1)+1=2$。"
            r"归纳可得，若记数列 $a_{0}=0,\; a_{m+1}=a_{m}^{2}+1$，则对一切 $m\geq 0$ 都有 $f(a_{m})=a_{m}$，即存在无穷多个点满足 $f(x)-x=0$。"
            r"因为非零多项式只有有限个根，所以 $f(x)-x=0$，即 $f(x)=x$。 $\square$"
        ),
    },
    "AA-P-0058": {
        "secondary": (
            r"**解答.** ① 当 $f(x)=a$ 为常值多项式时，$f(f(x))=(f(x))^{k}$ 即 $a=a^{k}$。当 $k=1$ 时 $a\in\mathbb{R}$ 任意；当 $k\geq 2$ 为偶数时 $a=0,1$；当 $k\geq 3$ 为奇数时 $a=0,1,-1$。"
            "\n"
            r"② 当 $\partial(f)=n\geq 1$ 时，设 $f(x)=a_{n}x^{n}+\cdots+a_{1}x+a_{0}\;(a_{n}\neq 0)$，由题意对比次数 $n^{2}=kn$ 得 $n=k$，于是"
            "\n"
            r"$$(a_{k}-1)\bigl(f(x)\bigr)^{k}+a_{k-1}\bigl(f(x)\bigr)^{k-1}+\cdots+a_{1}f(x)+a_{0}=0.$$"
            "\n"
            r"因为非常数实多项式 $f(x)$ 取无穷多个值，多项式 $(a_{k}-1)y^{k}+a_{k-1}y^{k-1}+\cdots+a_{0}$ 有无穷多个根，只能恒为零，故 $a_{k}=1$ 且 $a_{k-1}=\cdots=a_{0}=0$，即 $f(x)=x^{k}$。"
            "\n\n"
            r"综上，满足等式的所有实系数多项式为："
            "\n"
            r"$$\begin{cases} f(x)=a\;(a\in\mathbb{R}\text{ 任意}),\; f(x)=x, & k=1; \\ f(x)=0,\; 1,\; x^{k}, & k\geq 2\text{ 为偶数}; \\ f(x)=0,\; \pm 1,\; x^{k}, & k\geq 3\text{ 为奇数}. \end{cases} \quad \square$$"
        ),
    },
    "AA-P-0063": {
        "primary": r"已知 $f(x)$ 是次数大于 $0$ 的 $n$ 次多项式，且 $f'(x)\mid f(x)$，证明 $f(x)$ 只有一个 $n$ 重根。",
        "secondary": (
            r"**解答.** 由于 $f'(x)\mid f(x)$，所以 $f'(x)$ 的常数倍即 $f(x)$ 与 $f'(x)$ 的最大公因式 $(f(x),f'(x))$，其次数为 $n-1$。"
            r"从而 $\dfrac{f(x)}{(f(x),f'(x))}$ 是一个 $1$ 次多项式，设为 $c(x-a)$。"
            r"由定理 $1.10.1$ 的 $(6)$ 可知 $f(x)$ 在复数域上只有 $x-a$ 这一个不可约因式，从而必有 $f(x)=c(x-a)^{n}\;(c\neq 0)$，即 $f(x)$ 只有一个 $n$ 重根 $a$。 $\square$"
        ),
    },
    "AA-P-0072": {
        "secondary": (
            r"**解答.** 记 $F(x)=\int_{0}^{x}p(t)\,dt,\; G(x)=\int_{0}^{x}F(t)\,dt$。由于 $p(x)\in P[x]$（且数域特征为 $0$ 含 $\mathbb{Q}$），故 $F(x),G(x)\in P[x]$ 且 $G''(x)=p(x)$。"
            r"对 $G(x)$ 与 $x^{2}+3x-5$ 作带余除法，设商和余式分别为 $g(x)$ 与 $r(x)=cx+d\in P[x]$，则"
            "\n"
            r"$$G(x)=(x^{2}+3x-5)g(x)+cx+d,$$"
            "\n"
            r"两边求二阶导得 $\bigl[(x^{2}+3x-5)g(x)\bigr]''=(G(x)-cx-d)''=p(x)$。"
            "\n\n"
            r"唯一性：若 $g_{1}(x)\in P[x]$ 也满足 $\bigl[(x^{2}+3x-5)g_{1}(x)\bigr]''=p(x)$，相减得 $\bigl[(x^{2}+3x-5)(g(x)-g_{1}(x))\bigr]''=0$。"
            r"若 $g_{1}(x)\neq g(x)$，则 $\partial\bigl((x^{2}+3x-5)(g(x)-g_{1}(x))\bigr)\geq 2$，其二阶导数必非零，矛盾！故 $g_{1}(x)=g(x)$，存在且唯一。 $\square$"
        ),
    },
    "AA-P-0075": {
        "primary": r"$f(x)=ax^{4}+bx^{3}+cx^{2}+dx+e$ 是 $4$ 次整系数多项式，$x_{1},x_{2},x_{3},x_{4}$ 为 $f(x)$ 的 $4$ 个复数根，已知 $x_{1}+x_{2}$ 为有理数，且 $x_{1}+x_{2}\neq x_{3}+x_{4}$，证明：$f(x)$ 可分解为两个低次整系数多项式的乘积。",
        "secondary": (
            r"**解答.** 由 Gauss 引理，只需证明 $f(x)$ 在有理数域上可分解为两个低次多项式的乘积。"
            r"写 $f(x)=a(x-x_{1})(x-x_{2})(x-x_{3})(x-x_{4})=a\bigl[x^{2}-(x_{1}+x_{2})x+x_{1}x_{2}\bigr]\bigl[x^{2}-(x_{3}+x_{4})x+x_{3}x_{4}\bigr]$。"
            r"由韦达定理可知："
            "\n"
            r"$$x_{1}+x_{2}+x_{3}+x_{4}=-\frac{b}{a}\in\mathbb{Q}, \tag{1.3}$$"
            "\n"
            r"$$x_{1}x_{2}+x_{1}x_{3}+x_{1}x_{4}+x_{2}x_{3}+x_{2}x_{4}+x_{3}x_{4}=\frac{c}{a}\in\mathbb{Q}, \tag{1.4}$$"
            "\n"
            r"$$x_{1}x_{2}x_{3}+x_{1}x_{2}x_{4}+x_{1}x_{3}x_{4}+x_{2}x_{3}x_{4}=-\frac{d}{a}\in\mathbb{Q}. \tag{1.5}$$"
            "\n"
            r"由 $x_{1}+x_{2}\in\mathbb{Q}$ 结合 $(1.3)$ 式知 $x_{3}+x_{4}\in\mathbb{Q}$。"
            r"又 $(1.4),(1.5)$ 式分别改写为 $(x_{1}+x_{2})(x_{3}+x_{4})+(x_{1}x_{2}+x_{3}x_{4})=\frac{c}{a}\in\mathbb{Q}$ 及 $(x_{3}+x_{4})x_{1}x_{2}+(x_{1}+x_{2})x_{3}x_{4}=-\frac{d}{a}\in\mathbb{Q}$，于是："
            "\n"
            r"$$x_{1}x_{2}+x_{3}x_{4}\in\mathbb{Q}, \tag{1.6}$$"
            "\n"
            r"$$(x_{3}+x_{4})x_{1}x_{2}+(x_{1}+x_{2})x_{3}x_{4}\in\mathbb{Q}. \tag{1.7}$$"
            "\n"
            r"将 $(1.6),(1.7)$ 看作关于 $x_{1}x_{2},\; x_{3}x_{4}$ 的二元一次方程组，其系数行列式 $\begin{vmatrix} 1 & 1 \\ x_{3}+x_{4} & x_{1}+x_{2} \end{vmatrix}=(x_{1}+x_{2})-(x_{3}+x_{4})\neq 0$，故解得 $x_{1}x_{2},x_{3}x_{4}\in\mathbb{Q}$。"
            r"因此 $x^{2}-(x_{1}+x_{2})x+x_{1}x_{2}$ 与 $x^{2}-(x_{3}+x_{4})x+x_{3}x_{4}$ 均为有理系数多项式，即 $f(x)$ 在 $\mathbb{Q}$ 上可约（从而可分解为两个低次整系数多项式之积）。 $\square$"
        ),
    },
    "AA-P-0077": {
        "primary": (
            r"证明复数域上的方程组"
            "\n"
            r"$$\begin{cases} x_{1}+x_{2}+\cdots+x_{n}=0, \\ x_{1}^{2}+x_{2}^{2}+\cdots+x_{n}^{2}=0, \\ \vdots \\ x_{1}^{n}+x_{2}^{n}+\cdots+x_{n}^{n}=0 \end{cases}$$"
            "\n"
            r"只有全零解 $x_{1}=x_{2}=\cdots=x_{n}=0$。"
        ),
    },
    "AA-P-0080": {
        "secondary": (
            r"**解答.** 记 $\sigma_{1}=\lambda_{1}+\lambda_{2}+\lambda_{3},\; \sigma_{2}=\lambda_{1}\lambda_{2}+\lambda_{2}\lambda_{3}+\lambda_{3}\lambda_{1},\; \sigma_{3}=\lambda_{1}\lambda_{2}\lambda_{3}$。"
            r"注意到 $(\lambda_{1}\lambda_{2}+\lambda_{3}^{2})(\lambda_{2}\lambda_{3}+\lambda_{1}^{2})(\lambda_{1}\lambda_{3}+\lambda_{2}^{2})$ 是以 $\lambda_{1}^{4}\lambda_{2}\lambda_{3}$ 为首项的 $6$ 次齐次对称多项式，依首项指数与齐次次数可设"
            "\n"
            r"$$(\lambda_{1}\lambda_{2}+\lambda_{3}^{2})(\lambda_{2}\lambda_{3}+\lambda_{1}^{2})(\lambda_{1}\lambda_{3}+\lambda_{2}^{2})=\sigma_{1}^{3}\sigma_{3}+x\sigma_{2}^{3}+y\sigma_{1}\sigma_{2}\sigma_{3}+z\sigma_{3}^{2}. \tag{1.8}$$"
            "\n"
            r"取 $\lambda_{1}=\lambda_{2}=1,\lambda_{3}=0$（此时 $\sigma_{1}=2,\sigma_{2}=1,\sigma_{3}=0$）代入 $(1.8)$ 得 $1=x$；"
            r"再取 $\lambda_{1}=\lambda_{2}=1,\lambda_{3}=-2$（$\sigma_{1}=0,\sigma_{2}=-3,\sigma_{3}=-2$）代入 $(1.8)$ 得 $5=-27x+4z$，解得 $z=8$；"
            r"最后取 $\lambda_{1}=\lambda_{2}=\lambda_{3}=1$（$\sigma_{1}=\sigma_{2}=3,\sigma_{3}=1$）代入 $(1.8)$ 得 $8=27+27+9y+8$，解得 $y=-6$。"
            r"于是"
            "\n"
            r"$$(\lambda_{1}\lambda_{2}+\lambda_{3}^{2})(\lambda_{2}\lambda_{3}+\lambda_{1}^{2})(\lambda_{1}\lambda_{3}+\lambda_{2}^{2})=\sigma_{1}^{3}\sigma_{3}+\sigma_{2}^{3}-6\sigma_{1}\sigma_{2}\sigma_{3}+8\sigma_{3}^{2}.$$"
            "\n"
            r"由 $f(x)=2x^{3}-4x^{2}+6x-1$ 的韦达定理得 $\sigma_{1}=2,\; \sigma_{2}=3,\; \sigma_{3}=\frac{1}{2}$，代入得所求值为 $8\cdot\frac{1}{2}+27-6\cdot 2\cdot 3\cdot\frac{1}{2}+8\cdot\frac{1}{4}=15$。 $\square$"
        ),
    },
    "AA-P-0084": {
        "secondary": (
            r"**解答.** 若 $n=0$，则由 $f(x)=a_{0}>0$ 知结论成立。当 $n>0$ 时，因 $f(x)$ 无实根，$n$ 必为偶数，设 $n=2m$，虚根成对共轭出现："
            "\n"
            r"$$f(x)=a_{n}(x-x_{1})\cdots(x-x_{m})(x-\overline{x_{1}})\cdots(x-\overline{x_{m}}),\qquad x_{i}\in\mathbb{C}.$$"
            "\n"
            r"令 $(x-x_{1})(x-x_{2})\cdots(x-x_{m})=p_{1}(x)-ip_{2}(x)$，其中 $p_{1}(x),p_{2}(x)\in\mathbb{R}[x]$，共轭得 $(x-\overline{x_{1}})\cdots(x-\overline{x_{m}})=p_{1}(x)+ip_{2}(x)$，于是"
            "\n"
            r"$$f(x)=a_{n}\bigl(p_{1}(x)+ip_{2}(x)\bigr)\bigl(p_{1}(x)-ip_{2}(x)\bigr)=\bigl(\sqrt{a_{n}}p_{1}(x)\bigr)^{2}+\bigl(\sqrt{a_{n}}p_{2}(x)\bigr)^{2}.$$"
            "\n"
            r"取 $g(x)=\sqrt{a_{n}}p_{1}(x),\; h(x)=\sqrt{a_{n}}p_{2}(x)$，即有 $f(x)=g^{2}(x)+h^{2}(x)$。 $\square$"
        ),
    },
    "AA-P-0085": {
        "secondary": (
            r"**解答.** 若 $n=0$，由 $f(x)=a_{0}\geq 0$ 结论显然。当 $n>0$ 时，由 $\lim_{|x|\to\infty}f(x)\geq 0$ 知 $n$ 为偶数且 $a_{n}>0$。"
            r"设 $f(x)=a_{n}(x-x_{1})^{k_{1}}(x-x_{2})^{k_{2}}\cdots(x-x_{s})^{k_{s}}f_{2}(x)$，其中 $x_{1}<x_{2}<\cdots<x_{s}$ 为全部互异实根，$f_{2}(x)$ 首一且无实根，从而对任意实数 $c$ 有 $f_{2}(c)>0$。"
            r"取 $x_{0}\in(x_{s-1},x_{s})$，由 $f(x_{0})\geq 0,\; a_{n}>0,\; f_{2}(x_{0})>0$ 与 $x_{0}-x_{i}>0\;(i<s),\; x_{0}-x_{s}<0$ 可推得 $k_{s}$ 为偶数；同理逐个区间推得 $k_{1},k_{2},\dots,k_{s}$ 均为偶数。"
            r"令 $f_{1}(x)=(x-x_{1})^{k_{1}/2}(x-x_{2})^{k_{2}/2}\cdots(x-x_{s})^{k_{s}/2}\in\mathbb{R}[x]$，则 $f(x)=a_{n}f_{1}^{2}(x)f_{2}(x)$。"
            r"由例题 $1.12.4$，存在实多项式 $g_{1}(x),g_{2}(x)$ 使 $f_{2}(x)=g_{1}^{2}(x)+g_{2}^{2}(x)$，于是令 $g(x)=\sqrt{a_{n}}f_{1}(x)g_{1}(x),\; h(x)=\sqrt{a_{n}}f_{1}(x)g_{2}(x)$，即得 $f(x)=g^{2}(x)+h^{2}(x)$。 $\square$"
        ),
    },
    "AA-P-0087": {
        "secondary": (
            r"**解答.** 记 $G_{i}(x)=g_{1}(x)\cdots g_{i-1}(x)g_{i+1}(x)\cdots g_{k}(x)\;(i=1,2,\dots,k)$，显然 $(g_{i}(x),G_{i}(x))=1$，"
            r"于是存在 $u_{i}(x),v_{i}(x)$ 使得 $u_{i}(x)g_{i}(x)+v_{i}(x)G_{i}(x)=1\;(i=1,2,\dots,k)$。"
            r"两边同乘以 $r_{i}(x)$ 得 $u_{i}(x)g_{i}(x)r_{i}(x)+v_{i}(x)G_{i}(x)r_{i}(x)=r_{i}(x)$。"
            r"记 $F_{i}(x)=v_{i}(x)G_{i}(x)r_{i}(x)=r_{i}(x)-u_{i}(x)g_{i}(x)r_{i}(x)$，则当 $j\neq i$ 时 $g_{j}(x)\mid F_{i}(x)$，且 $g_{i}(x)$ 除 $F_{i}(x)$ 所得余式为 $r_{i}(x)$。"
            r"取 $f(x)=F_{1}(x)+F_{2}(x)+\cdots+F_{k}(x)$，即满足被 $g_{i}(x)$ 除余 $r_{i}(x)\;(i=1,2,\dots,k)$。 $\square$"
        ),
    },
    "AA-P-0089": {
        "secondary": (
            r"**解答.** 利用辗转相除法得 $g(x)=(x-2)f(x)+(x+2),\; f(x)=(x-1)(x+2)+3$，故 $(f(x),g(x))=1$ 且"
            "\n"
            r"$$3=f(x)-(x-1)(x+2)=f(x)-(x-1)[g(x)-(x-2)f(x)]=(x^{2}-3x+3)f(x)-(x-1)g(x).$$"
            "\n"
            r"取 $h(x)=-(x^{2}-3x+3)f(x)=-(x-1)g(x)-3$，则 $f(x)\mid h(x)$ 且 $g(x)\mid(h(x)+3)$。"
            r"若另有多项式 $h_{1}(x)$ 亦满足条件，相减得 $f(x)\mid(h_{1}(x)-h(x))$ 且 $g(x)\mid(h_{1}(x)-h(x))$；由互素知 $f(x)g(x)\mid(h_{1}(x)-h(x))$，故存在 $p(x)$ 使 $h_{1}(x)=h(x)+p(x)f(x)g(x)$。"
            r"若 $p(x)\neq 0$，则 $\partial(pfg)\geq\partial(fg)=5>4=\partial(h)$，从而 $\partial(h_{1})>\partial(h)$。"
            r"因此 $h(x)=-(x^{2}-3x+3)(x^{2}+x+1)$ 即为次数最低的多项式。 $\square$"
        ),
    },
    "AA-P-0382": {
        "secondary": (
            r"**解答.** 设 $A=(a_{ij})$ 是一个二阶正交矩阵，由 $A^{-1}=A^{T}$ 可得"
            "\n"
            r"$$\frac{1}{|A|}\begin{pmatrix} a_{22} & -a_{12} \\ -a_{21} & a_{11} \end{pmatrix}=\begin{pmatrix} a_{11} & a_{21} \\ a_{12} & a_{22} \end{pmatrix}.$$"
            "\n"
            r"由于 $|A|=a_{11}a_{22}-a_{12}a_{21}=\pm 1$，分情况讨论："
            "\n"
            r"① $|A|=1$ 时，有 $a_{22}=a_{11},\; a_{21}=-a_{12}$，从而 $a_{11}^{2}+a_{21}^{2}=1$，令 $a_{11}=\cos\theta,\; a_{21}=\sin\theta\;(\theta\in[0,2\pi))$，就有 $A=\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$；"
            "\n"
            r"② $|A|=-1$ 时，有 $a_{22}=-a_{11},\; a_{21}=a_{12}$，从而 $a_{11}^{2}+a_{21}^{2}=1$，令 $a_{11}=\cos\theta,\; a_{21}=\sin\theta\;(\theta\in[0,2\pi))$，就有 $A=\begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix}$。"
            "\n\n"
            r"综上所述，二阶正交矩阵有且仅有上述旋转矩阵与反射矩阵两类：$\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$ 或 $\begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix}\;(\theta\in[0,2\pi))$。 $\square$"
        ),
    },
})


# Surgical substring replacements (preserving merged Wang / CORE content verbatim)
AA_SUBSTRING_FIXES: dict[str, list[tuple[str, str, str]]] = {
    "AA-K-0155": [
        (
            "secondary",
            r"$$ P^{-1}AP=\begin{pmatrix} \lambda_{1} & \alpha^{T}P_{1} \\ O & P^{-1}A_{1}P_{1} \end{pmatrix}_{1}. $$",
            r"$$ P^{-1}AP=\begin{pmatrix} \lambda_{1} & \alpha^{T}P_{1} \\ O & P_{1}^{-1}A_{1}P_{1} \end{pmatrix}. $$",
        ),
        (
            "secondary",
            "8. 相似的矩阵有相同的特征多项式,从而有相同的行列式,迹,特征值,但特征向量不一",
            "8. 相似的矩阵有相同的特征多项式，从而有相同的行列式、迹、特征值，但特征向量不一定相同。",
        ),
    ],
    "AA-K-0211": [
        (
            "secondary",
            r"$$ =(\alpha_{1},\alpha_{2},\dots ,\alpha_{n})AC $$"
            "\n"
            r"$$ ( ) -^{1} $$"
            "\n"
            r"于是$B=C^{-1}AC$.这说明可以将相似的矩阵理解为同一个线性变换在不同基下的具体表现形式.",
            r"$$ =(\alpha_{1},\alpha_{2},\dots ,\alpha_{n})AC=(\beta_{1},\beta_{2},\dots ,\beta_{n})C^{-1}AC. $$"
            "\n"
            r"于是 $B=C^{-1}AC$。这说明可将相似的矩阵理解为同一个线性变换在不同基下的矩阵表示。",
        ),
    ],
    "AA-K-0213": [
        (
            "primary",
            r"对一个矩阵$A$,求它的所有特征值,自然是求它的特征多项式的$|\lambda E-A|$的根.",
            r"对一个矩阵 $A$，求它的所有特征值，自然是求它的特征多项式 $|\lambda E-A|$ 的根。",
        ),
        (
            "primary",
            "这说明学好行列式的计算技巧对掌握矩阵的特征值,特征多项式都很有帮助,所以读者",
            "这说明学好行列式的计算技巧对掌握矩阵的特征值与特征多项式都很有帮助。",
        ),
        (
            "secondary",
            "线性变换及其特征向量都是抽象的东西,但在有限维的情况下,可以通过矩阵把它们的最好的基,得到线性变换在这组基下的矩阵;第二步就是求矩阵的特征值与特征向量;第三步,",
            "线性变换及其特征向量在有限维情况下均可通过矩阵来求：第一步是选取 $V$ 的一组“最好”的基，得到线性变换在这组基下的矩阵；第二步就是求矩阵的特征值与特征向量；第三步，",
        ),
    ],
    "AA-K-0218": [
        (
            "primary",
            r"利用$V$和$P^{n}$的同构,$V$中的向量与其在$P^{n}$的坐标一一对应,保持着向量组的一切线性关"
            "\n"
            r"$A=(\alpha_{1},\dots ,\alpha_{n})$,设$x=(x_{1},\dots ,x_{n})^{T}$,",
            r"利用 $V$ 和 $P^{n}$ 的同构，$V$ 中的向量与其在 $P^{n}$ 的坐标一一对应，保持着向量组的一切线性关系。由矩阵 $A=(\alpha_{1},\dots,\alpha_{n})$，设 $x=(x_{1},\dots,x_{n})^{T}$，",
        ),
        (
            "primary",
            "下面的例子可以充分说明线性变换的核与值域的任意性:",
            "（关于线性变换的核与值域的构造性例子见本节例题。）",
        ),
    ],
    "AA-K-0232": [
        (
            "primary",
            r"- **推论 6.5**：若$\mathcal{A}$的特征多项式等于最小多项式,则存在$\alpha \in V$,使得$\alpha ,\mathcal{A}\alpha ,\dots ,\mathcal{A}^{n-1}\alpha$构成$V$的",
            r"- **推论 6.5**：若 $\mathcal{A}$ 的特征多项式等于最小多项式，则存在 $\alpha\in V$，使得 $\alpha,\mathcal{A}\alpha,\dots,\mathcal{A}^{n-1}\alpha$ 构成 $V$ 的一组基。",
        ),
        (
            "secondary",
            r"如果$\dim F(A)=\dim C(A)$,那就可以得到根据命题$6.5.1$,",
            r"如果 $\dim F(A)=\dim C(A)$，那就可以得到 $F(A)=C(A)$。根据命题 $6.5.1$，",
        ),
    ],
    "AA-K-0254": [
        (
            "secondary",
            r"由引理$6.7.3$知特别地,设$m(\lambda )",
            r"由引理 $6.7.3$ 知 $\operatorname{Ker}(\mathcal{A}-\lambda_{i}\mathcal{E})^{t_{i}}=\operatorname{Ker}(\mathcal{A}-\lambda_{i}\mathcal{E})^{k_{i}}\;(i=1,2,\dots,s)$。特别地，设 $m(\lambda )",
        ),
        (
            "secondary",
            "上面的命题都是“核空间”的直和分解,其实它们也是“值域空间”的直和分解,为此,引入以下“革命性”的命题:",
            "（以上命题均为核空间的直和分解，下面将其等价转化为值域空间的直和分解。）",
        ),
    ],
    "WANG-1.11-NEWTON": [
        (
            "secondary",
            r"**解答.** 首先注意公式:由于对任意的$a\neq 1$,有$1+a+a^{2}+\cdots +a^{k}=\frac{1-a^{k+1}}{1 a}- =$"
            "\n"
            r"$\frac{1}{1 a}- -\frac{a^{k+1}}{1 a}-$,从而"
            "\n"
            r"$$ \frac{1}{1 a}- =1+a+a^{2}+\cdots +a^{k}+\frac{a^{k+1}}{1 a}- . $$"
            "\n"
            r"显然"
            "\n"
            r"$$ f'(x)=(x-x_{2})(x-x_{3})\cdots (x-x_{n})+(x-x_{1})(x-x_{3})\cdots (x-x_{n}) $$"
            "\n"
            r"$$ +\cdots +(x-x_{1})(x-x_{2})\cdots (x-x_{n-1}). $$"
            "\n"
            r"于是对任意的正整数$k$,有"
            "\n"
            r"$$ \frac{f'(x)}{fx}()=\sum_{i=1}^{n} \frac{1}{x x_{i}}- =\frac{1}{x}\sum_{i=1}^{n} \frac{1}{1 x^{i}}-^{x} $$"
            "\n"
            r"$$ =\frac{1}{x}\sum_{i=1}^{n} \begin{bmatrix} \sum( & ) & ( )_{k+1} \\ k & x_{i} & r & xx^{i} \\ r=0 & x & + & 1-_{x^{i}}^{x} \end{bmatrix}, $$"
            "\n"
            r"从而"
            "\n"
            r"$$ x^{k+1}f'(x)=\sum_{i=1}^{n} (\sum_{r=0}^{k} x_{i}^{r}x^{k-r})f(x)+\sum_{i=1}^{n} \frac{x_{i}^{k+1}}{x x_{i}}- f(x) $$"
            "\n"
            r"$$ =\sum_{r=0}^{k} x^{k-r}s_{r}f(x)+\sum_{i=1}^{n} \frac{x_{i}^{k+1}}{x x_{i}}- f(x) $$"
            "\n"
            r"$$ =(x^{k}s+x^{k-1}s+\cdots +s)f(x)+\sum^{n} x_{i}^{k+1}f(x). $$"
            "\n"
            r"$$ 0 1 k - $$"
            "\n"
            r"与此同时,还知道"
            "\n"
            r"$$ x^{k+1}f'(x)=x^{k+1}[nx^{n-1}-(n-1)\sigma_{1}x^{n-2}+\cdots +(-1)^{n-1}\sigma_{n-1}], $$"
            "\n"
            r"于是"
            "\n"
            r"$$ =(x^{k}s+x^{k-1}s+\cdots +s)[x^{n}-\sigma x^{n-1}+\cdots +(-1)^{n}\sigma ]+\sum_{i=1}^{n} \frac{x_{i}^{k+1}}{x x_{i}}f(x). $$"
            "\n"
            r"$$ 0 1 k 1 n - $$"
            "\n"
            r"注意到$\sum_{i=1}^{n} \frac{x_{i}^{k+1}}{x x_{i}}- f(x)$是次数小于$n$的多项式或零多项式,所以不影响$n$次方的系数,",
            r"**解答.** 对任意 $a\neq 1$，有 $1+a+a^{2}+\cdots+a^{k}=\frac{1-a^{k+1}}{1-a}$，故 $\frac{1}{1-a}=1+a+\cdots+a^{k}+\frac{a^{k+1}}{1-a}$。于是对任意非负整数 $k$，有"
            "\n"
            r"$$\frac{f'(x)}{f(x)}=\sum_{i=1}^{n}\frac{1}{x-x_{i}}=\frac{1}{x}\sum_{i=1}^{n}\frac{1}{1-\frac{x_{i}}{x}}=\frac{1}{x}\sum_{i=1}^{n}\left[\sum_{r=0}^{k}\left(\frac{x_{i}}{x}\right)^{r}+\frac{(x_{i}/x)^{k+1}}{1-x_{i}/x}\right],$$"
            "\n"
            r"两端同乘 $x^{k+1}f(x)$ 得"
            "\n"
            r"$$x^{k+1}f'(x)=\sum_{r=0}^{k}s_{r}x^{k-r}f(x)+\sum_{i=1}^{n}\frac{x_{i}^{k+1}}{x-x_{i}}f(x)=(x^{k}s_{0}+x^{k-1}s_{1}+\cdots+s_{k})[x^{n}-\sigma_{1}x^{n-1}+\cdots+(-1)^{n}\sigma_{n}]+\sum_{i=1}^{n}\frac{x_{i}^{k+1}}{x-x_{i}}f(x).$$"
            "\n"
            r"而同时 $x^{k+1}f'(x)=x^{k+1}\bigl[nx^{n-1}-(n-1)\sigma_{1}x^{n-2}+\cdots+(-1)^{n-1}\sigma_{n-1}\bigr]$，且余项 $\sum_{i=1}^{n}\frac{x_{i}^{k+1}}{x-x_{i}}f(x)$ 的次数 $<n$（或为零），不影响 $x^{n}$ 项系数。",
        ),
    ],
    "AA-CORE-2.2-01": [
        (
            "secondary",
            r"$$ \begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ a_{1} & a_{2} & a_{3} & \cdots & a_{n} \\ a_{1}^{2} & a_{2}^{2} & a_{3}^{2} & \cdots & a_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \end{vmatrix} $$"
            "\n"
            r"$$ =\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ 0 & a_{2}-a_{1} & a_{3}-a_{1} & \cdots & a_{n}-a_{1} \\ 0 & (a_{2}-a_{1})a_{2} & (a_{3}-a_{1})a_{3} & \cdots & (a_{n}-a_{1})a_{n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & (a_{2}-a_{1})a|^{n2-2} & (a_{3}-a_{1})a_{3}^{n-2} & \cdots & (a_{n}|-a_{1})a_{n}^{n-2} \end{vmatrix} $$"
            "\n"
            r"$$ =\prod_{k=2}^{n} (a_{k}-a_{1})\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ a_{2} & a_{3} & a_{4} & \cdots & a_{n} \\ a_{2}^{2} & a_{3}^{2} & a_{4}^{2} & \cdots & a_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{2}^{n-2} & a_{3}^{n-2} & a_{4}^{n-2} & \cdots & a_{n}^{n-2} \end{vmatrix} $$",
            r"$$\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ a_{1} & a_{2} & a_{3} & \cdots & a_{n} \\ a_{1}^{2} & a_{2}^{2} & a_{3}^{2} & \cdots & a_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{1}^{n-1} & a_{2}^{n-1} & a_{3}^{n-1} & \cdots & a_{n}^{n-1} \end{vmatrix}=\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ 0 & a_{2}-a_{1} & a_{3}-a_{1} & \cdots & a_{n}-a_{1} \\ 0 & (a_{2}-a_{1})a_{2} & (a_{3}-a_{1})a_{3} & \cdots & (a_{n}-a_{1})a_{n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 0 & (a_{2}-a_{1})a_{2}^{n-2} & (a_{3}-a_{1})a_{3}^{n-2} & \cdots & (a_{n}-a_{1})a_{n}^{n-2} \end{vmatrix}=\prod_{k=2}^{n}(a_{k}-a_{1})\begin{vmatrix} 1 & 1 & 1 & \cdots & 1 \\ a_{2} & a_{3} & a_{4} & \cdots & a_{n} \\ a_{2}^{2} & a_{3}^{2} & a_{4}^{2} & \cdots & a_{n}^{2} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ a_{2}^{n-2} & a_{3}^{n-2} & a_{4}^{n-2} & \cdots & a_{n}^{n-2} \end{vmatrix}$$",
        ),
    ],
    "AA-CORE-6.2-01": [
        (
            "secondary",
            r"把它扩为$V_{1},V_{2}$的基,分别为"
            "\n"
            r"$$ \alpha_{1},\dots ,\alpha_{s},\gamma_{s+1},\dots ,\gamma_{n}, $$",
            r"将其分别扩充为 $V_{1}$ 与 $V_{2}$ 的基：$\alpha_{1},\dots,\alpha_{s},\beta_{s+1},\dots,\beta_{m}$ 与 $\alpha_{1},\dots,\alpha_{s},\gamma_{s+1},\dots,\gamma_{n}$，",
        ),
    ],
    "AA-CORE-9.2-01": [
        (
            "secondary",
            r"**解答.** $(1),(2)$.必要性是显然的",
            r"**解答.** $(1)\Leftrightarrow(2)$：必要性是显然的",
        ),
        (
            "secondary",
            r"(2) ,$(3)$.这是简单的",
            r"$(2)\Leftrightarrow(3)$：这是简单的",
        ),
        (
            "secondary",
            r"(1) ,$(4)$.这是已经证明过的."
            "\n"
            r"(1) ,$(5)$.",
            r"$(1)\Leftrightarrow(4)$：由定理 $8.2.1$ 已得。\n\n$(1)\Leftrightarrow(5)$：",
        ),
        (
            "secondary",
            "既然在标准正交基下,正交变换与正交矩阵一一对应,那么根据正交矩阵的性质,可以得到如下定理:",
            "（正交矩阵与正交变换对应下即可导出如下标准形与谱性质。）",
        ),
    ],
    "AA-CORE-9.3-01": [
        (
            "secondary",
            r"**解答.** 对级数$n$做数学归纳法",
            r"**解答.** 对阶数 $n$ 作数学归纳法",
        ),
        (
            "secondary",
            r"$$ P^{T}T^{T}ATP=\begin{pmatrix} \lambda & 0^{T} \\ 0 & P^{T}A_{n-1}P_{1} \end{pmatrix}_{1}. $$"
            "\n"
            r"记$TP=Q$,显然$Q$也是正交矩阵,同时$Q^{T}AQ$还是对角矩阵,这就得到$A$正交相似于",
            r"$$P^{T}T^{T}ATP=\begin{pmatrix} \lambda & 0^{T} \\ 0 & P_{1}^{T}A_{n-1}P_{1} \end{pmatrix}.$$"
            "\n"
            r"记 $Q=TP$，显然 $Q$ 也是正交矩阵且 $Q^{T}AQ$ 为对角矩阵，即得 $A$ 正交相似于实对角矩阵。 $\square$",
        ),
    ],
    # --- 全库深度审查新增高代精准勘误 ---
    "AA-P-0276": [
        (
            "primary",
            "设$n$阶方阵$A,B$满足$AB=A+B$.\n(1) 证明:$AB=BA$.",
            "设 $n$ 阶方阵 $A,B$ 满足 $AB=A+B$。\n(1) 证明：$AB=BA$。\n(2) 若存在正整数 $k$ 使得 $A^{k}=O$，证明：对任意数 $\\lambda$，均有 $|B+\\lambda A|=|B|$。",
        ),
    ],
    "AA-P-0195": [
        (
            "primary",
            r"$$ ( - )( )^{-1} \theta (0 1) $$",
            r"$$(E-A)(E+A)^{-1}=\tan\frac{\theta}{2}\begin{pmatrix} 0 & 1 \\ -1 & 0 \end{pmatrix}.$$",
        ),
    ],
    "AA-P-0614": [
        (
            "secondary",
            r"$$ \eta =\frac{\alpha_{0}-\beta_{0}}{2\alpha_{0},\eta}( ). $$",
            r"$$\eta=\frac{\alpha_{0}-\beta_{0}}{2(\alpha_{0},\eta)}.$$",
        ),
        (
            "secondary",
            r"$$ \eta =\frac{\alpha_{0}-\beta_{0}}{\sqrt{2\not[1-(\alpha_{0},\beta_{0})]\not}}. $$",
            r"$$\eta=\frac{\alpha_{0}-\beta_{0}}{\sqrt{2[1-(\alpha_{0},\beta_{0})]}}.$$",
        ),
        (
            "secondary",
            r"两个小细节:上面的式子中要求$(\alpha_{0},\beta_{0})=1$,即$\alpha_{0}=\beta_{0}$,而这是已知.",
            r"两个小细节：上面的式子中要求 $(\alpha_{0},\beta_{0})\neq 1$，即 $\alpha_{0}\neq \beta_{0}$，而这是已知。",
        ),
    ],
    "AA-K-0295": [
        (
            "secondary",
            r"对应的$(1)$需要改为$(\alpha ,\beta )=(\beta ,\alpha )$",
            r"对应的 $(1)$ 需要改为 $(\alpha ,\beta )=\overline{(\beta ,\alpha )}$",
        ),
    ],
    "AA-K-0183": [
        (
            "secondary",
            r"$$ A\alpha =\alpha \cos \theta -\beta \sin \theta ; $$" + "\n" + r"$$ \{ $$",
            r"$$\begin{cases} A\alpha = \alpha\cos\theta - \beta\sin\theta, \\ A\beta = \alpha\sin\theta + \beta\cos\theta. \end{cases}$$",
        ),
    ],
    "AA-P-0270": [
        (
            "primary",
            "设$A,B$分别是$n\\times m$和$m\\times n$的矩阵,且$E_{n}-AB$可逆,证明$E_{m}-BA$也可逆,并求它的逆.\n分析.根据$(4.1)$式,可以猜测\n$$ (E -BA)^{-1}=\\frac{E_{m}}{E_{m} BA}=E +(BA)+(BA)^{2}+(BA)^{3}+\\cdots $$\n$$ m - m $$\n$$ =E_{m}+B(E_{n}+AB+(AB)^{2}+\\cdots )A $$",
            "设 $A,B$ 分别是 $n\\times m$ 和 $m\\times n$ 的矩阵，且 $E_{n}-AB$ 可逆，证明 $E_{m}-BA$ 也可逆，并求它的逆。",
        ),
        (
            "secondary",
            "**解答.** 直接验证.",
            "**分析.** 根据几何级数展开可启发式猜测 $(E_{m}-BA)^{-1}=E_{m}+BA+(BA)^{2}+\\cdots = E_{m}+B(E_{n}+AB+(AB)^{2}+\\cdots)A = E_{m}+B(E_{n}-AB)^{-1}A$。\n\n**解答.** 直接验证.",
        ),
    ],
    "AA-P-0283": [
        (
            "primary",
            "已知$A,C$分别是$m,n$阶可逆矩阵,求矩阵$\\begin{pmatrix} A & B \\\\ O & C \\end{pmatrix}$的逆矩阵.\n分析.和二阶矩阵一样,只要注意行变换对应左乘就可以,如下:\n$$ ABEO EA^{-1}BA^{-1} O EOA^{-1}-A^{-1}BC^{-1} $$\n$$ ( )\\to ( )\\to ( ) $$\n于是$\\begin{pmatrix} A & B \\\\ O & C \\end{pmatrix}$的逆矩阵为\n$$ \\begin{pmatrix} A^{-1} & -A^{-1}BC^{-1} \\\\ O & C^{-1} \\end{pmatrix}. $$",
            "已知 $A,C$ 分别是 $m,n$ 阶可逆矩阵，求矩阵 $\\begin{pmatrix} A & B \\\\ O & C \\end{pmatrix}$ 的逆矩阵。",
        ),
    ],
    "AA-P-0293": [
        (
            "secondary",
            r"\begin{pmatrix} C_{11}^{T} & O \\ C^{T} & O \end{pmatrix}_{12}",
            r"\begin{pmatrix} C_{11}^{T} & O \\ C_{12}^{T} & O \end{pmatrix}",
        ),
    ],
    "AA-P-0294": [
        (
            "secondary",
            "$$ E O EO $$\n$$ ( s ) ( t ) $$",
            r"$$P_{1}AQ_{1}=\begin{pmatrix} E_{s} & O \\ O & O \end{pmatrix},\quad P_{2}BQ_{2}=\begin{pmatrix} E_{t} & O \\ O & O \end{pmatrix}.$$",
        ),
        (
            "secondary",
            r"\begin{pmatrix} P_{1}^{-1} & O \\ O & P^{-1} \end{pmatrix}_{2}",
            r"\begin{pmatrix} P_{1}^{-1} & O \\ O & P_{2}^{-1} \end{pmatrix}",
        ),
        (
            "secondary",
            r"\begin{pmatrix} Q_{1}^{-1} & O \\ O & Q^{-1} \end{pmatrix}_{2}",
            r"\begin{pmatrix} Q_{1}^{-1} & O \\ O & Q_{2}^{-1} \end{pmatrix}",
        ),
    ],
    "AA-P-0296": [
        (
            "secondary",
            "$$ E O E O B B B B $$\n$$ ( r ) -^{1}\\sim ( r )( 1 2) ( 1 2) $$",
            r"$$AB=P\begin{pmatrix} E_{r} & O \\ O & O \end{pmatrix}QBP P^{-1}\sim \begin{pmatrix} E_{r} & O \\ O & O \end{pmatrix}\begin{pmatrix} B_{1} & B_{2} \\ B_{3} & B_{4} \end{pmatrix}=\begin{pmatrix} B_{1} & B_{2} \\ O & O \end{pmatrix},$$",
        ),
    ],
    "AA-P-0297": [
        (
            "secondary",
            "$$ O O $$\n$$ -^{1}( ) -^{1} $$",
            r"$$K=M^{-1}\begin{pmatrix} O & O \\ O & -E_{n-r} \end{pmatrix}N^{-1}$$",
        ),
    ],
    "AA-P-0306": [
        (
            "secondary",
            "$$ E -A^{T}AO E O $$\n$$ ( n ) ( n ) $$",
            r"$$r\begin{pmatrix} E_{s} & O \\ O & E_{n}-A^{T}A \end{pmatrix}=r\begin{pmatrix} E_{s}-AA^{T} & O \\ O & E_{n} \end{pmatrix},$$",
        ),
    ],
    "AA-P-0324": [
        (
            "secondary",
            r"\begin{pmatrix} 0 & \xi^{T}Q_{1} \\ Q^{-1}\eta & Q^{-1}A_{1}Q_{1} \end{pmatrix}_{1 1}",
            r"\begin{pmatrix} 0 & \xi^{T}Q_{1} \\ Q_{1}^{-1}\eta & Q_{1}^{-1}A_{1}Q_{1} \end{pmatrix}",
        ),
    ],
    "AA-P-0434": [
        (
            "secondary",
            r"\begin{pmatrix} B_{1} & B_{2} \\ B^{T} & B_{4} \end{pmatrix}_{2}",
            r"\begin{pmatrix} B_{1} & B_{2} \\ B_{2}^{T} & B_{4} \end{pmatrix}",
        ),
        (
            "secondary",
            r"O & T^{T}B_{4}T_{2} \end{pmatrix}_{2}",
            r"O & T_{2}^{T}B_{4}T_{2} \end{pmatrix}",
        ),
    ],
    "AA-P-0453": [
        (
            "secondary",
            r"$$ ( )(- ) ( ) $$",
            r"$$=(\alpha_{1},\alpha_{2},\dots,\alpha_{n})(-A_{2})+(i\alpha_{1},i\alpha_{2},\dots,i\alpha_{n})A_{1}.$$",
        ),
    ],
    "AA-P-0465": [
        (
            "secondary",
            r"$$ c=\frac{\varphi_{1}(\alpha_{n})}{\varphi_{2}\alpha_{n}}( ), $$",
            r"$$c=\frac{\varphi_{1}(\alpha_{n})}{\varphi_{2}(\alpha_{n})},$$",
        ),
    ],
    "AA-P-0493": [
        (
            "secondary",
            r"\begin{pmatrix} 0 & \xi_{1}^{T}P_{1} \\ 0 & P^{-1}A_{1}P_{1} \end{pmatrix}_{1}",
            r"\begin{pmatrix} 0 & \xi_{1}^{T}P_{1} \\ 0 & P_{1}^{-1}A_{1}P_{1} \end{pmatrix}",
        ),
        (
            "secondary",
            r"\begin{pmatrix} \lambda_{1} & \eta_{1}^{T}P_{1} \\ 0 & P^{-1}B_{1}P_{1} \end{pmatrix}_{1}",
            r"\begin{pmatrix} \lambda_{1} & \eta_{1}^{T}P_{1} \\ 0 & P_{1}^{-1}B_{1}P_{1} \end{pmatrix}",
        ),
    ],
    "AA-P-0504": [
        (
            "secondary",
            r"$$ ( - )( )(^{2} ) $$",
            r"$$=(x-1)(x+1)(x^{2}+1)$$",
        ),
    ],
    "AA-P-0602": [
        (
            "secondary",
            "$$ xp(x)=\\sum_{k=0}^{m+1} \\frac{(xp_{m}(x),p_{k}(x))}{p_{k}x,p_{k}x}p(x)= \\sum_{k=m-1}^{m+1}  \\frac{(xp_{m}(x),p_{k}(x))}{p_{k}x,p_{k}x}p(x), $$\n$$ m ( () ()) k ( () ()) k $$",
            r"$$xp_{m}(x)=\sum_{k=0}^{m+1}\frac{(xp_{m}(x),p_{k}(x))}{(p_{k}(x),p_{k}(x))}p_{k}(x)=\sum_{k=m-1}^{m+1}\frac{(xp_{m}(x),p_{k}(x))}{(p_{k}(x),p_{k}(x))}p_{k}(x),$$",
        ),
    ],
    "AA-P-0631": [
        (
            "secondary",
            r"x_{1}x_{2}+x_{3}x_{4} & x^{2}+x^{2} \end{pmatrix}_{2 4}",
            r"x_{1}x_{2}+x_{3}x_{4} & x_{2}^{2}+x_{4}^{2} \end{pmatrix}",
        ),
        (
            "secondary",
            r"x_{1}x_{3}+x_{2}x_{4} & x^{2}+x^{2} \end{pmatrix}_{3 4}",
            r"x_{1}x_{3}+x_{2}x_{4} & x_{3}^{2}+x_{4}^{2} \end{pmatrix}",
        ),
    ],
    "AA-K-0181": [
        (
            "secondary",
            r"\begin{pmatrix} \lambda_{1} & 0^{T} \\ \alpha & A^{T} \end{pmatrix}_{n-1}",
            r"\begin{pmatrix} \lambda_{1} & 0^{T} \\ \alpha & A_{n-1}^{H} \end{pmatrix}",
        ),
        (
            "secondary",
            r"\begin{pmatrix} \lambda_{1} & 0^{T} \\ 0 & T^{-1}A_{n-1}T_{1} \end{pmatrix}_{1}",
            r"\begin{pmatrix} \lambda_{1} & 0^{T} \\ 0 & T_{1}^{-1}A_{n-1}T_{1} \end{pmatrix}",
        ),
    ],
    "AA-K-0256": [
        (
            "primary",
            "$$ F(x)=\\frac{f(x)}{f_{i}x} (i=1,2,\\dots ,s), $$\n$$ i () $$",
            r"$$F_{i}(x)=\frac{f(x)}{f_{i}(x)} \quad (i=1,2,\dots,s),$$",
        ),
        ("primary", "ImF_", r"\operatorname{Im} F_"),
    ],
    "AA-K-0102": [("primary", "\n$$ \\oplus $$", "")],
    "AA-P-0552": [("secondary", "\n$$ \\subseteq $$", "")],
    "AA-P-0236": [("primary", r"\alpha_{1},\alpha ,\dots ,\alpha_{n}", r"\alpha_{1},\alpha_{2},\dots ,\alpha_{n}")],
    "AA-P-0603": [("secondary", r"\alpha_{1},\alpha ,\dots ,\alpha_{n}", r"\alpha_{1},\alpha_{2},\dots ,\alpha_{n}")],
    "AA-P-0349": [("primary", "\n当然还有一些简单的二次型题目可以直接由打洞原理搞定,下面举一个例子:", "")],
    "AA-P-0560": [("secondary", "\n做题时,要经常问问自己反之怎么样?下面的例题留给读者:", "")],
    "AA-P-0571": [("secondary", "\n对于可化为秩$1$矩阵与数量矩阵之和的方阵,也可以通过秩$1$矩阵的性质计算其$n$次方,\n具体如下:", "")],
}


_RE_RAW_LITERAL_NL = re.compile(r"\\n(?![a-zA-Z])")


def _normalize_patch_text(text: str) -> str:
    """Convert unintended literal backslash-n sequences inside raw patch strings to newlines."""
    return _RE_RAW_LITERAL_NL.sub("\n", text)


def apply_aa_entry_fixes(entries: list[dict]) -> int:
    """Pre-merge pass: apply full-field AA_ENTRY_FIXES so merged canonical entries inherit clean text."""
    fixed = 0
    for e in entries:
        full_patch = AA_ENTRY_FIXES.get(e.get("id", ""))
        if not full_patch:
            continue
        changed = False
        for field, val in full_patch.items():
            clean_val = _normalize_patch_text(val)
            if e.get(field) != clean_val:
                e[field] = clean_val
                changed = True
        if changed:
            fixed += 1
    return fixed


def apply_aa_substring_fixes(entries: list[dict]) -> int:
    """Post-merge pass: apply AA_SUBSTRING_FIXES (including canonical merged IDs) and fix $CTC$ titles."""
    fixed = 0
    for e in entries:
        eid = e.get("id", "")
        changed = False
        if "$CTC$" in (e.get("title") or ""):
            e["title"] = e["title"].replace("$CTC$", "$C^{T}C$")
            changed = True
        sub_patches = AA_SUBSTRING_FIXES.get(eid)
        if sub_patches:
            for field, old_sub, new_sub in sub_patches:
                cur = e.get(field, "") or ""
                if old_sub in cur:
                    e[field] = cur.replace(old_sub, _normalize_patch_text(new_sub))
                    changed = True
        if changed:
            fixed += 1
    return fixed


def apply_aa_errata_patches(entries: list[dict]) -> int:
    """Apply both entry-level and substring-level Advanced Algebra errata patches in-place."""
    return apply_aa_entry_fixes(entries) + apply_aa_substring_fixes(entries)
