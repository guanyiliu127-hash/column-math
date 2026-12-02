# Column math · 考研数学多书融合学习与刷题工作台 (`fused_math_app` v4.1)

以 **华东师大《数学分析》第 5 版（23 章 + 附录Ⅰ）** 与 **王萼芳《高等代数》第 5 版（10 章 + 附录）** 为严格主线，将 **谢惠民上下册**、**程艺一二三册**、**王高代原书补充题/习题/总习题** 与 **李扬双科强化讲义** 上游 3,292 条结构化内容经去重合并与单题拆分后打包为 **3,945 条规范化条目**（数分 2,786 条 + 高代 1,159 条）的 **100% 真离线** 交互式学习/刷题工作台。

## 快速使用

- **100% 离线双击运行**：双击 [`index.html`](./index.html) 即可在现代版 Edge / Chrome / Firefox 中离线运行——KaTeX 0.16.9 核心与全部 `.woff2` 数学字体均已本地化至 [`vendor/katex/`](./vendor/katex/)，数据采用浏览器原生 `DecompressionStream` 解压，**完全不依赖任何外网 CDN 或本地服务器**。
- **原生桌面窗口模式**：在项目根目录双击 `启动 Column math.vbs` 或运行 `python fused_math_app/launcher.py`，自动启用本地进度自动同步与历史滚动备份（`user_data/`）。
- **键盘快捷键**：
  - 全局：`/` 或 `Ctrl+K` 打开检索筛选面板并聚焦搜索框；`Esc` 逐级关闭弹窗 / 浮板 / 侧窗 / 返回楼层沙盘。
  - 单题流模式：`Space` 展开/收起解答、`1` 标记已掌握（推进 SRS 复习间隔）、`2` 加入待复盘、`←` 上一题、`→` 或 `N` 下一题。

## 核心架构与功能

1. **四层箱庭交互工作台**：
   - **开机动画与 SAO 过场导航**（`boot_intro.js` + `sao_launcher.js`）：支持直接切入「知识库 / 刷题 / 书本」三模式；
   - **Layer 01 楼层沙盘 / Layer 02 结构骨架与桥梁 / Layer 03 专注阅读书桌 / Layer 04 侧挂延伸详览与笔记抽屉**。
2. **性能与真离线三件套**：
   - **本地 KaTeX 资源**：断网状态下公式 100% 正常排版；
   - **双科数据包按需加载**：首次打开仅动态加载当前学科（`data_ma.js` 或 `data_aa.js`），切科时秒加载并缓存；
   - **解答区 KaTeX 懒渲染**：折叠态仅输出占位容器，点击展开时再按需渲染证明/解答公式，首屏与翻页零卡顿。
3. **相关性加权全文检索**：多关键词检索自动按 `标题/编号/标签 > 题干/定理表述 > 证明/解答` 加权排序并安全高亮关键词。
4. **轻量级间隔重复（SRS）复盘队列**：`1 → 3 → 7 → 15 → 30 天` 自动推算下次复习时间，待复盘视图默认将已到期条目置顶。
5. **防空结果多维筛选**：来源、类型、难度胶囊实时显示当前上下文命中数，零命中置灰并自动平滑联动。
6. **A4 干净打印（`@media print`）与导出**：系统控制台提供 `打印或存为 PDF` 与 `导出 Anki 词库`（`.txt`），自动隐藏侧栏与控件并避免题目跨页截断。
7. **双模式进度同步与局部笔记抽屉**：支持 Markdown + LaTeX 实时预览及 `Ctrl+V` 贴图的单卡/侧窗笔记；JSON 导入支持 **合并导入** 与 **完全覆盖** 双模式，内置 `idRedirects` 自动迁移旧版进度。

## 重新打包数据

当上游 `fused_knowledge_base/` 更新后，可在项目根目录运行：

```powershell
python fused_math_app/build_app_data.py
python study_derivatives/build_derivatives.py
```

- `build_app_data.py` 重新打包 `data_ma.js` 与 `data_aa.js`；
- `study_derivatives/build_derivatives.py` 同步生成 `data_graph.js`；
- 桌面端如需手动清理独立浏览器 profile 的组件更新缓存，可运行 `python fused_math_app/launcher.py --clean-profile-cache`。
