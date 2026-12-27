# 更新日志 (Changelog)

记录 **Column math · 考研数学离线多书融合工作台** 的重要版本迭代与功能更新。

---

## [v4.7.0] - 2026-12-28 · Math 2.0 原子级因果图谱、多证法胶囊解耦、SSOT v3.0.0 三级考点题库架构、Math 3.0 符号注册表与 Agent 检索层

在 **100% 保持纯静态 `file://` 离线双击运行与桌面端零第三方依赖（仅 Python 标准库）** 的前提下，完成 **Math 2.0**（原子化有向知识图谱、陈述与证明解耦、`llms.txt` 原生检索）、**SSOT v3.0.0**（三级考点树、`L1–L5` 阶梯难度、跨书无剧透母题/变式融合）与 **Math 3.0**（跨全书统一符号注册表与构建期强审计）知识工程升级；全库定型为 **3,897 个原子节点**（数学分析 2,763 条 + 高等代数 1,134 条，含 954 条理论节点 + 2,943 道题目节点，442 条历史 `idRedirects` 0 断链）：

### 1. Math 2.0 条目级原子有向无环图与双尺度图谱联动
- **SSOT 原子级依赖边与反例证伪边**（`fused_math_app/tools/enrich_math2_ssot.py`、`fused_knowledge_base/schema.json`）：
  - 为全库 **954 条**理论知识节点构建严格无环有向前置依赖边 `uses_ids`（共 **2,691 条**，经 DFS 拓扑环检测 **0 有向环**）、对称逻辑等价边 `equiv_ids` 与反例精确证伪边 `refutes: [{ target_id, condition }]`（**32 条**边界缺失前提诊断）。
  - 补齐剩余 1,307 道题目的 `related_knowledge_ids`，实现全库 **2,943 / 2,943 道（100%）** 题目精确挂接核心理论节点。
- **双尺度可视化与刷题防剧透保护**（`fused_math_app/js/graph_engine.js`、`js/ui_drawer.js`）：
  - Layer 04「逻辑图谱」标签页升级为**当前条目局部因果子图（Atomic Ego-Graph）**，支持查看前置引理、等价定理、证伪反例（带缺失条件说明）与代表母题，支持节点原地漫游并一键切换至 `#graphModal` 全屏混合 HTML+SVG Bézier 原子画布（新增绯红虚线反例证伪边）。
  - 刷题模式未展开解答前自动启用**防剧透遮罩**，默认隐藏题目依赖的破题定理名称，支持手动解锁或展开解答后自动显露。

### 2. Math 3.0 跨六书统一符号注册表与安全宏归一
- **符号注册表与零歧义宏归一**（`fused_knowledge_base/spec_v3/notation_registry.json`）：
  - 建立涵盖华东师大、谢惠民、程艺、王萼芳、李扬双科共 **15 项高频跨书记号与定义易错对照**（如王高代转置 $A'$ vs 导数 $f'$、伴随阵 $A^*$ vs 复共轭转置、凸函数 $f''\ge 0$ 数学系标准 vs 工科教材、复内积线性变元约定等）及 **3 类强校验排版宏规范**。
  - 全库安全归一 **85 处**零歧义排版宏（`\limsup/\liminf` → `\varlimsup/\varliminf`、`\text{Ker/Im/Re/rank/tr/diag/span/sgn/lcm/grad/div/curl/rot}` → `\operatorname{...}`），同步重刷双科 35 篇 Markdown 与 4 套 Anki 卡包。
- **离线符号速查弹窗与上下文微标**（`fused_math_app/index.html`、`js/ui_modals.js`）：
  - `SYS` 菜单新增「多书符号与约定对照」离线速查面板（支持学科切换与关键词即时检索）；Layer 04 详览区为命中易混淆记号的条目自动挂载可点击的符号约定微标。

### 3. Math 2.0 陈述与多证法解耦（`proofs[]` 胶囊切换）
- 在保留原 `secondary` 供全文检索、Anki 导出与打印兜底的基础上，将全库 **69 条**一定理多证 / 一题多解（含跨书合并【另解】）解耦为结构化 `proofs[]`（含手法短标签、单证法 `uses_ids` 及可选公共导语 `proof_preamble`）。
- Layer 03 卡片与 Layer 04 侧栏同步支持**证法胶囊单切**与**「全部对比」**并排浏览；A4 打印（`css/print.css`）自动平铺输出全部证法。

