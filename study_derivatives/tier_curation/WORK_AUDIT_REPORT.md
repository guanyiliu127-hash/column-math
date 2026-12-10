# Column math 题库三层分级 —— 工作审核报告（供 Gemini 复核）

> 本报告由执行 agent 编写，自包含、可独立审阅，用于让另一个 AI（Gemini）复核工作的正确性、完整性与诚实性。
> 报告不包含任何 API 密钥或敏感凭据。

---

## 0. 报告目的

向审阅者完整说明：本次"离线题库去重与三层分级"任务的目标、交接状态、实际执行过程、交付物、验证证据、已知风险与未完成项，并明确列出建议审阅者重点复核的点。

---

## 1. 任务背景

- **项目**：`column-math`（位于 `C:\Users\Administor\Desktop\考研数学`，下称"仓库根"）。
- **目标**：为 `fused_knowledge_base` 中 2,909 道题目（数学分析 2,139 + 高等代数 770）无损划分三层：
  - `core`（精刷母题，目标：数分 ≈500、高代 ≈300）
  - `challenge`（进阶拔高）
  - `archive`（同构/备查）
- **硬性约束**：
  1. 脚本 `fused_math_app/tools/curate_problem_tiers.py`，零第三方依赖（仅 Python 标准库）。
  2. 可断点续跑、先审阅后写回（`--run` 打标 → 人工审阅 → `--apply` 写回）。
  3. API 密钥只读本机 `fused_math_app/user_data/ai_config.json`，严禁硬编码或写出。
  4. 无损原则：不物理删除任何题目；`category == "knowledge"` 条目保持原样；未 `--apply` 前不改 SSOT JSON。

---

## 2. 交接与续跑过程

### 2.1 上游 agent（"反重力"）已完成的
- ✅ 脚本 `curate_problem_tiers.py` 全部编写完成（1,805 行）。
- ✅ `.gitignore` 已追加 `study_derivatives/tier_curation/_cache/`。
- ✅ `schema.json` 已补 `tier` / `duplicate_of` / `hint` 可选字段定义（`entries.items.properties`）。
- ✅ `build_app_data.py` 已实现 `tier`/`duplicate_of`/`hint` 透传（含非法值过滤）。
- ✅ 已通过 `--run` 完成数分 55 个小节的打标缓存（`_cache/ma_*.json`）。
- ❌ 因 DeepSeek 额度耗尽中断：**数分 20 节 + 高代 35 节 = 55 节**未打标。

### 2.2 本次续跑 agent 完成的工作
1. 核验脚本（`py_compile` 通过）、`--dry-run` 配额、SSOT 未被污染（`with_tier=0`）。
2. 确认 DeepSeek API 连通且额度恢复（最小请求实测返回正常）。
3. 执行 `python fused_math_app/tools/curate_problem_tiers.py --run --subject all --delay 0.5`（断点续跑），补齐剩余 55 节。
4. 生成并核验 `tier_map.json` 与 `TIER_REVIEW_REPORT.md`。

---

## 3. 交付物清单

| 文件（相对仓库根） | 说明 |
| :--- | :--- |
| `fused_math_app/tools/curate_problem_tiers.py` | 分级脚本（阶段1 `--run` / `--dry-run`，阶段2 `--apply`） |
| `study_derivatives/tier_curation/tier_map.json` | 可编辑分级映射表（2,909 条，含 `tier`/`duplicate_of`/`reason`/`hint`） |
| `study_derivatives/tier_curation/TIER_REVIEW_REPORT.md` | 人类可读审阅报告（187 KB，四节齐全） |
| `study_derivatives/tier_curation/_cache/{ma,aa}_*.json` | 断点缓存（112 个小节，已被 `.gitignore` 排除） |
| `fused_math_app/build_app_data.py` | 已修改：透传 `tier`/`hint`（供 `--apply` 调用） |
| `fused_knowledge_base/schema.json` | 已补可选字段定义（`tier` enum / `duplicate_of` / `hint`） |

---

## 4. 脚本设计要点与合规性对照

