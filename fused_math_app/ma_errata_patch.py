# -*- coding: utf-8 -*-
"""
数学分析融合知识库精准勘误补丁（在 build_app_data / dedup_and_merge 阶段自动注入，不改动上游只读 JSON）。
覆盖全库审计中发现的：
  1. MA-P-0733 / 0734 / 0735 / 0737（例题 9.2.1 / 9.2.2 / 9.2.3 / 9.2.5）：题干与解答错位拆分。
  2. MA-K-0321（定理 12.5.2）：补全一般式空间曲线的切向量、切线与法平面公式。
  3. MA-K-0030（核心讲义 1.7）：修复负系数上下极限互换数学错误。
  4. MA-K-0220（定理 8.3.5）：补全函数项级数 Dirichlet / Abel 一致收敛判别法完整表述。
  5. MA-K-0351（命题 13.2.3）：修复 OCR 乱码（第 13 竃）与缺失积分/未包裹公式。
  6. 76 道 MA-P-* 证明题：原提取器将待证结论 `**证明.** ...` 误切入 `secondary`：
     - 71 道后接 `**解答.**`/`**提示.**`/`**解.**` 的自动迁回 `primary`；
     - 5 道无解答体（MA-P-0105 / 0230 / 0244 / 0255 / 1113）迁回结论并补写完整证明。
  7. MA-P-0753 / 0504 / 0782 / 0676、CHENG2-P-9.4-Q3、MA-CORE-4.2-05 及末尾粘连小节标题清理。
"""
from __future__ import annotations

import re
from typing import Any

