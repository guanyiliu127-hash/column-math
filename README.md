# Column math · 考研数学离线多书融合工作台

以 **华东师范大学《数学分析》（第五版）**（23 章 + 附录Ⅰ）与 **王萼芳、石生明《高等代数》（第五版）**（10 章 + 附录）为主线，融合多本经典教材与强化讲义（谢惠民习题课讲义、程艺数学分析讲义、李扬数学分析与高等代数强化讲义）的 **100% 离线** 考研数学知识库、交互式刷题工作台与 **亚丝娜攻略搭档 / Trace Forest 错因档案** 辅助系统。

## 目录结构

| 目录 / 文件 | 说明 | 详细文档 |
| :--- | :--- | :--- |
| `fused_math_app/` | 100% 离线交互式学习与刷题工作台（Apple Liquid Glass 液态玻璃视觉层、双尺度原子因果图谱、多证法胶囊切换、三级考点树与 `L1–L5` 母题/变式阶梯刷题、多书符号速查、本地 KaTeX 0.16.9、SRS 间隔重复、六维战力雷达、桌面只读 `/api/kb/*` Agent 接口与亚丝娜攻略搭档/错因档案） | [fused_math_app/README.md](fused_math_app/README.md) |
| `fused_knowledge_base/` | 双科 35 篇（112 小节、SSOT 共 3,897 个原子节点：954 条理论节点 + 2,943 道题目节点，含 2,691 条无环依赖边、32 条反例证伪边、`spec_v3/` 三级考点树与统一符号注册表及 `llms.txt`）融合知识库 Markdown 与 JSON 单一数据源 | [fused_knowledge_base/README.md](fused_knowledge_base/README.md) |
| `study_derivatives/` | 衍生学习资料：Anki 速记卡包（`.apkg` / `.txt`）、定理证明依赖图谱、高频反例速查、题库分层/跨书融合审阅报告与全库勘误报告 | [全库核对与勘误报告.md](study_derivatives/全库核对与勘误报告.md) |
| `规划与目录索引/` | `Column plan 2028` 离线 184 天规划工作台（`2028.html`）、原书 PDF 目录索引与按需切页渲染脚本 | [PDF_目录总索引.md](规划与目录索引/PDF_目录总索引.md) |
| `演示视频与壁纸素材/` | 最新 `v4.2` 全功能演示视频（`Column_math_v4.2_全功能演示.mp4`） | [Column_math_v4.2_全功能演示.mp4](演示视频与壁纸素材/演示视频/Column_math_v4.2_全功能演示.mp4) |
| `启动 Column math.vbs` | Windows 一键静默启动 `fused_math_app/launcher.py` 原生桌面窗口 | — |
| `CHANGELOG.md` | 版本迭代与更新日志（最新：`v4.7.0` Math 2.0 原子级因果图谱、多证法胶囊解耦、SSOT v3.0.0 三级考点题库架构、多书符号注册表与 Agent 检索层） | [CHANGELOG.md](CHANGELOG.md) |

> 注：原书版权 PDF（`原书PDF资料/`）、讲义 OCR 全文（`讲义Markdown全文/`）、早期单科应用（`早期单科应用/`）以及个人进度、AI 接口密钥与浏览器缓存（`fused_math_app/user_data/`）已通过 `.gitignore` 排除，不纳入 Git 版本控制；前端全部离线静态资源（KaTeX 0.16.9 与字体、`data_ma.js`、`data_aa.js`、`data_graph.js`、SAO 字体/壁纸/开机音画，界面交互采用纯 Web Audio 实时合成水晶音效）均已随仓库提供，克隆后即可直接开箱复现。

## 从 GitHub 克隆与复现指南

### 1. 纯静态离线运行（零环境依赖）
克隆仓库后无需安装任何环境，直接用现代浏览器（Edge / Chrome / Firefox）打开：
- 刷题与知识库工作台：`fused_math_app/index.html`
- 2028 考研规划工作台：`规划与目录索引/2028.html`

> 纯静态 `file://` 模式支持全部阅读、刷题、SRS 复盘、本地 KaTeX 排版、六维战力等级、笔记附图及 JSON 导入导出；仅实时亚丝娜攻略搭档与自动硬盘同步需通过桌面启动器运行。

### 2. 原生桌面端模式（仅需 Python 3.10+ 标准库，零 `pip` 依赖）
- **Windows**：双击根目录 `启动 Column math.vbs`，或运行：
  ```powershell
  python fused_math_app/launcher.py
  ```
- **macOS / Linux**：
  ```bash
  python3 fused_math_app/launcher.py
  ```
- 桌面端首次启动会自动创建 `fused_math_app/user_data/`，开启本地进度滚动快照备份（`progress_backup.json` + `history/`）与 `tutor_service.py` 推演后端。
- 可在工作台 `SYS -> 推演接口配置` 填入任意 OpenAI 兼容接口（DeepSeek / OpenAI / Gemini / Kimi / Qwen 或本地 Ollama，支持可选视觉核验模型）以启用 **亚丝娜攻略搭档**（点破卡点 / 核验草稿 / 今日复盘与 `Ctrl+V` 贴图核验）与 **Trace Forest 错因档案**（配置仅存于本机 `fused_math_app/user_data/ai_config.json`）。

### 3. 可选：绑定本地原书 PDF（页码点击直达）
因版权原因仓库不包含原始教材 PDF。若需点击卡片或规划表中的页码链接直达原书对应物理页，可按 `fused_math_app/js/core_config.js` 中 `PDF_FILES` 的结构将本地 PDF 放入 `原书PDF资料/`（含 `数学分析教材/`、`数学分析习题与答案/`、`高等代数教材/`、`李扬强化讲义PDF/`），或在工作台 `SYS -> PDF 原书路径` 中填写你的本地 PDF 目录路径（如 `file:///D:/Books/`）。

### 4. 数据重建与一致性校验（零第三方依赖）
当上游 `fused_knowledge_base/` 更新后，可在项目根目录运行标准库构建与验收脚本完整重建前端包与衍生资料：

```powershell
python fused_math_app/tools/enrich_math2_ssot.py
python fused_math_app/tools/sync_kb_markdown.py
python fused_math_app/build_app_data.py
python study_derivatives/build_derivatives.py
python study_derivatives/verify_derivatives.py
```

- 可选开发工具依赖：仅重绘开机图层的 `fused_math_app/build_boot_assets.py`（需 `numpy`、`pillow`）、合成开机配音的 `fused_math_app/build_boot_audio.py`（需 `numpy`、`imageio-ffmpeg`）与 PDF 切页工具 `规划与目录索引/pdf_index/render_pages.py`（需 `pymupdf`）使用第三方库；成品图片、音轨与衍生包均已随仓库提交，日常运行与数据重建无需安装上述可选库。
