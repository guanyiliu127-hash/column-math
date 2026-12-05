# 更新日志 (Changelog)

记录 **Column math · 考研数学离线多书融合工作台** 的重要版本迭代与功能更新。

---

## [v4.3.5] - 2026-12-05 · 全库严格审查勘误、三模式框架修复与安全/状态同步加固

围绕全库 **3,936 条规范化条目**（数学分析 2,778 条 + 高等代数 1,158 条）、三大交互模式、Anki 衍生管线及本地桌面端服务完成全量严格审查与系统性修复。

### 内容与数据管线修复 (Corpus & Pipeline)
- **补充题拆分与标题/答案对齐**（`fused_math_app/dedup_and_merge.py`）：
  - 引入 `kind_tag` 命名空间隔离与二分图 1-to-1 配对，彻底修复多题拆分卡标题沿用旧组标题、题干与解答错位问题（`parents=214 | dup_secondary=0 | bad_titles=0 | cross_kind=0`）。
  - 统一清理标题尾部范围后缀、孤立 `###` 标题、`$—$` 及非标准 `\arccot`（替换为 `\operatorname{arccot}`），并升级规范化结构版本至 `SCHEMA_VERSION = "4.1.0"`。
  - 修复 `THEOREM_MERGES` / `COROLLARY_FOLDS` 归拢规则（合并重复 `MA-CORE-4.2-05`、修正 `MA-K-0044/0045` 归属、推论块内 `$$` 前自动补空行），清理失效补丁。
- **数学分析全库勘误补丁**（新增 `fused_math_app/ma_errata_patch.py`）：
  - 批量修复 71 条 `MA-P-*` 条目中 `**证明.**` 待证目标被误切入解答区的问题（`_repair_split_prove_goals`）。
  - 修正 `MA-K-0030` 上下极限表述互换、`MA-K-0321` / `MA-K-0220` / `MA-K-0351` 等定理与 OCR 错漏，以及 `MA-P-0733/0734/0735/0737/0753/0782/0105/0230/0244/0255/1113`、`CHENG2-P-9.4-Q3`、`MA-CORE-4.2-05` 等多条习题题干与公式错漏。
- **高等代数全库勘误补丁**（`fused_math_app/aa_errata_patch.py`）：
  - 将高代勘误拆分为合并前（`apply_aa_entry_fixes`）与合并后（`apply_aa_substring_fixes`）两阶段执行，修复原合并后补丁失效导致 `WANG-1.4-BEZOUT` 与 `AA-CORE-1.5-01` 残留原始 OCR 的问题。
  - 修正 `AA-P-0154`、`AA-P-0276` 缺漏第 (2) 问、`AA-P-0195`、`AA-P-0614`（`=` → `\neq`）、`AA-K-0295` 复内积共轭、`AA-K-0183` 冗余 `\{`、`$CTC$` → `$C^{T}C$`、6 处浮动矩阵下标、题干泄露分析段及 11 处 OCR 乱码块。
- **Mode 2 知识骨架与衍生品管线优化**（`fused_math_app/knowledge_framework.py` + `study_derivatives/build_derivatives.py` + `verify_derivatives.py`）：
  - 修复 `_causal_role_tier` 误判 `bucket == "core"` 导致大量教材核心定理被降级的问题，补全 `MA_BARE_TITLE_MAP` 并收紧骨架关键词与标题清洗正则。
  - 收紧反例检索规则，消除泛定理误命中（反例 Anki 速记包精炼为 125 张高质量卡片），修复 Anki MathJax HTML 嵌套 `<p>`、`\$` 转义及确定性 `nid/cid` 生成。
  - 在 `verify_derivatives.py` 中新增全库拆分完整性审计、`.apkg` 嵌套标签检查与 3,936 条目全库卫生断言。

### 前端交互、安全与状态同步加固 (Frontend & Security)
- **桌面端本地服务安全加固**（`fused_math_app/launcher.py` + `tutor_service.py`）：
  - 新增静态路径白名单拦截（禁止通过 HTTP 访问 `user_data/`、`*.py` 与点文件）及目录列表 403 响应。
  - 为 `/api/*` 请求补充 `Host` / `Origin` / `Content-Type: application/json` 校验，阻断本地 CSRF；更改 `base_url` 源站时不再复用旧 `api_key`，防止密钥外泄；`/api/backup` 改为流式传输，并缓存 Win32 `HICON` 句柄。