### 4. SSOT v3.0.0 三级考点树、L1–L5 阶梯题库架构与双科跨书融合试点
- **双科三级考点规范与难度锚点**（`fused_knowledge_base/spec_v3/taxonomy_v3.json`、`difficulty_anchors_v3.json`、`tools/build_v3_spec.py`）：
  - 建立双科「模块 → 专题 → 细粒度考点」三级考点树（数学分析 **9 模块 / 28 专题 / 92 考点 / 24 项正交解题手法**；高等代数 **6 模块 / 18 专题 / 59 考点 / 22 项正交解题手法**）与 `L1–L5` 四维难度打分锚点（思维跨度 / 构造深度 / 综合广度 + 独立计算量标注）。
- **双科跨书无剧透题库重构试点**（`tools/pilot_ingest_textbooks.py`、`tools/rebuild_v3_bank.py`、`study_derivatives/v3_redesign/PILOT_REVIEW_REPORT.md`）：
  - 完成**数分第二章数列极限（186 题：母题 125 + 变式 61）**与**高代第四章矩阵（127 题：母题 94 + 变式 33）**跨书融合试点：新补录原书核心习题留存 44 题，将 17 道跨书完全同题合并为 14 道多书融合题（`merged_sources` 保留全量原书定位）。
  - 全面赋予无剧透数学对象语义标题 `semantic_title`，正交解耦 `L1–L5` 纯难度与题族角色（`mother` 代表母题 / `variant` 平行变式），刷题未展开前隐藏原书出处与破题手法，展开解答后显露多书合并出处矩阵与 PDF 页码直达。
- **前端细粒度考点与阶梯刷题交互**（`js/filter_engine.js`、`js/ui_hub.js`、`js/ui_desk.js`、`app.js`、`launcher.py`）：
  - 新增细粒度考点二级筛选条（超长自动折叠展开）、`L1–L5` 多选难度胶囊与阶段预设、正交解题手法标签筛选、母题卡片内「平行变式组」折叠抽屉与全列表平铺开关。
  - 支持在卡片解答区一键手动微调题目 `L1–L5` 档位与所属主考点（`v3Overrides` 本地持久化 + 桌面端 `/api/v3_overrides` 双向落盘同步）；修复 SAO 传送门 `enterFromPortal` 异常时遮罩层安全收起兜底（`sao_launcher.js`）。

### 5. Agent-Native 本地检索层（`llms.txt` + `/api/kb/*`）与亚丝娜深度锚定
- **构建期离线 `llms.txt` 与桌面只读 API**（`study_derivatives/build_derivatives.py`、`fused_math_app/tutor_service.py`、`launcher.py`）：
  - 自动生成 `fused_knowledge_base/llms.txt`（43.0 KB，同步镜像至 `fused_math_app/llms.txt`）。
  - 桌面服务新增只读端点：`GET /llms.txt`、`/api/kb/nodes.json`、`/api/kb/entry/<id>.json`（自动解析 442 条 `idRedirects` 并附入边/反例/符号约定）、`/api/kb/entry/<id>.md`、`/api/kb/subgraph/<id>?hops=2`、`/api/kb/search?q=...`（毫秒级 BM25 检索）与 `/api/kb/notations.json`。
- **亚丝娜搭档深度原子锚定**：后端自动注入当前条目的 **1 跳前置定理精确陈述、关联反例缺失前提警示与多书符号消歧约定**。
- **Stage 4 强断言质量闸门**（`study_derivatives/verify_derivatives.py`）：新增 DAG 零环断言、100% 题目挂接断言、多证法公式配平断言、违禁宏零命中断言、`llms.txt` 一致性与核心样式表 `0 !important` 断言。

---

## [v4.6.3] - 2026-12-13 · 题库三档精刷分层、两段式无剧透提示与双向定理/变式互跳

- **全库题目三档分层与无剧透提示**（`fused_math_app/tools/curate_problem_tiers.py`、`tools/optimize_problem_bank.py`、`study_derivatives/tier_curation/`、`problem_optimization/`）：
  - 将双科题库分层为 `core`（代表必刷母题：数分 508 + 高代 315）、`challenge`（进阶拔高）与 `archive`（同类备查），配套两段式无剧透破题提示（`hint`）并优化全库题目标签、难度与跨节定理关联。
