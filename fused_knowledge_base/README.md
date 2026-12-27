# 考研数学多书深度融合规范知识库（SSOT v3.0.0 · Math 2.0/3.0 全书 35 篇原子图谱版）

本知识库严格以 **华东师范大学《数学分析》（第五版）**（23 章 + 附录Ⅰ）与 **王萼芳、石生明《高等代数》（第五版）**（10 章 + 附录）的定理与章节顺序为主线，**100% 完成了全书全部 35 篇（112 小节）的深度视觉精读、多书融合与原子级知识工程结构化**（规范化打包共 **3,897 个原子节点**：数学分析 2,763 条 + 高等代数 1,134 条，含 **954 条理论节点**与 **2,943 道题目节点**），完整涵盖：
- **数学分析四书融合**：华东师大第 5 版主线 + 谢惠民《数学分析习题课讲义》上/下册与答案重排版 + 程艺《数学分析讲义》一至三册 + 李扬《数学分析强化讲义》
- **高等代数两书深度融合**：王萼芳第 5 版主线（含补全缺失第 206–207 页）+ 王高代全书 10 章补充题、第 10 章全量习题、全书总习题 1–40 及附录四循环分解 + 李扬《高等代数强化讲义》
- **Math 2.0 / 3.0 与 SSOT v3.0.0 规范扩展**（[`spec_v3/`](spec_v3/) + [`schema.json`](schema.json) + [`llms.txt`](llms.txt)）：
  - **原子有向无环图（DAG）**：954 条理论节点含 2,691 条 `uses_ids` 无环依赖边、`equiv_ids` 对称等价边与 32 条 `refutes` 反例缺失前提证伪边；2,943 道题目 100% 挂接 `related_knowledge_ids`；
  - **陈述与多证法解耦**：69 条多证法/多解法条目在保留 `secondary` 原文基础上解耦为结构化 `proofs[]`；
  - **三级考点树、难度锚点与统一符号注册表**：`spec_v3/taxonomy_v3.json`（数分 92 考点 + 高代 59 考点与正交解题手法词表）、`spec_v3/difficulty_anchors_v3.json`（`L1–L5` 四维难度锚点）、`spec_v3/notation_registry.json`（跨六书 15 项易混淆记号约定与零歧义排版宏规范）及构建期离线索引 `llms.txt`。

## 一、全库融合规模总览（35/35 篇 100% 深度入库）

| 学科主线 | 篇数 | 主线小节 | 主线核心定理 | 多书深化 | 原书精读命题/深化 | 原书精读习题组 | 李扬结论（100%） | 李扬例题（100%） | 入口文件 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **数学分析**（华东师大第5版） | **24/24 ✅** | 77 | 118 | 84 | **112** | **215** | 390 | 1282 | [INDEX.md](math_analysis/INDEX.md) / [JSON](math_analysis/fused_math_analysis.json) |
| **高等代数**（王萼芳第5版） | **11/11 ✅** | 35 | 37 | 35 | **18** | **35** | 333 | 633 | [INDEX.md](advanced_algebra/INDEX.md) / [JSON](advanced_algebra/fused_advanced_algebra.json) |
| **总计** | **35/35 篇 ✅** | **112** | **155** | **119** | **130** | **250** | **723** | **1915** | [schema.json](schema.json) |

## 二、每节统一七层融合结构（Markdown 与 JSON 一一对应）

1. **主线定义与核心定理（`core_theorems`）**：严格按华师大 / 王高代第五版排列
2. **多书融合深化、反例与方法论（`fusion_notes`）**：跨书贯通与核心反例矩阵
3. **原书视觉精读命题与典例（`supplement_knowledge`）**：谢惠民 / 程艺 / 王高代原书核心命题、多证法与经典专题
4. **李扬强化结论与命题（`liyang_knowledge`）**：全量 723 条按小节精确重排
5. **原书视觉精读习题与完整解答（`supplement_problems`）**：谢惠民练习题与参考题、程艺一至三册习题、王高代全书补充题/第10章习题/总习题 1–40
6. **李扬配套例题挂靠（`liyang_problems`）**：全量 1,915 题按小节精确挂靠，解答默认折叠防剧透
7. **原书 PDF 精确定位（`xie_cheng_refs`）**：保留精确 1-indexed PDF 页码，可随时调用 [render_pages.py](../规划与目录索引/pdf_index/render_pages.py) 溯源核查

## 三、下游项目快速接入示例（Python）

```python
import json

ma = json.load(open("fused_knowledge_base/math_analysis/fused_math_analysis.json", encoding="utf-8"))
aa = json.load(open("fused_knowledge_base/advanced_algebra/fused_advanced_algebra.json", encoding="utf-8"))

# 示例：列出数学分析第 23 章（向量函数微分学）所有融合命题与程艺/谢惠民习题
ch23 = next(c for c in ma["chapters"] if c["number"] == 23)
for sec in ch23["sections"]:
    print(sec["id"], sec["title"], sec["counts"])
```