- **前端三模式状态与渲染修复**（`app.js` + `js/*.js` + `style.css` + `index.html`）：
  - KaTeX 渲染切换为 `trust: false`；`executeImport` 校验图片 Data URL 合法性；`applyIdRedirects` 支持传递重定向与笔记/附图合并，`loadUserProgress` 按模块隔离异常。
  - 修复 `switchSubject` 异步竞态、`jumpToEntryAnchor` 未清空旧标签/搜索词、单题流快捷键越界、类型/难度筛选未同步持久化模式与重置计时器、Layer 04 图谱标签页异步竞态及窄屏表格横向滚动溢出。
  - 修正 `tutor_engine.js` 学科前缀识别（兼容 `WANG-`/`XIE-`/`CHENG`），分离错因微标与 SRS 槽位，更新全局条目基数为 `2,778` / `1,158`，优化深色主题对比度与侧栏层级。

---

## [v4.3.0] - 2026-12-04 · 演草推敲 AI 助教、Trace Forest 错因档案与 2028 离线规划台

### 新增功能 (Features)
- **Layer 04 演草推敲边注式助教**（`fused_math_app/tutor_service.py` + `js/tutor_engine.js` + `tutor_panel.css`）：
  - Layer 04 侧窗升级为四标签页（`详览笔记 / 逻辑图谱 / 演草推敲 / 错因档案`）。
  - 内置 **提示思路（hint）/ 核验推导（verify）/ 同源变式（variant）** 三档推演模式：纯 Python 标准库提供 OpenAI 兼容 SSE 流式代理，自动注入当前条目原文、SKG 逻辑图谱邻域依赖（1–2 跳）与历史错因/反思；推演正文中的条目编号（如 `MA-CORE-7.1-01`）自动转为原文直达按钮。
  - 新增 `SYS -> 推演接口配置` 弹窗（支持连通性测试与本地模型端点），密钥仅存于本机 `fused_math_app/user_data/ai_config.json` 且不纳入 Git；纯 `file://` 打开时自动只读降级，原有离线能力不受影响。
- **Trace Forest 终身记忆与错因档案联动**：
  - 一键将演草对话提炼归档为结构化学习轨迹（`traces`）、薄弱点档案（`Dw`：`unknown / partially_known / known_well`）与教学偏好反思（`Dr`），支持 BM25 跨条目检索召回及 `user_data/history/` 滚动快照保护。
  - 错因档案反哺主界面：卡片头显示「待巩固」微标，在「未掌握 / 待复盘」队列中优先置顶存在待巩固薄弱点的条目，并联动 `progression_engine.js` 短板专题排行与 JSON 备份合并/覆盖导入导出。
- **`Column plan 2028` 全离线重写**（`规划与目录索引/2028.html`）：
  - 移除 Tailwind / Chart.js / Google Fonts 等全部外网 CDN 依赖，采用与主工作台一致的暖白/深色纸墨样式、本地 SAO 字体与 184 天（高代 70 天 + 数分 114 天）进度打卡及本地 PDF 映射。

### 仓库清理与可复现性优化 (Repository & Reproducibility)
- **目录规范化**：移除项目根文件夹及 `原书PDF资料/` 下子目录的数字序号前缀（`01_`–`05_`），同步更新全部代码、`.gitignore`、Markdown 相对路径索引及 `README.md` 复现指南。
- **精简媒体产物**：仅保留最新 `Column_math_v4.2_全功能演示.mp4`，清理旧版演示视频、剪映中间底片/字幕/脚本及冗余壁纸原图。
- **跨平台与便携性修复**：`launcher.py` 兼容 Windows/macOS/Linux 浏览器探测与默认打开方式；`build_boot_audio.py` 移除本机绝对路径硬编码；全库 Markdown 文档中的 `file:///c:/Users/...` 链接全部转换为跨平台相对路径。

---

## [v4.2.0] - 2026-12-02 · 全局等级重塑、考研六维能力雷达与短板一键特训