- **三档题库范围切换与双向互跳交互**（`js/ui_hub.js`、`js/ui_desk.js`、`js/ui_drawer.js`、`tutor_service.py`）：
  - 刷题模式新增三档范围切换开关、两段式提示按需展开与缺失提示回退兜底；打通代表母题 ↔ 同源备查变式、定理 ↔ 配套代表题及知识图谱题目引用的双向直达；精炼亚丝娜助教系统提示词中的数学严谨性三步守则。

---

## [v4.6.2] - 2026-12-09 · Liquid Glass 冷启动 GPU 降载修复与 2028 规划工作台更新

- **冷启动 Chromium GPU 过载修复**（`v4.6.1`–`v4.6.2`）：禁用楼层节点冗余背景模糊并收敛冷启动首帧合成层开销，在完整保留 Apple Liquid Glass 视觉质感的同时彻底消除冷启动卡顿；清理未使用的旧版 SAO `.wav` 静态文件。
- **桌面快捷方式与 2028 规划更新**：更新 `创建桌面快捷方式.bat`、应用图标资源与 `规划与目录索引/2028.html` 考研复习规划工作台。

---

## [v4.6.0] - 2026-12-06 · Apple Liquid Glass 液态玻璃视觉层与磨砂强度实时联动

在 **100% 保留既有四层箱庭结构、SAO 左侧圆形轨、亚丝娜攻略搭档、称号/雷达与高对比 KaTeX 公式阅读体验** 的前提下，新增独立样式表 `fused_math_app/css/glass_theme.css`，将全界面材质升级为 **Apple iOS 26 / macOS Tahoe 液态玻璃（Liquid Glass）**，并加入磨砂强度滑块与一键退回经典纯纸墨能力。

### 1. Apple Liquid Glass 分层液态玻璃材质（`fused_math_app/css/glass_theme.css`）
- **浮岛液态玻璃壳层与连续大圆角**：
  - 将大面板（Layer 01 楼层沙盘指令栏/螺旋塔卡片/分卷容器、Layer 03 书桌主窗、Layer 04 延伸抽屉、左侧级联浮板、亚丝娜搭档窗、所有系统设置弹窗、SAO 过场卡与 Toast）从 `clip-path` 45° 硬切角升级为 `18–22px` 苹果连续圆角与 `999px` 胶囊按钮，解除外阴影裁切并释放真实多层弥散悬浮阴影。
  - 左侧操作轨 `.sao-rail` 改为垂直居中悬浮的玻璃胶囊岛，顶部坐标 HUD 条 `.sao-coord-bar` 改为顶部留白悬浮玻璃岛，壁纸从四周自然呼吸环绕。
  - 将生硬的 4px 实心直边橙条柔化为圆角玻璃内的细琥珀光条（`3px` 圆角指示胶囊），并替换原生厚重滚动条为 `6px` 透明 macOS 细滚动条；同步抬高 `.toast-msg` 位置，避免与右下角亚丝娜标签重叠。
- **光学双折射边与 Vibrancy 色彩透光**：
  - 采用高通透低底色光学基质、`blur(calc(var(--glass-blur) * 1.65)) saturate(var(--glass-sat))` 深层磨砂与色彩活力提亮，叠加左上强白光折光 + 右下柔光内反射的双折射边与纯中性光学微光泽，并配套苹果弹性悬停过渡（`cubic-bezier(0.22, 1, 0.36, 1)`）。
- **一体化 Layer 03 主阅读玻璃大板与 Chromium 嵌套修复**：
  - 移除 `.reading-column` 内部套框，由 `.layer3-desk-window` 统一承接单一通透液态玻璃阅读板，文字与 KaTeX 公式保持纯黑/纯白高对比清晰锐利。
  - `.sao-rail` 改由 `::before` 伪元素独立承接毛玻璃背板，彻底解决 Chromium 下父级 backdrop-root 阻断 `#saoCascadeDock` 级联浮窗模糊失效的问题。