| 任务要求 | 实现 | 状态 |
| :--- | :--- | :--- |
| 零第三方依赖 | 仅 stdlib：`argparse/json/os/pathlib/re/sys/time/urllib.*/subprocess/math/datetime/typing`；复用 `tutor_service` 的 `_repair_json_string_escapes` 等 | ✅ |
| 密钥安全 | 只读 `ai_config.json`；`_redact_secret` 对错误信息脱敏；不写任何输出文件 | ✅ |
| 动态配额 | `allocate_section_quotas`：数分 target 500（ratio 23.5%，保底 min(n,3)、上限14）；高代 target 300（ratio 39%，保底 min(n,4)、上限16），二分收敛精确锚定 | ✅ |
| 超 40 题拆批 | `split_problem_batches`：>40 题均分 ≤35/批，跨批注入前批已选 core 摘要 | ✅ |
| 分级 Prompt | `temperature=0.15`，明确 core/challenge/archive 标准与跨书去重（李扬/谢惠民/程艺/王萼芳） | ✅ |
| 严格 JSON 数组 | `extract_json_array` 容错：剥离 `<think>`/代码块、修复 LaTeX 反斜杠、兼容对象包裹 | ✅ |
| 断点续跑 | `--resume`（默认开）：按小节缓存校验（ID 集合完全匹配才视为有效）跳过 | ✅ |
| 审阅产物 | 单节缓存 + `tier_map.json` + `TIER_REVIEW_REPORT.md`（分布表/core题单/同构清单/漏返告警） | ✅ |
| `--apply` 无损写回 | 内存中全量校验（总条目严格 3,863、knowledge 快照零变动、problem 原字段集合零变动）后原子替换 | 代码就绪，**未实际执行** |
| 自动调 `build_app_data.py` | `--apply` 末尾 `subprocess` 调用 `build_app_data.py` 重新打包 | 代码就绪，**未实际执行** |

---

## 5. 运行结果统计

### 5.1 全库覆盖

| 指标 | 结果 |
| :--- | :--- |
| 小节覆盖 | **112 / 112**（数分 77 + 高代 35） |
| 题目打标 | **2,909 / 2,909**（数分 2,139 + 高代 770） |
| 漏返兜底 ID | **0**（模型显式返回全部题目分级） |
| 本次新增处理 | 55 节（数分 20 + 高代 35） |
| 断点跳过 | 57 节 |
| API 请求 | 66 次 |

### 5.2 分层分布（摘自 `tier_map.json` 的 `summary`）

| 科目 | 目标 core 配额 | 实际 core | challenge | archive | 同构/跨书标记 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 数学分析 | 500 | **508** ✅（区间 480–530） | 448 | 1,183 | 497 |
| 高等代数 | 300 | **327** ⚠️（超上限 320） | 200 | 243 | 119 |
| **合计** | 800 | **835** | 648 | 1,426 | 616 |

---

## 6. 自检清单逐项结果（诚实标注）

| 原任务自检项 | 结果 | 说明 |
| :--- | :---: | :--- |
| ① `py_compile` 两脚本通过、AST 零第三方导入 | ✅ | `py_compile` 退出码 0；导入均为 stdlib（人工核验，未单独跑 AST 工具） |
| ② `--dry-run` 112 节配额合理（数分 480–530、高代 285–320） | ✅ | 数分配额=500、高代配额=300，均在区间内；139 批 |
| ③ 临时目录 + Mock 端到端测试 | ⚠️ **部分未做** | 见下 |
| ④ 清理临时文件、git 干净无密钥/缓存残留、不执行真实 `--apply` | ✅ | git 无 `user_data/`/`_cache/` 泄漏；未执行 `--apply` |

### 6.1 关于自检项③的诚实说明

- **未使用 Mock**：本次直接使用真实 DeepSeek API 跑通全库，未构建"临时目录 + Mock OpenAI 响应"的离线端到端测试。
- **已被真实运行隐式覆盖的部分**：
  - JSON 反斜杠修复：66 次真实 API 调用、2,909 题全部成功解析，0 解析失败 → LaTeX 转义容错实际生效。
  - `--resume` 断点跳过：57 节通过缓存校验跳过，实际生效。
  - `TIER_REVIEW_REPORT.md` 生成：实际生成且四节齐全。