本次更新针对原有仅按单科“已掌握占比”线性换算的 `LV.` 展示进行了彻底重构，赋予等级系统真实的考研掌握深度度量、防灌水机制与可落地的学习反馈闭环。

### 新增功能 (Features)
- **双科全局账号等级（`LV.1 – LV.100`）**：
  - 合并 **数学分析（2,786 条）** 与 **高等代数（1,159 条）** 共 **3,945 条**统一结算全局等级，首科渲染后在后台静默预加载另一学科。
  - 启动过场大厅（`sao_launcher.js`）顶部同步展示全局等级与当前称号，并保留各科独立攻略率显示。
- **真实考研深度 EXP 算法与防灌水设计**（`fused_math_app/js/progression_engine.js`）：
  - **难度 × SRS 轮次阶梯权重**：按 `基础 (10)` / `强化 (16)` / `压轴 (25)` 加权；首次点亮「已掌握」仅获 `50%` 经验，随第 2–5 轮 SRS 间隔复盘逐步解锁 `68% → 82% → 92% → 100%`。
  - **额外累计经验池（封顶 ~10%）**：每日首次有效学习（掌握、复盘或首写笔记/附图）自动记连续打卡（`20 + min(streak, 10) × 3` EXP），按时清理到期复盘额外奖励 `+50%` 基础分，个人笔记 `+4 EXP/条`；同时受全池 10% 上限与自身掌握分比例约束，确保 `LV.100` 必须靠全库高轮次真掌握达成。
  - **前快后稳升级曲线**：采用指数 `1.45` 凸曲线（`LV.100` 门槛 `67,191 EXP`），兼顾前期正反馈与后期“全书制霸”厚重感。
- **SAO 阶梯称号体系与升级横幅**：
  - 新增 `LV.1 起始之街旅人` 至 `LV.100 艾恩葛朗特制霸者` 共 10 档称号，支持在档案页自由切换已解锁称号。
  - 跨级瞬间弹出 SAO 风格 `LEVEL UP` 提示横幅与音效；历史进度迁移静默初始化等级基线，不触发误弹窗。
- **统一三标签页 SAO 战力档案面板**（`fused_math_app/js/hakoniwa_ui.js`）：
  - **Tab 1 · 角色战力与六维雷达**：纯离线 SVG 六维能力雷达图（`数分战力 / 高代战力 / 理论根基 / 解题实战 / 压轴攻坚 / 复盘稳固`）+ 下一解锁称号预览 + 智能短板诊断与「一键攻克当前短板」「清理到期复盘」「最薄弱专题直达」。
  - **Tab 2 · 双科各章掌握度**：整合原各章统计，支持数分/高代切换与点击章节直达融合书本流。
  - **Tab 3 · 经验规则与成长日志**：透明展示经验构成明细、公式说明与最近 40 条成长记录（60 秒内同条目同类型操作自动去重）。
- **「未掌握」状态筛选**：
  - 攻略队列新增 `unmastered`（未掌握）筛选按钮与计数，支持与单题流、短板一键特训联动。

### 优化与修复 (Improvements & Fixes)
- **章节明细渲染加速**：Tab 2 直接复用 `computeProgressionSnapshot()` 预聚合的 `chapterRows`，避免切页时重复遍历全库条目。
- **筛选闭环优化**：已选筛选回显条（`activeFiltersBar`）新增 `队列：... ×` 标签并接入「清除筛选」全量重置；按 `Esc` 键同步收起升级横幅。
- **窄屏/分屏 HUD 适配**：调整 `<= 820px` 响应式布局，分屏对照 PDF 时保留顶栏紧凑 `LV.x` 与经验条入口。
- **持久化兼容**：`xpProfile` 全面接入 `IndexedDB`、`localStorage` 与 JSON 备份的合并/覆盖导入导出链路。

---

## [v4.1.0] - 2026-12-01 · 数据管线修复、桌面端启动器与开场动画优化
- 修复上游数据管线、UI 交互细节与启动器挂起、开场动画卡顿问题。
- 补全桌面启动器 `launcher.py` 独立浏览器 profile 缓存清理与自动本地硬盘备份。
- 随仓库提供完整离线壁纸、SAO 过场音效、开机动画素材与全功能演示视频。