- **60fps 性能红线**：
  - 长列表 `.entry-item`、证明折叠块、错因卡片、推演边注与章节小卡严格锁定 `backdrop-filter: none`；Layer 03 全展开状态下可见 `backdrop-filter` 节点严格控制在 6 个以内，无壁纸纯色模式自动关闭书桌模糊。

### 2. 磨砂强度实时滑块与预览修复（`fused_math_app/index.html`、`fused_math_app/js/storage_sync.js`）
- 在「SAO 背景图库与透明度」弹窗新增「毛玻璃磨砂强度」滑块（`#wpGlassBlurRange`，`0–24px`，默认 `16px`，`0px` 显示 `0px（关闭）`），拖动实时更新 `--glass-blur`、`--glass-sat`（`155%–215%`）与 `html.glass-off` 类。
- 持久化至 `localStorage`（`column_math_glass_blur_v1`），刷新自动恢复；拖至 `0px` 时可见 `backdrop-filter` 节点清零并将底色不透明度提升至 `0.96`，一键无损回退经典纯纸墨。
- 顺带修复壁纸设置弹窗顶部 `#wpPreviewBox` 因 CSS 相对路径导致的预览图空白问题。

---

## [v4.5.0] - 2026-12-06 · 亚丝娜攻略搭档（Asuna Companion）与纯 Web Audio 水晶音效升级

在 **100% 复用既有纯 Python 标准库引擎、BM25 跨条目错因召回、Trace Forest 记忆蒸馏与纯静态 `file://` 离线兼容** 的前提下，将原「演草推敲」升级为深度融入 SAO 视觉体系的**亚丝娜攻略搭档**，并彻底重构界面点击音效引擎。

### 1. 亚丝娜攻略搭档（Asuna Companion）前后端升级
- **后端人设与多模态引擎扩展**（`fused_math_app/tutor_service.py`）：
  - 保留纯 Python 标准库架构、`_match_relevant_weaknesses` BM25 召回、`_repair_json_string_escapes` LaTeX JSON 修复、`distill` 记忆蒸馏与 `write_atomic_with_history()` 滚动快照。
  - 全面切换主推演 System Prompt 为「亚丝娜攻略搭档」人设与严格数学把关准则，支持 `point_out`（点破卡点）、`verify`（核验草稿）、`recap`（今日复盘）三种模式，向后兼容旧参数 `hint -> point_out`、`variant -> point_out`；`distill` 同步返回本次跃迁为 `known_well` 的薄弱点清单以驱动前端事件联动。
  - 新增 `POST /api/ai/greeting` 登录动态问候接口：未配置密钥时返回 `{"ok": false, "fallback": true}`，已配置时调用 `memory_model`（留空复用 `model`）生成单句记忆问候（`max_tokens: 80`、`temperature: 0.35`、`timeout: 6s`）。
  - 扩展 `ai_config.json` 与 `GET/POST /api/ai/config` 支持可选 `vision_model`；`POST /api/ai/chat` 支持末条用户消息携带最大 6MB 的 `image_data_url`，自动组装 OpenAI 多模态 `content` 数组并优先路由至 `vision_model`。
- **右下角可折叠 SAO 悬浮搭档窗与零打字交互**（`fused_math_app/js/tutor_engine.js`、`fused_math_app/tutor_panel.css`、`fused_math_app/assets/asuna/README.md`）：
  - 新增 `#asunaDock`：默认折叠于视口右下角（复用 `--sao-panel`、`--sao-chamfer-sm`、`--sao-amber`），零打扰 Layer 03 主阅读区；展开态宽 `min(380px, calc(100vw - 24px))`、最大高度 `72vh`，保留 2px 左侧竖线学术边注排版（`主人` / `亚丝娜`）、150ms 节流 KaTeX 渲染与条目编号直达 Layer 03。
  - 预留本地透明立绘插槽 `fused_math_app/assets/asuna/{idle,focus,clear}.png` 及规范说明，缺图时静默隐藏 `<img>` 回退为 `PARTNER // ASUNA`。
  - 内置三枚零打字快捷动作按钮（`点破卡点` / `核验草稿` / `今日复盘`）与 `Ctrl+V` 手写草稿图压缩粘贴（长边 ≤ 1600px JPEG/PNG + 缩略预览/移除）。
  - 推演接口配置弹窗新增「视觉核验模型」输入框与「启动动态问候：开 / 关」开关。