MA_ENTRY_FIXES: dict[str, dict[str, str]] = {
    "MA-P-0733": {
        "title": "例题 9.2.1 (真题举例)",
        "primary": (
            "求下列幂级数的和函数及其收敛域：\n\n"
            "(1) $\\sum_{n=1}^{\\infty} n(x-a)^{n}$；\n\n"
            "(2) $\\sum_{n=0}^{\\infty} (3n+5)x^{n}$；\n\n"
            "(3) $\\sum_{n=1}^{\\infty} n x^{3n-1}$；\n\n"
            "(4) $\\sum_{n=1}^{\\infty} \\frac{2n+1}{2^{n}} x^{2n+1}$；\n\n"
            "(5) $\\sum_{n=1}^{\\infty} \\frac{2n-1}{2^{n}} x^{2n-2}$；\n\n"
            "(6) $\\sum_{n=1}^{\\infty} n(n+1)x^{n}$；\n\n"
            "(7) $\\sum_{n=1}^{\\infty} n(n+2)x^{n}$；\n\n"
            "(8) $\\sum_{n=1}^{\\infty} (-1)^{n-1} n^{2} x^{n}$；\n\n"
            "(9) $\\sum_{n=0}^{\\infty} (n^{2}+1)3^{n} x^{n}$；\n\n"
            "(10) $\\sum_{n=0}^{\\infty} (-1)^{n}(n^{2}+n+1)x^{n}$。"
        ),
        "secondary": (
            "**解答.**\n\n"
            "(1)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} n(x-a)^{n} = \\frac{x-a}{(1+a-x)^{2}}, \\quad x \\in (-1+a, 1+a);\n"
            "$$\n\n"
            "(2)\n"
            "$$\n"
            "\\sum_{n=0}^{\\infty} (3n+5)x^{n} = \\sum_{n=1}^{\\infty} (3n+5)x^{n} + 5 = \\frac{8x-5x^{2}}{(1-x)^{2}} + 5 = \\frac{5-2x}{(1-x)^{2}}, \\quad x \\in (-1,1);\n"
            "$$\n\n"
            "(3)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} n x^{3n-1} = \\frac{x^{2}}{(1-x^{3})^{2}}, \\quad x \\in (-1,1);\n"
            "$$\n\n"
            "(4)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{2n+1}{2^{n}} x^{2n+1} = x \\sum_{n=1}^{\\infty} (2n+1) \\left(\\frac{x^{2}}{2}\\right)^{n} = x \\cdot \\frac{3 \\cdot \\frac{x^{2}}{2} - \\left(\\frac{x^{2}}{2}\\right)^{2}}{\\left(1 - \\frac{x^{2}}{2}\\right)^{2}} = \\frac{6x^{3} - x^{5}}{(2-x^{2})^{2}}, \\quad x \\in (-\\sqrt{2}, \\sqrt{2});\n"
            "$$\n\n"
            "(5)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{2n-1}{2^{n}} x^{2n-2} = x^{-2} \\sum_{n=1}^{\\infty} (2n-1) \\left(\\frac{x^{2}}{2}\\right)^{n} = x^{-2} \\cdot \\frac{\\frac{x^{2}}{2} + \\left(\\frac{x^{2}}{2}\\right)^{2}}{\\left(1 - \\frac{x^{2}}{2}\\right)^{2}} = \\frac{2 + x^{2}}{(2-x^{2})^{2}}, \\quad x \\in (-\\sqrt{2}, \\sqrt{2});\n"
            "$$\n\n"
            "(6)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} n(n+1)x^{n} = \\sum_{n=1}^{\\infty} (n^{2} + n)x^{n} = \\frac{2x}{(1-x)^{3}}, \\quad x \\in (-1,1);\n"
            "$$\n\n"
            "(7)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} n(n+2)x^{n} = \\sum_{n=1}^{\\infty} (n^{2} + 2n)x^{n} = \\frac{3x - x^{2}}{(1 - x)^{3}}, \\quad x \\in (-1, 1);\n"
            "$$\n\n"
            "(8)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} (-1)^{n-1} n^{2} x^{n} = -\\sum_{n=1}^{\\infty} n^{2} (-x)^{n} = -\\frac{(-x)(1 - x)}{(1 + x)^{3}} = \\frac{x(1 - x)}{(1 + x)^{3}}, \\quad x \\in (-1, 1);\n"
            "$$\n\n"
            "(9)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=0}^{\\infty} (n^{2} + 1)3^{n} x^{n} &= \\sum_{n=1}^{\\infty} (n^{2} + 1)(3x)^{n} + 1 \\\\\n"
            "&= \\frac{(3x)^{3} - (3x)^{2} + 2(3x)}{(1 - 3x)^{3}} + 1 \\\\\n"
            "&= \\frac{18x^{2} - 3x + 1}{(1 - 3x)^{3}}, \\quad x \\in \\left(-\\frac{1}{3}, \\frac{1}{3}\\right);\n"
            "\\end{aligned}\n"
            "$$\n\n"
            "(10)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=0}^{\\infty} (-1)^{n} (n^{2} + n + 1)x^{n} &= \\sum_{n=1}^{\\infty} (n^{2} + n + 1)(-x)^{n} + 1 \\\\\n"
            "&= \\frac{-x^{3} - 2x^{2} - 3x}{(1 + x)^{3}} + 1 \\\\\n"
            "&= \\frac{x^{2} + 1}{(1 + x)^{3}}, \\quad x \\in (-1, 1).\n"
            "\\end{aligned}\n"
            "$$"
        ),
    },
    "MA-P-0734": {
        "title": "例题 9.2.2 (真题举例)",
        "primary": (
            "求下列幂级数的和函数及其收敛域（并在末尾计算特例数项级数 $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n+1}(n+2)}{n(n+1)}$ 的和）：\n\n"
            "(1) $\\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n \\cdot 2^{n}}$；\n\n"
            "(2) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{2n} x^{2n}$；\n\n"
            "(3) $\\sum_{n=1}^{\\infty} (-1)^{n-1} \\frac{2n+1}{n} x^{2n}$；\n\n"
            "(4) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{n} x^{2n-1}$；\n\n"
            "(5) $\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n+1}$；\n\n"
            "(6) $\\sum_{n=1}^{\\infty} \\frac{n}{n+1} x^{n}$；\n\n"
            "(7) $\\sum_{n=1}^{\\infty} (-1)^{n} \\frac{x^{n+1}}{n(n+1)}$；\n\n"
            "(8) $\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n(n+1)}$；\n\n"
            "(9) $\\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n(n+2)}$；\n\n"
            "(10) $\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n(n+1)(n+2)}$。"
        ),
        "secondary": (
            "**解答.**\n\n"
            "(1)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n \\cdot 2^{n}} = x \\sum_{n=1}^{\\infty} \\frac{(x/2)^{n}}{n} = -x \\ln\\left(1 - \\frac{x}{2}\\right), \\quad x \\in [-2, 2);\n"
            "$$\n\n"
            "(2)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{2n} x^{2n} = \\frac{1}{2} \\sum_{n=1}^{\\infty} \\frac{(-x^{2})^{n}}{n} = -\\frac{1}{2} \\ln(1 + x^{2}), \\quad x \\in [-1, 1];\n"
            "$$\n\n"
            "(3)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} (-1)^{n-1} \\frac{2n + 1}{n} x^{2n} = -2 \\sum_{n=1}^{\\infty} (-x^{2})^{n} - \\sum_{n=1}^{\\infty} \\frac{(-x^{2})^{n}}{n} = \\frac{2x^{2}}{1 + x^{2}} + \\ln(1 + x^{2}), \\quad x \\in (-1, 1);\n"
            "$$\n\n"
            "(4)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{n} x^{2n-1} = -x^{-1} \\sum_{n=1}^{\\infty} \\frac{(-x^{2})^{n}}{n} = \\frac{\\ln(1 + x^{2})}{x}, \\quad x \\in [-1, 1]\n"
            "$$\n"
            "（$x = 0$ 时取极限值）；\n\n"
            "(5)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n + 1} = x^{-1} \\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n + 1} = x^{-1} \\sum_{n=1}^{\\infty} \\frac{x^{n}}{n} - 1 = -\\frac{\\ln(1 - x)}{x} - 1, \\quad x \\in [-1, 1)\n"
            "$$\n"
            "（$x = 0$ 时取极限值）；\n\n"
            "(6)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{n}{n+1} x^{n} = \\sum_{n=1}^{\\infty} x^{n} - \\sum_{n=1}^{\\infty} \\frac{x^{n}}{n+1} = \\frac{x}{1-x} + \\frac{\\ln(1-x)}{x} + 1, \\quad x \\in (-1,1)\n"
            "$$\n"
            "（$x = 0$ 时取极限值）；\n\n"
            "(7)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} (-1)^{n} \\frac{x^{n+1}}{n(n+1)} = - \\sum_{n=1}^{\\infty} \\frac{(-x)^{n+1}}{n(n+1)} = x - (1+x) \\ln(1+x), \\quad x \\in [-1,1]\n"
            "$$\n"
            "（$x = -1$ 时取极限值）；\n\n"
            "(8)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n(n+1)} = x^{-1} \\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n(n+1)} = \\frac{1-x}{x} \\ln(1-x) + 1, \\quad x \\in [-1,1]\n"
            "$$\n"
            "（$x = 0, 1$ 时取极限值）；\n\n"
            "(9)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{x^{n+1}}{n(n+2)} = \\frac{x}{2} \\sum_{n=1}^{\\infty} \\frac{x^{n}}{n} - \\frac{1}{2x} \\sum_{n=1}^{\\infty} \\frac{x^{n+2}}{n+2} = -\\frac{x}{2} \\ln(1-x) + \\frac{1}{2x} \\ln(1-x) + \\frac{1}{2} + \\frac{x}{4}, \\quad x \\in [-1,1]\n"
            "$$\n"
            "（$x = 0$ 时取极限值）；\n\n"
            "(10)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=1}^{\\infty} \\frac{x^{n}}{n(n+1)(n+2)} &= \\frac{1}{2} \\sum_{n=1}^{\\infty} \\frac{x^{n}}{n(n+1)} - \\frac{1}{2x} \\sum_{n=2}^{\\infty} \\frac{x^{n}}{n(n+1)} \\\\\n"
            "&= \\frac{3}{4} - \\frac{1}{2x} - \\frac{(x-1)^{2}}{2x^{2}} \\ln(1-x), \\quad x \\in [-1,1]\n"
            "\\end{aligned}\n"
            "$$\n"
            "（$x = 0, 1$ 时取极限值）。\n\n"
            "**特例.**\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n+1}(n+2)}{n(n+1)} = \\sum_{n=1}^{\\infty} \\frac{(-1)^{n+1}}{n+1} + 2 \\sum_{n=1}^{\\infty} \\frac{(-1)^{n+1}}{n(n+1)} = (1 - \\ln 2) - 2(-2 \\ln 2 + 1) = 3 \\ln 2 - 1.\n"
            "$$"
        ),
    },
    "MA-P-0735": {
        "title": "例题 9.2.3 (真题举例)",
        "primary": (
            "求下列幂级数（及复合函数级数）的和函数及其收敛域：\n\n"
            "(1) $\\sum_{n=0}^{\\infty} (-1)^{n} \\frac{2^{n}}{2n+1} x^{2n+1}$；\n\n"
            "(2) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{(2n-1)3^{n}} x^{2n}$；\n\n"
            "(3) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{n(2n-1)} x^{2n}$；\n\n"
            "(4) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{n(2n-1)} \\left(\\frac{x}{3x+1}\\right)^{2n}$；\n\n"
            "(5) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{(2n+1)(n+1)} x^{2n}$；\n\n"
            "(6) $\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{4n^{2}-1} x^{2n+1}$。"
        ),
        "secondary": (
            "**解答.**\n\n"
            "(1)\n"
            "$$\n"
            "\\sum_{n=0}^{\\infty}(-1)^{n} \\frac{2^{n}}{2n+1} x^{2n+1} = \\frac{1}{\\sqrt{2}} \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} (\\sqrt{2}x)^{2n+1} = \\frac{1}{\\sqrt{2}} \\arctan \\sqrt{2}x, \\quad x \\in \\left[-\\frac{1}{\\sqrt{2}}, \\frac{1}{\\sqrt{2}}\\right];\n"
            "$$\n\n"
            "(2)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{(2n-1)3^{n}} x^{2n} = \\frac{x}{\\sqrt{3}} \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} \\left(\\frac{x}{\\sqrt{3}}\\right)^{2n+1} = \\frac{x}{\\sqrt{3}} \\arctan \\frac{x}{\\sqrt{3}}, \\quad x \\in [-\\sqrt{3}, \\sqrt{3}];\n"
            "$$\n\n"
            "(3)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{n(2n-1)} x^{2n} &= 2x \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} x^{2n+1} + \\sum_{n=1}^{\\infty} \\frac{(-x^{2})^{n}}{n} \\\\\n"
            "&= 2x \\arctan x - \\ln(1+x^{2}), \\quad x \\in [-1,1],\n"
            "\\end{aligned}\n"
            "$$\n"
            "这里用到\n"
            "$$\n"
            "\\frac{1}{n(2n-1)} = \\frac{2}{2n(2n-1)} = 2\\left(\\frac{1}{2n-1} - \\frac{1}{2n}\\right) = \\frac{2}{2n-1} - \\frac{1}{n},\n"
            "$$\n"
            "下面的 (5), (6) 亦是如此；\n\n"
            "(4)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{n(2n-1)} \\left(\\frac{x}{3x+1}\\right)^{2n} = -\\frac{2x}{3x+1} \\arctan \\frac{x}{3x+1} + \\ln\\left[1 + \\frac{x^{2}}{(3x+1)^{2}}\\right],\n"
            "$$\n"
            "这里直接用了 (3) 的结论，此外通过解不等式 $-1 \\leq \\frac{x}{3x+1} \\leq 1$ 可得收敛域为 $x \\in \\left(-\\infty, -\\frac{1}{2}\\right] \\cup \\left[-\\frac{1}{4}, +\\infty\\right)$；\n\n"
            "(5)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n}}{(2n+1)(n+1)} x^{2n} &= \\frac{2}{x} \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} x^{2n+1} - \\frac{2}{x^{2}} \\sum_{n=1}^{\\infty} \\frac{(-x^{2})^{n}}{n} + 1 \\\\\n"
            "&= \\frac{2}{x} \\arctan x - \\frac{1}{x^{2}} \\ln(1+x^{2}) - 1,\n"
            "\\end{aligned}\n"
            "$$\n"
            "$x \\in [-1,1]$（$x = 0$ 时取极限值）；\n\n"
            "(6)\n"
            "$$\n"
            "\\begin{aligned}\n"
            "\\sum_{n=1}^{\\infty} \\frac{(-1)^{n-1}}{4n^{2}-1} x^{2n+1} &= \\frac{x^{2}}{2} \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} x^{2n+1} + \\frac{1}{2} \\sum_{n=0}^{\\infty} \\frac{(-1)^{n}}{2n+1} x^{2n+1} - \\frac{x}{2} \\\\\n"
            "&= \\frac{1}{2}[(x^{2}+1)\\arctan x - x], \\quad x \\in [-1,1].\n"
            "\\end{aligned}\n"
            "$$"
        ),
    },
    "MA-P-0737": {
        "title": "例题 9.2.5 (真题举例)",
        "primary": (
            "求下列在 $(-\\infty, +\\infty)$ 上收敛的幂级数的和函数：\n\n"
            "(1) $\\sum_{n=1}^{\\infty} \\frac{n+1}{n!} x^{n}$；\n\n"
            "(2) $\\sum_{n=0}^{\\infty} \\frac{2n+1}{n!} x^{2n}$；\n\n"
            "(3) $\\sum_{n=0}^{\\infty} \\frac{x^{2n+1}}{(2n)!!}$；\n\n"
            "(4) $\\sum_{n=0}^{\\infty} \\frac{x^{2n+1}}{(2n)!}$。"
        ),
        "secondary": (
            "**解答.**\n\n"
            "(1)\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\frac{n+1}{n!} x^{n} = \\sum_{n=1}^{\\infty} \\frac{n}{n!} x^{n} + \\sum_{n=1}^{\\infty} \\frac{x^{n}}{n!} = x e^{x} + (e^{x} - 1) = (x+1)e^{x} - 1;\n"
            "$$\n\n"
            "(2)\n"
            "$$\n"
            "\\sum_{n=0}^{\\infty} \\frac{2n+1}{n!} x^{2n} = 2 \\sum_{n=0}^{\\infty} \\frac{n}{n!} (x^{2})^{n} + \\sum_{n=0}^{\\infty} \\frac{(x^{2})^{n}}{n!} = 2x^{2} e^{x^{2}} + e^{x^{2}} = (2x^{2} + 1)e^{x^{2}};\n"
            "$$\n\n"
            "(3)\n"
            "$$\n"
            "\\sum_{n=0}^{\\infty} \\frac{x^{2n+1}}{(2n)!!} = \\sum_{n=0}^{\\infty} \\frac{x^{2n+1}}{n! 2^{n}} = x \\sum_{n=0}^{\\infty} \\frac{1}{n!} \\left( \\frac{x^{2}}{2} \\right)^{n} = x e^{x^{2}/2} \\quad (\\text{规定 } 0!! = 1);\n"
            "$$\n\n"
            "(4)\n"
            "$$\n"
            "\\sum_{n=0}^{\\infty} \\frac{x^{2n+1}}{(2n)!} = x \\sum_{n=0}^{\\infty} \\frac{x^{2n}}{(2n)!} = \\frac{x}{2} (e^{x} + e^{-x}).\n"
            "$$"
        ),
    },
    "MA-K-0321": {
        "primary": (
            "(1) 对于空间曲线 $L: x = x(t)$，$y = y(t)$，$z = z(t)$，$\\alpha \\leq t \\leq \\beta$，在点 $t = t_0$ 处有\n\n"
            "$$\n"
            "\\text{切向量: } \\mathbf{t} = (x'(t_0), y'(t_0), z'(t_0));\n"
            "$$\n\n"
            "$$\n"
            "\\text{切线: } \\frac{x - x_0}{x'(t_0)} = \\frac{y - y_0}{y'(t_0)} = \\frac{z - z_0}{z'(t_0)};\n"
            "$$\n\n"
            "$$\n"
            "\\text{法平面: } x'(t_0)(x - x_0) + y'(t_0)(y - y_0) + z'(t_0)(z - z_0) = 0.\n"
            "$$\n\n"
            "(2) 对于一般式空间曲线\n\n"
            "$$\n"
            "L: \\begin{cases} F(x, y, z) = 0, \\\\ G(x, y, z) = 0, \\end{cases}\n"
            "$$\n\n"
            "在点 $P_0 = (x_0, y_0, z_0)$ 处，记两曲面法向量之叉积为\n\n"
            "$$\n"
            "\\mathbf{t} = \\nabla F(P_0) \\times \\nabla G(P_0) = (A, B, C) = \\left(\\frac{\\partial(F,G)}{\\partial(y,z)},\\; \\frac{\\partial(F,G)}{\\partial(z,x)},\\; \\frac{\\partial(F,G)}{\\partial(x,y)}\\right)\\bigg|_{P_0} \\neq \\mathbf{0},\n"
            "$$\n\n"
            "则有\n\n"
            "$$\n"
            "\\text{切线: } \\frac{x - x_0}{A} = \\frac{y - y_0}{B} = \\frac{z - z_0}{C};\n"
            "$$\n\n"
            "$$\n"
            "\\text{法平面: } A(x - x_0) + B(y - y_0) + C(z - z_0) = 0.\n"
            "$$"
        ),
    },
    "MA-K-0220": {
        "primary": (
            "对于定义在区间 $I$ 上的函数项级数 $\\sum_{n=1}^{\\infty} u_n(x) v_n(x)$，有如下两类一致收敛判别法：\n\n"
            "1. **Dirichlet 判别法**：若部分和序列 $S_n(x) = \\sum_{k=1}^{n} u_k(x)$ 在 $I$ 上一致有界，且对每个 $x \\in I$，数列 $\\{v_n(x)\\}$ 关于 $n$ 单调，并在 $I$ 上一致收敛于 $0$，则 $\\sum_{n=1}^{\\infty} u_n(x) v_n(x)$ 在 $I$ 上一致收敛。\n\n"
            "2. **Abel 判别法**：若 $\\sum_{n=1}^{\\infty} u_n(x)$ 在 $I$ 上一致收敛，且对每个 $x \\in I$，数列 $\\{v_n(x)\\}$ 关于 $n$ 单调，并在 $I$ 上一致有界，则 $\\sum_{n=1}^{\\infty} u_n(x) v_n(x)$ 在 $I$ 上一致收敛。"
        ),
    },
    "MA-P-0105": {
        "primary": (
            "设 $f(x)$ 在 $[a, +\\infty)$ 有定义，且在任意有限区间有界，同时\n\n"
            "$$\n"
            "\\lim_{x \\to +\\infty} \\frac{f(x+1) - f(x)}{x^n} = l,\n"
            "$$\n\n"
            "其中 $n$ 为正整数，$l$ 为有限数、$+\\infty$ 或 $-\\infty$。证明：\n\n"
            "$$\n"
            "\\lim_{x \\to +\\infty} \\frac{f(x)}{x^{n+1}} = \\frac{l}{n+1}.\n"
            "$$"
        ),
        "secondary": (
            "**解答.** 先证 $l$ 为有限数的情形。对任意 $\\varepsilon > 0$，存在 $X > \\max\\{a, 1\\}$ 使得当 $t \\geq X$ 时有\n\n"
            "$$\n"
            "(l - \\varepsilon) t^n < f(t+1) - f(t) < (l + \\varepsilon) t^n.\n"
            "$$\n\n"
            "对充分大的 $x > X + 1$，取正整数 $m = \\lfloor x - X \\rfloor$，令 $x_0 = x - m \\in [X, X+1)$，将 $t = x_0, x_0+1, \\dots, x_0+m-1$ 对应的不等式累加得\n\n"
            "$$\n"
            "(l - \\varepsilon) \\sum_{k=0}^{m-1} (x_0 + k)^n < f(x) - f(x_0) < (l + \\varepsilon) \\sum_{k=0}^{m-1} (x_0 + k)^n.\n"
            "$$\n\n"
            "因 $f$ 在 $[X, X+1]$ 上有界（记 $|f(x_0)| \\leq M$），且由定积分夹逼或 Stolz 公式有 $\\sum_{k=0}^{m-1} (x_0 + k)^n = \\frac{x^{n+1}}{n+1} + O(x^n)$，两端同除以 $x^{n+1}$ 并令 $x \\to +\\infty$，得\n\n"
            "$$\n"
            "\\frac{l - \\varepsilon}{n+1} \\leq \\varliminf_{x \\to +\\infty} \\frac{f(x)}{x^{n+1}} \\leq \\varlimsup_{x \\to +\\infty} \\frac{f(x)}{x^{n+1}} \\leq \\frac{l + \\varepsilon}{n+1}.\n"
            "$$\n\n"
            "由 $\\varepsilon > 0$ 的任意性即证极限为 $\\frac{l}{n+1}$。当 $l = \\pm\\infty$ 时，将 $l - \\varepsilon$（或 $l + \\varepsilon$）换为任意大常数 $G > 0$（或 $-G$）同理可得极限为 $\\pm\\infty$。"
        ),
    },
    "MA-P-0230": {
        "primary": (
            "设函数 $f(x)$ 在点 $x = 0$ 处连续，并且\n\n"
            "$$\n"
            "\\lim_{x \\to 0} \\frac{f(2x) - f(x)}{x} = A.\n"
            "$$\n\n"
            "证明：$f'(0)$ 存在且 $f'(0) = A$。"
        ),
        "secondary": (
            "**解答.** 对任意 $\\varepsilon > 0$，存在 $\\delta > 0$ 使得当 $0 < |t| < \\delta$ 时有\n\n"
            "$$\n"
            "\\left| f(2t) - f(t) - A t \\right| < \\varepsilon |t|.\n"
            "$$\n\n"
            "对任意满足 $0 < |x| < \\delta$ 的 $x$ 与任意正整数 $n$，依次取 $t = \\frac{x}{2}, \\frac{x}{2^2}, \\dots, \\frac{x}{2^n}$ 并利用三角不等式累加，得\n\n"
            "$$\n"
            "\\left| f(x) - f\\left(\\frac{x}{2^n}\\right) - A x \\sum_{k=1}^{n} \\frac{1}{2^k} \\right| \\leq \\sum_{k=1}^{n} \\left| f\\left(\\frac{x}{2^{k-1}}\\right) - f\\left(\\frac{x}{2^k}\\right) - A \\frac{x}{2^k} \\right| < \\varepsilon |x| \\sum_{k=1}^{n} \\frac{1}{2^k} < \\varepsilon |x|.\n"
            "$$\n\n"
            "由于 $f$ 在 $x = 0$ 处连续，令 $n \\to \\infty$ 有 $f\\left(\\frac{x}{2^n}\\right) \\to f(0)$ 且 $\\sum_{k=1}^{n} \\frac{1}{2^k} \\to 1$，从而\n\n"
            "$$\n"
            "\\left| \\frac{f(x) - f(0)}{x} - A \\right| \\leq \\varepsilon \\quad (0 < |x| < \\delta),\n"
            "$$\n\n"
            "故 $f'(0)$ 存在且 $f'(0) = A$。"
        ),
    },
    "MA-P-0244": {
        "primary": (
            "设 $f(x)$ 在 $(a, b)$ 上有 $n$ 阶导数，且存在不全为 $0$ 的 $n+1$ 个常数 $a_0, a_1, a_2, \\ldots, a_n$，使得\n\n"
            "$$\n"
            "a_0 f(x) + a_1 f'(x) + \\cdots + a_n f^{(n)}(x) = 0.\n"
            "$$\n\n"
            "证明：$f(x)$ 在 $(a, b)$ 上存在任意阶导数。"
        ),
        "secondary": (
            "**解答.** 设 $m = \\max\\{k \\in \\{0, 1, \\dots, n\\} : a_k \\neq 0\\}$。若 $m = 0$，则 $a_0 f(x) = 0 \\Rightarrow f(x) \\equiv 0$，显然在 $(a, b)$ 上无穷次可导。\n\n"
            "若 $m \\geq 1$，则对一切 $x \\in (a, b)$ 有\n\n"
            "$$\n"
            "f^{(m)}(x) = -\\frac{1}{a_m} \\sum_{k=0}^{m-1} a_k f^{(k)}(x).\n"
            "$$\n\n"
            "用数学归纳法证明对一切整数 $r \\geq m$，$f^{(r)}(x)$ 在 $(a, b)$ 上存在：当 $r = m$ 时已知成立；假设对某 $r \\geq m$，$f$ 在 $(a, b)$ 上 $r$ 阶可导，则等式右端是 $f, f', \\dots, f^{(m-1)}$ 的线性组合，从而至少 $(r - m + 1)$ 阶可导，因此右端（即 $f^{(m)}$）在 $(a, b)$ 上 $(r - m + 1)$ 阶可导，故 $f^{(r+1)}(x) = (f^{(m)})^{(r-m+1)}(x)$ 在 $(a, b)$ 上存在。由归纳法即证 $f \\in C^{\\infty}(a, b)$。"
        ),
    },
    "MA-P-0255": {
        "primary": (
            "设\n"
            "$$\n"
            "f(x) = \\int_0^x \\frac{\\ln(1-t)}{t} \\, \\mathrm{d}t, \\quad -1 < x < 1,\n"
            "$$\n"
            "证明：\n"
            "$$\n"
            "f(x) + f(-x) = \\frac{1}{2} f(x^2).\n"
            "$$"
        ),
        "secondary": (
            "**解答.** 令 $g(x) = f(x) + f(-x) - \\frac{1}{2} f(x^2)$（$x \\in (-1, 1)$）。当 $x \\in (-1, 1) \\setminus \\{0\\}$ 时，由变上限积分求导公式得\n\n"
            "$$\n"
            "g'(x) = \\frac{\\ln(1-x)}{x} - \\frac{\\ln(1+x)}{-x} - \\frac{1}{2} \\cdot \\frac{\\ln(1-x^2)}{x^2} \\cdot 2x = \\frac{\\ln(1-x) + \\ln(1+x) - \\ln(1-x^2)}{x} = 0.\n"
            "$$\n\n"
            "又 $g(x)$ 在 $(-1, 1)$ 上连续（被积函数 $\\frac{\\ln(1-t)}{t}$ 在 $t=0$ 处可补充定义为 $-1$ 而连续），且 $g(0) = 0$，故在 $(-1, 1)$ 上恒有 $g(x) \\equiv g(0) = 0$，即 $f(x) + f(-x) = \\frac{1}{2} f(x^2)$。"
        ),
    },
    "MA-P-1113": {
        "primary": (
            "设 $f$ 连续可微，且 $f(0) = 0$，$f'(0) = 1$，记\n"
            "$$\n"
            "F(t) = \\iint_{x^2 + y^2 \\leq t^2} f(x^2 + y^2) \\, \\mathrm{d}x \\, \\mathrm{d}y, \\qquad t \\geq 0.\n"
            "$$\n"
            "证明：\n"
            "$$\n"
            "\\lim_{t \\to 0^+} \\frac{F(t)}{t^4} = \\frac{\\pi}{2}.\n"
            "$$"
        ),
        "secondary": (
            "**解答.** 采用极坐标变换 $x = r\\cos\\theta,\\; y = r\\sin\\theta$，得\n\n"
            "$$\n"
            "F(t) = \\int_0^{2\\pi} \\mathrm{d}\\theta \\int_0^t f(r^2) r \\, \\mathrm{d}r = \\pi \\int_0^{t^2} f(u) \\, \\mathrm{d}u \\quad (u = r^2).\n"
            "$$\n\n"
            "令 $s = t^2 \\to 0^+$，由 L'Hospital 法则结合 $f(0) = 0$、$f'(0) = 1$，有\n\n"
            "$$\n"
            "\\lim_{t \\to 0^+} \\frac{F(t)}{t^4} = \\pi \\lim_{s \\to 0^+} \\frac{\\int_0^s f(u)\\,\\mathrm{d}u}{s^2} = \\pi \\lim_{s \\to 0^+} \\frac{f(s)}{2s} = \\frac{\\pi}{2} f'(0) = \\frac{\\pi}{2}.\n"
            "$$"
        ),
    },
    "MA-P-0753": {
        "primary": (
            "通过本题验证幂级数的和函数与求函数的幂级数展开式是互逆运算：\n\n"
            "(1) 将函数 $\\frac{e^x}{1 - x}$ 展开为 $x$ 的幂级数（$|x| < 1$）；\n\n"
            "(2) 求幂级数 $\\sum_{n=1}^{\\infty} \\left(1 + \\frac{1}{2} + \\cdots + \\frac{1}{n}\\right) x^n$ 的和函数（$|x| < 1$）。"
        ),
        "secondary": (
            "**解答.**\n\n"
            "(1)\n\n"
            "$$\n"
            "\\frac{e^x}{1 - x} = \\frac{1}{1 - x} \\sum_{n=0}^{\\infty} \\frac{x^n}{n!} = \\sum_{n=0}^{\\infty} \\left( \\sum_{k=0}^{n} \\frac{1}{k!} \\right) x^n;\n"
            "$$\n\n"
            "(2)\n\n"
            "$$\n"
            "\\sum_{n=1}^{\\infty} \\left( 1 + \\frac{1}{2} + \\cdots + \\frac{1}{n} \\right) x^n = \\frac{1}{1 - x} \\sum_{n=1}^{\\infty} \\frac{x^n}{n} = -\\frac{\\ln(1 - x)}{1 - x}.\n"
            "$$"
        ),
    },
    "MA-P-0782": {
        "secondary": (
            "**解答.** 记延拓函数为 $F(x)$，则 $x \\in \\left[0, \\frac{\\pi}{2}\\right]$ 时，$F(x) = f(x)$。注意到改变有限个点的函数值，其积分不变，所以只需用对称性求出 $F(x)$ 在 $\\left(\\frac{\\pi}{2}, \\pi\\right)$、$\\left(-\\frac{\\pi}{2}, 0\\right)$ 及 $\\left(-\\pi, -\\frac{\\pi}{2}\\right)$ 的表达式。\n\n"
            "因目标级数仅含奇次余弦项 $\\cos(2n-1)x$，而 $\\cos(2n-1)x$ 是偶函数且关于 $x = \\frac{\\pi}{2}$ 中心反对称（即 $\\cos(2n-1)(\\pi - x) = -\\cos(2n-1)x$），故需使 $F(x)$ 在 $[-\\pi, \\pi]$ 上为偶函数，且在 $[0, \\pi]$ 上关于 $x = \\frac{\\pi}{2}$ 奇对称：\n\n"
            "$$\n"
            "F(x) = \\begin{cases}\n"
            "f(x), & x \\in \\left[0, \\frac{\\pi}{2}\\right], \\\\\n"
            "-f(\\pi - x), & x \\in \\left(\\frac{\\pi}{2}, \\pi\\right], \\\\\n"
            "f(-x), & x \\in \\left[-\\frac{\\pi}{2}, 0\\right), \\\\\n"
            "-f(\\pi + x), & x \\in \\left[-\\pi, -\\frac{\\pi}{2}\\right).\n"
            "\\end{cases}\n"
            "$$\n\n"
            "验证：由偶性知全部 $b_n = 0$；对偶数项 $a_{2k} = \\frac{2}{\\pi}\\int_0^{\\pi} F(x)\\cos(2kx)\\,\\mathrm{d}x$，因 $F(\\pi - x) = -F(x)$ 且 $\\cos(2k(\\pi - x)) = \\cos(2kx)$，故 $a_{2k} = 0$（$k = 0, 1, 2, \\dots$），所求傅里叶级数即为 $\\sum_{n=1}^{\\infty} a_{2n-1}\\cos(2n-1)x$。"
        ),
    },
}