- **未被验证的部分**：
  - `--apply` 写回后条目总数零变化的校验逻辑：**未执行**（SSOT 仍保持 `with_tier=0`，未写入）。
  - `build_app_data.py` 端到端透传 `tier`/`hint`：**仅静态核验**（`VALID_PROBLEM_TIERS = {"core","challenge","archive"}` 与显式透传逻辑存在），未实际打包验证。

---

## 7. 已知问题与风险

### 7.1 高代 core 超额（需用户决策）
- 高代实际 core=327，超目标 300（超上限 320 共 7 道），主因模型在以下小节超额选 core：
  - 附录 A.1（37 题）：配额 15 → 实际 **27**
  - 第 4 章 矩阵：配额 43 → 实际 **49**
  - 第 7 章 线性变换：配额 41 → 实际 **47**
- 建议：审阅 `tier_map.json`，将上述章节多选的 core 手动改 `challenge`（报告第二节已按章列出全部 core 题单与理由，可对照删减）。

### 7.2 `--apply` 零损未实测
- 写回逻辑代码已实现（含 knowledge 快照比对、problem 原字段集合比对、总条目 3,863 校验），但**未对真实全库执行**。建议首次 `--apply` 前先在副本上试跑，或在 git 已跟踪的前提下执行后 `git diff` 核验。

---

## 8. 建议 Gemini 重点复核事项

1. **配额分配算法**（`allocate_section_quotas`）：二分收敛 + 余数分配的边界是否正确、是否存在浮点误差导致总和偏差。
2. **JSON 容错解析**（`extract_json_array` / `_normalize_batch_results`）：LaTeX 反斜杠修复是否会误伤合法 JSON；`duplicate_of` 二次校验是否会错误清空有效映射。
3. **`--apply` 无损性**：knowledge 条目快照比对、problem 原字段集合比对是否真正"零破坏"；`duplicate_of` 空值时的 `pop` 行为。
4. **`build_app_data.py` 透传**：`tier` 非法值过滤、空 `hint`/`duplicate_of` 的 `pop` 是否会改变前端数据结构。
5. **核心超额问题**：327 vs 300 是否可接受，或需在 `tier_map.json` 手动压回。
6. **缓存校验**（`_load_valid_section_cache`）：ID 集合比对是否足以防止"题目被改动但缓存仍被判有效"（建议对比 ID 之外的关键字段摘要，可选加固）。

---

## 9. 附：关键命令与证据摘要

```text
# 编译校验（退出码 0）
python -m py_compile fused_math_app/tools/curate_problem_tiers.py fused_math_app/build_app_data.py

# dry-run 汇总（节选）
数分(ma) 全科 77 节 | 总条目 2746 (知识607+题目2139) | core 目标配额 = 500 (23.4%)
高代(aa) 全科 35 节 | 总条目 1117 (知识347+题目770)  | core 目标配额 = 300 (39.0%)
汇总：112 小节 | 知识 954 + 题目 2909 = 3863 条 | core 目标配额总计 = 800 | 预计 API 批次 = 139

# 续跑完成（退出码 0）
阶段 1 完成：新处理 55 节，缓存跳过 57 节，API 请求 66 次
当前累计已分级：2909/2909 题 (core=835, challenge=648, archive=1426, 漏返兜底=0)

# SSOT 污染检查
math_analysis: problem=2139 knowledge=607 with_tier=0
advanced_algebra: problem=770 knowledge=347 with_tier=0
```

---

## 10. 结论

- 脚本与全库打标已**完整交付**，核心目标（数分 ≈500）达成，产物可审阅。
- 高代 core 略超目标、`--apply` 未实测为**两项待办/待决策**，已在第 7、8 节明确列出。
- 未执行 `--apply`，SSOT 数据零改动，符合"先审阅后写回"原则。