- **Layer 04 抽屉收口与 SAO 事件联动**（`fused_math_app/index.html`、`js/ui_drawer.js`、`js/progression_engine.js`、`js/ui_modals.js`）：
  - Layer 04 抽屉移除原 `演草推敲` 标签页，收口为 3 标签等分（`条目详览与笔记` / `逻辑图谱速查` / `错因档案`），并在条目头提供极简文字入口 `唤起亚丝娜`。
  - 接入登录动态问候（前端 1.5s 超时自动回退内置本地模板，`file://` 离线零请求）及 4 类 SAO 事件联动文案：`saoLevelUpBanner` 副标题、薄弱点 `Dw` 攻克、3/7/30 天连续打卡、清空当日 SRS 队列。

### 2. 纯 Web Audio 超短促 SAO 水晶音效与音效开关
- **纯 Web Audio 合成替代 WAV 播放**（`fused_math_app/sao_launcher.js`）：
  - 彻底移除 `.wav` 加载与 `HTMLAudioElement` 轮询截断逻辑，杜绝底噪、咔嗒爆音与浏览器缓存旧音频问题。
  - 所有界面音效（`hover` 32ms / `select` 72ms / `open` 105ms / `back` 82ms / `teleport` 纯净升调和弦）均通过新建 `OscillatorNode` + `GainNode` 实时合成，固定 2ms 线性起音、`exponentialRampToValueAtTime(0.0001)` 干脆收尾，移除白噪光束，并为 `hover` 增加 80ms 节流。
- **离线母带清理工具与开关持久化**（`fused_math_app/tools/clean_sao_sfx.py`、`fused_math_app/assets/sao/*.wav`、`fused_math_app/index.html`、`fused_math_app/app.js`）：
  - 补充可复现的 SAO WAV 离线降噪清理脚本并对仓库内 `press.wav`、`fadeIn.wav`、`fadeOut.wav` 完成去直流、STFT 降噪、首尾归零与 `-3.0 dBFS` 归一化。
  - 在 `SYS` 控制台菜单新增「界面音效：开 / 关」开关（`#toggleSfxBtn`），持久化至 `localStorage`（`column_math_sfx_enabled_v1`，默认开启）。

---

## [v4.4.0] - 2026-12-05 · 全库四阶段深度净化、SSOT 固化与前端架构模块化重构

在 **100% 保留 SAO 开机动画、过场大厅、称号体系、六维战力雷达、壁纸与箱庭四层交互**，以及 **纯静态 `file://` 离线双击运行** 的前提下，分四个阶段完成了数学语料深度清洗、单一数据源（SSOT）固化与前端代码模块化重构。最终全库定型为 **3,863 条规范化条目**（数学分析 2,746 条 + 高等代数 1,117 条，425 条历史 ID 重定向 0 断链）。

### 阶段 1：KaTeX 非标准宏、题干泄密与占位说明清理
- **标准 LaTeX 与 KaTeX 兜底**：将全库 6 处非 KaTeX 标准宏（`\sh` 4 处、`\ch` 2 处）统一替换为 `\sinh`、`\cosh`，并在 `fused_math_app/js/math_render.js` 及 `core_config.js` 的 KaTeX `macros` 中补充 `\sh`/`\ch` 兜底映射。
- **高代题干泄密修复**：修复 `AA-P-0252`（例题 4.1.5 末尾注释）与 `AA-P-0416`（例题 5.10.3「分析.」段落）以及 `AA-P-0303` 题干泄露解答线索的问题，将其移回解答区。
- **清理 106 条知识点占位模板废话**：清空数分 46 条、高代 60 条仅包含模板套话的知识点 `secondary`，确认空 `secondary` 卡片不渲染无意义的折叠按钮。

### 阶段 2：全库伪解答与残缺证明清零
- **补全 77 道高代占位解答**：逐题消除「提示：请结合本节定理与核心方法独立完成推导。」——2 条已有【另解】条目提升原书解答为主解，其余 75 题编写完整严谨的教材风格证明/计算推导。
- **补全数分极短解答与 39+ 处残缺证明分支**：将 `XIE-P-2.4.3-7to10-Q3`、`XIE-P-2.5.5-Q4`、`MA-P-0121`、`MA-P-0250`、`MA-P-0574` 等极短条目改写为不依赖外部页码的独立完整推导；逐一核查并补全数分 29 处、高代 10 处含「留给读者 / 自行证明 / 自行计算 / 其他命题略」的关键证明分支。
- **质量闸门升级**：`study_derivatives/verify_derivatives.py` 将零占位解答、题干最小合理推导长度与零残缺证明标记升级为强断言。