MA_SUBSTRING_FIXES: dict[str, list[tuple[str, str, str]]] = {
    "MA-K-0030": [
        (
            "secondary",
            r"(1) $k>0$ 时，$\varlimsup\limits_{n\to\infty}(-kx_n)=-k\varlimsup\limits_{n\to\infty}x_n$，$\varliminf\limits_{n\to\infty}(-kx_n)=-k\varliminf\limits_{n\to\infty}x_n$；",
            r"(1) $k>0$ 时，$\varlimsup\limits_{n\to\infty}(-kx_n)=-k\varliminf\limits_{n\to\infty}x_n$，$\varliminf\limits_{n\to\infty}(-kx_n)=-k\varlimsup\limits_{n\to\infty}x_n$；",
        ),
        (
            "secondary",
            "\n\n上下极限可以解决很多递推数列的收敛问题，例如例题 1.4.8：",
            "",
        ),
    ],
    "MA-K-0351": [
        (
            "secondary",
            r"第 13 竃 f(x,t) dx - \varphi(t) 为关于 t 的连续函数，所以由保号性可知存在 \delta = \delta(t_0, M) > 0，使得 t \in U(t_0; \delta) \cap [a, b] 时，仍有",
            r"又 $\int_c^M f(x,t)\,\mathrm{d}x - \varphi(t)$ 为关于 $t$ 的连续函数，所以由保号性可知存在 $\delta = \delta(t_0, M) > 0$，使得 $t \in U(t_0; \delta) \cap [a, b]$ 时，仍有",
        ),
    ],
    "MA-P-0504": [
        (
            "secondary",
            "**证明.** 其中 $x_i = \\frac{i\\pi}{n}$",
            "**证明.** 将 $[0, 2\\pi]$ 等分为 $2n$ 个子区间 $[x_{i-1}, x_i]$，其中 $x_i = \\frac{i\\pi}{n}$",
        ),
    ],
    "MA-P-0676": [
        ("secondary", "康拓定理", "康托定理"),
    ],
    "CHENG2-P-9.4-Q3": [
        (
            "secondary",
            "方向 $(2,1,-1)$）$\n  \\iff 6x_0",
            "方向 $(2,1,-1)$）$\\iff 6x_0",
        ),
    ],
    "MA-CORE-4.2-05": [
        ("secondary", "\n\n### 端点法\n\n---", "\n\n---"),
        ("secondary", "\n### 端点法\n", "\n"),
    ],
    "MA-K-0078": [("secondary", "\n\n带有微分的问题", "")],
    "MA-K-0307": [("secondary", "\n\n---", "")],
    "MA-K-0369": [("primary", "得到的法向量，则¹", "得到的法向量，则")],
    "MA-K-0326": [("primary", "于是由一元函数的费马定理即得如下极值的必要条件：", "")],
    "MA-P-0209": [("primary", "\n\n利普希茨条件与导数", "")],
    "MA-P-0210": [("primary", "\n\n区间合并", "")],
    "MA-P-0211": [("primary", "\n\n函数四则运算与复合", "")],
    "MA-P-0213": [("primary", "\n\n周期函数的一致连续性", "")],
    "MA-P-0301": [("primary", "\n\n两个中值点的问题", "")],
    "MA-P-0067": [("secondary", "\n\n当然，还有很多其他可以求出通项公式的数列，以例题 1.4.14 为例：", "")],
    "MA-P-0073": [("secondary", "\n\n则上述例题就可以总结为下述命题．", "")],
    "MA-P-0102": [("secondary", "\n\n周期问题", "")],
    "MA-P-0149": [("secondary", "\n\n与自然对数底 $e$ 有关的极限", "")],
    "MA-P-0289": [("secondary", "\n\n带有积分的问题", "")],
    "MA-P-0292": [("secondary", "\n\n不等式问题", "")],
    "MA-P-0432": [("secondary", "\n\n有关 $x f(\\sin x)$ 的积分公式", "")],
    "MA-P-0439": [("secondary", "\n\n使用递推公式", "")],
    "MA-P-0460": [("secondary", "\n\n待定系数法构造辅助函数", "")],
    "MA-P-0493": [("secondary", "\n\n利用积分第二中值定理", "")],
    "MA-P-0494": [("secondary", "\n\n其他例题", "")],
    "MA-P-0557": [("secondary", "\n\n**特例.** 取整函数", "")],
    "MA-P-0679": [("secondary", "\n分有限段", "")],
    "MA-P-0833": [("secondary", "\n\n给定 $\\mathbb{R}^n$ 中的数集 $E$, 用 $E^c = \\mathbb{R}^n \\setminus E$ 表示 $E$ 的余集, 显然 $(E^c)^c = E$. 关于余集有如下的德摩根公式:", "")],
    "MA-P-0865": [("secondary", "\n\n---", "")],
    "MA-P-0959": [("secondary", "\n\n无界区域与分离变量法", "")],
    "MA-P-0989": [("secondary", "\n\n限制条件为开区域的问题", "")],
    "MA-P-1007": [("secondary", "\n\n积分号下微分法", "")],
}

