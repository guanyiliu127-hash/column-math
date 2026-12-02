# Column math · 考研数学离线多书融合工作台

以 **华东师范大学《数学分析》（第五版）**（23 章 + 附录Ⅰ）与 **王萼芳、石生明《高等代数》（第五版）**（10 章 + 附录）为主线，融合多本经典教材与强化讲义（谢惠民习题课讲义、程艺数学分析讲义、李扬数学分析与高等代数强化讲义）的 **100% 离线** 考研数学知识库与交互式刷题工作台。

## 目录结构

| 目录 / 文件 | 说明 | 详细文档 |
| :--- | :--- | :--- |
| `fused_math_app/` | 100% 离线交互式学习与刷题工作台（本地 KaTeX 0.16.9、SRS 间隔重复、全文检索、A4 打印、桌面启动器） | [fused_math_app/README.md](fused_math_app/README.md) |
| `fused_knowledge_base/` | 双科 35 篇（112 小节、3,292 条上游结构化内容，经前端清洗拆分后为 3,945 条规范卡片）融合知识库 Markdown 与 JSON 数据源 | [fused_knowledge_base/README.md](fused_knowledge_base/README.md) |
| `study_derivatives/` | 衍生学习资料：Anki 速记卡包（`.apkg` / `.txt`）、定理证明依赖图谱、高频反例速查与全库勘误报告 | [全库核对与勘误报告.md](study_derivatives/全库核对与勘误报告.md) |
| `03_规划与目录索引/` | 原书 PDF 目录索引与页码定位辅助脚本 | [PDF_目录总索引.md](03_规划与目录索引/PDF_目录总索引.md) |
| `启动 Column math.vbs` | Windows 一键静默启动 `fused_math_app/launcher.py` 原生桌面窗口 | — |
| `CHANGELOG.md` | 版本迭代与更新日志（最新：`v4.2.0` 全局等级与考研六维能力雷达） | [CHANGELOG.md](CHANGELOG.md) |

> 注：原书版权 PDF（`01_原书PDF资料/`）、讲义 OCR 全文（`02_讲义Markdown全文/`）、早期单科应用（`04_早期单科应用/`）以及个人学习进度与浏览器缓存（`fused_math_app/user_data/`）已通过 `.gitignore` 排除，不纳入 Git 版本控制；`fused_math_app/assets/` 与演示视频已随仓库一并提供，克隆后即可直接体验完整开机动画与音效。

## 快速使用

1. **纯静态离线打开**：直接用现代浏览器（Edge / Chrome / Firefox）双击打开 `fused_math_app/index.html` 即可离线使用。
2. **原生桌面窗口模式（支持本地进度自动备份）**：
   - Windows 下可双击 `启动 Column math.vbs`；
   - 或在项目根目录运行：
     ```powershell
     python fused_math_app/launcher.py
     ```

## 数据重建

当上游 `fused_knowledge_base/` 更新后，可在项目根目录重新打包应用数据与依赖图谱：

```powershell
python fused_math_app/build_app_data.py
python study_derivatives/build_derivatives.py
```
