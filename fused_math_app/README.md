# Column math · 考研数学多书融合学习与刷题工作台 (`fused_math_app` v4.7.0)

以 **华东师大《数学分析》第 5 版（23 章 + 附录Ⅰ）** 与 **王萼芳《高等代数》第 5 版（10 章 + 附录）** 为严格主线，融合 **谢惠民上下册**、**程艺一二三册**、**王高代原书补充题/习题/总习题** 与 **李扬双科强化讲义**，由上游单一数据源（SSOT `v3.0.0` / Math 2.0 & 3.0）打包为 **3,897 个规范化原子节点**（数分 2,763 条 + 高代 1,134 条，含 954 条理论节点 + 2,943 道题目节点，统一 8 类标准枚举，442 条 `idRedirects` 0 断链）的 **100% 真离线** 交互式学习/刷题工作台。

## 快速使用

- **100% 离线双击运行**：双击 [`index.html`](./index.html) 即可在现代版 Edge / Chrome / Firefox 中离线运行——KaTeX 0.16.9 核心与全部 `.woff2` 数学字体均已本地化至 [`vendor/katex/`](./vendor/katex/)，数据采用浏览器原生 `DecompressionStream` 解压，**完全不依赖任何外网 CDN 或本地服务器**。
- **原生桌面窗口模式（仅需 Python 3.10+ 标准库）**：在项目根目录双击 `启动 Column math.vbs`（Windows）或运行 `python fused_math_app/launcher.py`（Windows / macOS / Linux），自动启用本地进度滚动备份（`user_data/`）、只读 `/api/kb/*` Agent 检索接口与 **亚丝娜攻略搭档 / Trace Forest 错因档案** 后端服务。
- **键盘快捷键**：
  - 全局：`/` 或 `Ctrl+K` 打开检索筛选面板并聚焦搜索框；`Esc` 逐级关闭弹窗 / 浮板 / 侧窗 / 返回楼层沙盘。
  - 单题流模式：`Space` 展开/收起解答、`1` 标记已掌握（推进 SRS 复习间隔）、`2` 加入待复盘、`←` 上一题、`→` 或 `N` 下一题。

## 核心架构与功能

1. **四层箱庭交互、Apple Liquid Glass 视觉层与零构建模块化架构**：
   - **开机动画、SAO 过场导航与纯 Web Audio 水晶音效**（`boot_intro.js` + `sao_launcher.js`）：支持直接切入「知识库 / 刷题 / 书本」三模式，音效实时合成且可在 `SYS` 一键开关；
   - **Apple Liquid Glass 液态玻璃材质**（`css/glass_theme.css`）：支持 `0–24px` 磨砂强度实时滑块调节与 `0px` 一键无损回退经典纯纸墨；
   - **统一状态与模块化分层**（`js/store.js` + `js/ui_hub.js` / `ui_desk.js` / `ui_drawer.js` / `ui_modals.js` + `css/base.css` / `layout.css` / `components.css` / `sao.css` / `print.css`）：纯静态原生脚本链，核心样式表 `0 !important`，支持三模式筛选白名单与定向 DOM 更新。
2. **Math 2.0 双尺度原子因果图谱、多证法胶囊切换与 Math 3.0 多书符号速查**：
   - **条目级有向无环图（DAG）**：954 条理论节点含 2,691 条 `uses_ids` 无环依赖边与 32 条 `refutes` 反例证伪边，2,943 道题目 100% 挂接核心理论节点；Layer 04 支持局部因果子图（Atomic Ego-Graph）漫游、刷题未展开防剧透遮罩与 `#graphModal` 全屏混合 HTML+SVG Bézier 画布；
   - **陈述与多证法解耦（`proofs[]`）**：69 条多证法/多解法条目支持胶囊单切与「全部对比」并排浏览，A4 打印自动平铺全部证法；
   - **多书符号与约定对照**：`SYS` 菜单内置跨六书 15 项高频易混淆记号离线速查面板，并在命中条目挂载上下文微标。
3. **SSOT v3.0.0 三级考点树、`L1–L5` 阶梯难度与无剧透母题/变式刷题**：
   - 双科三级考点导航（数分 92 考点 + 高代 59 考点）、正交解题手法筛选、三档精刷分层（`core / challenge / archive`）与两段式无剧透提示；
   - 跨书融合试点模块支持无剧透语义标题、`L1–L5` 阶梯多选预设、`mother / variant` 平行变式折叠抽屉、展开后显露多书合并出处（`merged_sources`）及卡片内难度/考点手动微调持久化。
4. **性能与真离线三件套**：本地 KaTeX 资源、双科数据包按需加载、解答区公式懒渲染，首屏与翻页零卡顿。
5. **相关性加权全文检索、SRS 间隔重复队列（`1 → 3 → 7 → 15 → 30 天`）、防空结果多维筛选与 A4 干净打印 / Anki `.txt` 导出**。
6. **全局考研深度等级与六维能力雷达**（`js/progression_engine.js`）：统一结算数分 + 高代 `LV.1–LV.100` 全局等级、10 档 SAO 称号与纯离线 SVG 六维雷达（数分/高代/理论/实战/压轴/复盘）。
7. **亚丝娜攻略搭档、Trace Forest 错因档案与 Agent-Native 本地检索层**（`tutor_service.py` + `js/tutor_engine.js` + `llms.txt`）：
   - 右下角可折叠 `#asunaDock` 悬浮搭档窗，支持「点破卡点 / 核验草稿 / 今日复盘」三档流式推演、`Ctrl+V` 手写草稿图压缩粘贴视觉核验、1 跳前置定理/反例警示/多书符号消歧自动注入与 BM25 历史错因召回；
   - 桌面端内置离线 `llms.txt` 与只读 `/api/kb/*`（`nodes.json`、`entry/<id>.json|.md`、`subgraph/<id>`、`search`、`notations.json`）供本地 Agent 零幻觉检索。

## 重新打包与校验数据

当上游 `fused_knowledge_base/` 更新后，可在项目根目录运行：

```powershell
python fused_math_app/tools/enrich_math2_ssot.py
python fused_math_app/tools/sync_kb_markdown.py
python fused_math_app/build_app_data.py
python study_derivatives/build_derivatives.py
python study_derivatives/verify_derivatives.py
```

- `build_app_data.py` 重新打包 `data_ma.js` 与 `data_aa.js`；
- `study_derivatives/build_derivatives.py` 同步生成 `data_graph.js`、4 套 Anki 卡包与 `llms.txt`；
- `study_derivatives/verify_derivatives.py` 执行全库卫生、DAG 零环、符号宏规范与衍生品一致性强断言验收；
- 桌面端如需手动清理独立浏览器 profile 的组件更新缓存，可运行 `python fused_math_app/launcher.py --clean-profile-cache`。