_RE_PROVE_GOAL_IN_SEC = re.compile(
    r"^\*\*证明\.\*\*\s*([\s\S]+?)\n+(?=\*\*(?:解答|提示|解)\.\*\*)"
)


def _repair_split_prove_goals(entries: list[dict[str, Any]]) -> int:
    """将误切入 secondary 顶部的 `**证明.** <待证结论>` 迁回 primary（保留后续 `**解答.**`/`**提示.**`）。"""
    repaired = 0
    for e in entries:
        if e.get("category") != "problem" or not str(e.get("id", "")).startswith("MA-P-"):
            continue
        sec = (e.get("secondary") or "").strip()
        m = _RE_PROVE_GOAL_IN_SEC.match(sec)
        if not m:
            continue
        goal = m.group(1).strip()
        rest = sec[m.end() :].strip()
        pri = (e.get("primary") or "").strip()
        if goal and rest:
            e["primary"] = f"{pri}\n\n证明：{goal}"
            e["secondary"] = rest
            repaired += 1
    return repaired


def apply_ma_errata_patches(entries: list[dict[str, Any]]) -> int:
    """对数学分析条目应用精准勘误补丁与结构修复，返回修改条目数。"""
    patched = _repair_split_prove_goals(entries)
    for e in entries:
        eid = e["id"]
        changed = False
        fix = MA_ENTRY_FIXES.get(eid)
        if fix:
            for k, v in fix.items():
                if e.get(k) != v:
                    e[k] = v
                    changed = True
        sub_fixes = MA_SUBSTRING_FIXES.get(eid)
        if sub_fixes:
            for field, old_sub, new_sub in sub_fixes:
                cur = e.get(field, "") or ""
                if old_sub in cur:
                    e[field] = cur.replace(old_sub, new_sub)
                    changed = True
        if changed:
            patched += 1
    return patched