### 阶段 3：条目类型 8 枚举收口、去 AI 味与 SSOT 单一数据源固化
- **三模式条目类型统一为 8 个标准枚举**：将原数分 42+12 种、高代 16+4 种杂乱类型归一为理论类（`定义 / 定理 / 命题 / 推论 / 引理 / 反例`）与题目类（`例题 / 习题`）；逐条审计 119 条深化注记与 138 条核心讲义，保留含明确数学结论的条目并剥离 73 条纯导读/过渡文字，同步写入 `idRedirects`（总计 425 条）保证旧用户进度、收藏与笔记无损迁移。
- **全库与助教提示词彻底去 AI 味**：改写全部含营销腔/宏大比喻的正文与章节 `summary`，清理正文中 1,878 处非阶乘/非逻辑意义的冗余全角感叹号「！」；收紧 `fused_math_app/tutor_service.py` 中 `hint / verify / variant` 三档系统提示词，强制按「条件核对 → 关键思路/引理 → 严谨推导」学术风格输出。
- **固化单一数据源（SSOT `schema v2.0.0`）**：将所有勘误与清洗结果一次性回写至 `fused_knowledge_base/` 上游 JSON，并自动重建全书 35 章 Markdown、`INDEX.md`、`data_ma.js`、`data_aa.js`、`data_graph.js` 与 4 套 Anki 卡包（双科核心定理全集 864 卡、数分 541 卡、高代 323 卡、反例速记 128 卡）；移除已完成历史使命的巨型运行时补丁脚本（`aa_errata_patch.py`、`ma_errata_patch.py`、`dedup_and_merge.py`），使 `build_app_data.py` 回归轻量确定性打包器。
- **强断言验收入库**：`verify_derivatives.py` 新增「type 8 枚举白名单」「AI 味黑名单词汇零命中」「全角感叹号零命中」及 `tutor_service.py` 提示词规范强断言。

### 阶段 4：前端状态管理、UI 模块化与样式表解耦重构
- **统一状态管理器**（新增 `fused_math_app/js/store.js`，同步重构 `core_config.js` 与 `app.js`）：收拢三模式状态、筛选白名单（`MODE_FILTER_WHITELIST`）、偏好持久化与 pub/sub 订阅机制，彻底消除点击跨模式筛选项时隐式强切 `appMode` 的混乱行为。
- **单体 UI 拆分为四模块与定向 DOM 更新**（移除原 3,679 行 `js/hakoniwa_ui.js`）：
  - `js/ui_hub.js`：Layer 01/02 目录、专题骨架、跨模块桥梁与全局 HUD；筛选胶囊支持原地 DOM 补丁更新（`patchFilterPills` / `patchVolTabs`），避免重复 `innerHTML` 重绘；
  - `js/ui_desk.js`：Layer 03 三模式阅读流、单题沉浸流、计时器（定向刷新 `#singleTimerDisplay`）与单卡状态定向更新；
  - `js/ui_drawer.js`：Layer 04 延伸视窗（详览笔记 / 逻辑图谱 / 演草推敲 / 错因档案），新增 `syncLayer4StatusDOM` 原地同步状态按钮，避免丢失笔记输入焦点与滚动位置；
  - `js/ui_modals.js`：SAO 战力档案（六维雷达 / 称号 / 短板诊断）、升级横幅、PDF 设置与 Anki TSV 导出弹窗。
- **样式表五模块拆分与 `!important` 清零**（移除原 5,682 行 `style.css`）：
  - 拆分为 `css/base.css`、`css/layout.css`、`css/components.css`、`css/sao.css`、`css/print.css` 并在 `index.html` 按序加载；
  - 通过选择器层级与加载顺序将全库 CSS `!important` 从 **57 处清零至 0 处**，同步修正拆分后的字体/壁纸相对资源路径，保持桌面端、窄屏分屏（`<=820px`）、深浅主题与 A4 打印样式零回归。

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
