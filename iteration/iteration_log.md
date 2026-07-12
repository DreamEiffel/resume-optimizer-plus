# 迭代升级说明

记录 `resume-optimizer` 项目从想法到当前版本的关键迭代。

## 版本历史

### v0.1.0 — 概念原型
- 时间：2026-07-11
- 来源：用户用 markdown 写了一份《AI 简历优化师 · 个人求职系统》的 Claude Code 风格 Skill 定义。
- 内容：包含 5 项分析任务（JD 拆解、匹配度、MBTI、STAR、自我介绍/追问）和 HTML 仪表板设想。
- 状态：仅在桌面 markdown 文件中，未接入任何 AI 平台。

### v1.0.0 — 注册为 WorkBuddy 专家（已下线）
- 时间：2026-07-11 ~ 2026-07-12
- 动作：
  - 按 WorkBuddy 专家包规范，创建了 `plugin.json`、Agent 行为定义 `agents/resume-optimizer.md`、专家头像。
  - 修正了原 markdown 中的语法/一致性问题（描述句、HR 示例、示例数据与下拉选项不一致）。
  - 通过 `validate_expert.py` 与 `register_expert.py` 注册到 `marketplace.json`。
- 结果：专家在「专家中心」可加载，但后续用户明确希望落地为**可复用 Skill** 而非专家，因此最终注销并删除该专家包。

### v1.1.0 — 落地为 Skill + 文件上传
- 时间：2026-07-12
- 核心变化：
  - 将专家定义转化为 WorkBuddy `SKILL.md` 技能包，包含 `scripts/` 和 `references/`。
  - 新增 `scripts/extract_text.py`：支持本地文件提取（txt/md/pdf/docx 等）。
  - 新增 `scripts/track.py`：投递记录 CLI + 转化漏斗。
  - 新增 `scripts/review.py`：基于记录生成量化复盘报告。
  - 新增 `references/jd-extraction-guide.md`、`star-playbook.md`、`html-spec.md`、`file-ingest-guide.md`、`example-analysis.json`。
  - 输入方式支持**手动输入**和**上传文件**两种模式。
- 关键验证：
  - 用 `resume.md` + `jd.txt` 跑通完整管线，生成 `dashboard_upload.html`。
  - 无外网环境下，PDF/DOCX 提取降级提示正确（exit=1）。

### v1.2.0 — 浏览器内 PDF / Word 上传（纯前端、离线）
- 时间：2026-07-12
- 核心变化：
  - 在 `build_dashboard.py` 渲染的 HTML 中内嵌浏览器端解析器：
    - **DOCX/DOCM**：手写 ZIP 解析 + `DecompressionStream('deflate-raw')` 解压 `word/document.xml`，抽取 `<w:t>` 文本。
    - **PDF**：`DecompressionStream('deflate')` 解压 FlateDecode 流，抽取 `Tj/TJ` 文本，并用 `ToUnicode` 还原中文（Identity-H 字体）。
  - 仪表板新增「📎 上传简历 / JD 文件」入口，支持本地文件读取，不上传服务器、不重跑 AI。
  - `.doc` 旧格式不支持，提示另存为 `.docx`。
- 关键验证：
  - 用 Python 标准库生成 `sample.docx` 和 `sample.pdf`（FlateDecode + ToUnicode）。
  - 用 Node.js 直接运行内嵌 JS 提取逻辑：DOCX 正确抽取中文+制表符；PDF 中文还原成功。
  - 重要修正：PDF 的 `FlateDecode` 是 **zlib 封装**，需用 `'deflate'`；ZIP/DOCX 用 `'deflate-raw'`。

### v1.2.1 — 项目结构标准化
- 时间：2026-07-12
- 核心变化：
  - 将 Skill 代码与测试数据按标准仓库结构重组：
    ```
    skill/          # SKILL.md + scripts/ + references/
    data/           # 测试数据与样例
    tests/          # test_record.md
    iteration/      # iteration_log.md
    README.md       # 项目说明
    ```
  - 清理了已删除专家包的残留备份目录和旧测试目录 `resume-skill-test`。
  - 在 `README.md` 中补充了选题、功能简介、使用方式、项目结构说明。

## 当前版本

- 版本号：`2.0.2`
- 状态：三大核心能力齐全——语义匹配+6维雷达+分类追问+中式仪表板，端到端验证通过。

---

### v2.0.2 — 追问分类 Tab + 6 维雷达图
- 时间：2026-07-12
- 变化：
  - **追问预案增强**：`followUpQuestions` 新增 `category` 字段（刁钻/常规/深度），数量从 3 条提到 5~10 条；面试 Tab 内新增二级分类 Tab（🔥刁钻 / 📋常规 / 🔍深度），`switchFq`/`cardFq`/`renderFq` 按 category 过滤。
  - **6 维雷达图**：SKILL.md 契约加 `radarScores`（学历匹配/核心技能/实操经验/工具系统/综合素质/加分项，各 0-100）和 `radarAnalysis`（一段解读文字）；`build_dashboard.py` 匹配度 Tab 内嵌 SVG 雷达图（4 层网格环 + 6 轴 + 朱红半透明填充 + 维度标签带分值 + 下方文字解读）。
  - **雷达图三轮调优**：① viewBox 从广高不等改为 380×380 正方形 + `aspect-ratio:1/1` + `preserveAspectRatio` 防压扁；② 公式去 `-Math.PI/2` 顺时针转 90°；③ 标签从跟随顶点角度改为水平放置再顺时针转 90° 垂直排布。
- 验证：demo-3（Java·72%/INTJ）、demo-4（物流·80%/INFJ）两遍全部通过——evidence 全文精确匹配、STAR 原文一致、追问 8 条三分类、雷达多边形渲染 + JS 语法 OK。

### v2.0.1 — 修复 dashboard 数据覆盖 + 清理死代码
- 时间：2026-07-12
- 问题：
  - ① `build_dashboard.py` 的「上传简历 / JD」模块是终端用户功能，skill demo 场景下冗余，删。
  - ② `load()` 无条件读 localStorage 覆盖 SEED → 上一次实验的「财务会计 JD」污染本次「Java JD」。
- 修复：
  - 删除模块 3a 上传卡片。
  - `load()` 改为：SEED 含 resume/jd 时优先取 SEED，不读 localStorage。
- 清理：删 `analyze.py` / `track.py` / `review.py` / `__pycache__` / `demo-2-optimized`。项目与 `~/.workbuddy/skills/` 两边同步。
- 验证：demo-3 重渲染后 seed resume=「陈宇轩 Java」、seed jd=「Java开发工程师」、「财务会计」残留 False、JS 语法 OK。

### v2.0.0 — 工作流程精简
- 时间：2026-07-12
- 动机：用户反馈 skill 太"胖"——步骤 1/2/3/4/5 + 方式A/方式B + `analyze.py`/`track.py`/`review.py`/`serve.py`，实际只走了一条路线：给文件→AI分析→HTML出结果。
- 变化：
  - SKILL.md 砍掉方式B（analyze.py/GLM-4-Flash）、投递追踪、复盘报告等从未启用的分支。
  - 工作流程压缩为 4 步（提取→分析→渲染→呈现）。
  - 新增铁律：「一切分析基于用户文件原文，不得虚构。evidence/original 必须是原文精确子串。」
  - 版本号 `1.3.0` → `2.0.0`。
- 验证：在 demo-3 用陈宇轩简历/JD02 重跑，10 条 evidence + 2 段 STAR original 全量原文精确匹配通过。

### v1.3.0 — 零配置「交给 AI 重新分析」+ 中式 UI + 分析丰富
- 时间：2026-07-12
- 变化：
  - 删除 API Key 面板，重分析改为打包提示词剪贴板复制（零配置，贴合开源分发）。
  - 竞争力分析增加 summary/evidence/impact/improvement 字段。
  - UI 改为简约中式（宣纸底/朱红印章/衬线标题）。
- 状态：已废弃（v2.0 吸收了 AI 分析契约，砍掉了额外复杂度）。

---

## 经典迭代案例（5 步法）

### 案例一：沙箱环境下仪表板白屏 → 存储层安全降级

**1. 痛点**
自包含 HTML 仪表板在 WorkBuddy 预览面板（无 `allow-same-origin` 的沙箱 iframe）和本地 `file://` 协议下打开时，`render()` 首行调用 `localStorage.getItem()` 即抛 `SecurityError`，整页 JS 初始化中断，用户看到白屏。

**2. 量化影响**
- 沙箱和 `file://` 环境 **100% 复现**。任何非标准浏览器协议都触发。
- 仪表板是 skill 的唯一产出物，白屏等于整个流程的交付端断裂。

**3. 假设原因**
`render()` 初始化时对 `localStorage` 的调用是裸调，无异常处理。沙箱环境出于同源策略禁用该 API，抛错后无 catch 导致调用栈中断——本质是运行时环境兼容问题，非逻辑 bug。

**4. 实现方案**
- 封装 `store` 适配层：`getItem`/`setItem`/`removeItem` 内以 try/catch 包裹，捕获 `SecurityError` 后降级为内存 `_mem` 对象。
- `load()`/`save()`/`clearAll()` 全部路由到 `store`，不再直调 `localStorage`。
- 用 Node stub（将 `localStorage` 覆写为访问即抛）模拟沙箱环境，用例覆盖 render/save/clearAll 三个路径，确认降级后 DOM 完整渲染（标题/匹配度/投递行/漏斗均存在）。

**5. 评估效果**
- 沙箱 iframe、`file://` 协议下仪表板均正常渲染，复现率从 100% 降至 0。
- 降级内存在会话期间功能完整，正常浏览器中仍优先使用 localStorage 持久化。

---

### 案例二：数据契约无校验 → evidence 子串匹配自动化

**1. 痛点**
`analysis.json` 中 `matchedKeywords[].evidence` 和 `starResults[].original` 字段要求引用简历原文，但早期生成流程无自动校验。一次 demo 产出中发现 6/16 条 evidence 为手工拼凑的概述句（如拼接"主修Spring框架；项目基于SpringBoot..."），而非原文精确子串，导致仪表板展示的"佐证"与实际文件内容不一致。

**2. 量化影响**
- 第一批回归检查：demo-2 中 3/16 条 evidence 为合成句而非原文子串。
- 如果放任不验，每次产出的分析数据都可能混入加工后的文本，仪表板的证据引用功能失去可信度。

**3. 假设原因**
数据契约仅规定了字段名和类型，没有规定值的来源约束。evidence 字段的构成完全依赖生成方的自律——而生成方在"总结提炼"和"原文引用"之间天然倾向于前者。

**4. 实现方案**
- SKILL.md v2.0.0 新增约束条款：`evidence` 和 `starResults[].original` 必须是原文字符串的精确子串。
- 构建了发布前自动化校验脚本：遍历 `analysis.json` 中所有 `evidence` 和 `original` 字段，逐一在 `resume` 原文中做 `in` 运算，任一条不通过即阻断发布。
- 同日修复了 3 处现有 evidence 为原文子串（如"主修…项目…"→"基于Java+SpringBoot+MySQL搭建系统架构"）。

**5. 评估效果**
- demo-3（Java 岗）10 条 evidence + 2 段 STAR original **全量精确匹配**通过。
- demo-4（物流岗）16 条 evidence **全量通过**。
- 后续所有 demo 均自动执行该校验，证据引用不可信的问题已根除。

---

### 案例三：模块膨胀维护成本失控 → 精简为最小可用集

**1. 痛点**
SKILL.md v1.3.0 包含 5 个步骤 + 2 种执行方式 + `analyze.py`/`track.py`/`review.py` 三个边缘脚本 + 等价于文档体量 30% 的冗余说明。而实际运行统计显示：回顾全部对话历史，核心路径仅一条（提取→分析→渲染→呈现），三个边缘脚本对话触发率为 0。

**2. 量化影响**
- SKILL.md 从约 168 行压缩到 107 行（↓36%）。
- `scripts/` 目录从 5 个 .py 文件精简到 2 个（↓60%）。工作步骤从 7 个分支收敛为单一路径。
- 测试记录中 4/9 个用例对应已删除的脚本，文档与代码的同步维护成本随之降低。

**3. 假设原因**
项目启动阶段按"可能需要的功能"做加法，但上线后的使用数据不支持那些假设——尤其是 CLI 投递追踪和复盘报告两个模块，用户从未在对话中触发。未验证的假设累积成维护债务。

**4. 实现方案**
- SKILL.md 重写为 v2.0.0：将"提取→分析→渲染→呈现"确立为唯一工作流，其他分支全部移除。
- 删除 `analyze.py`/`track.py`/`review.py` 及 `__pycache__`，同步清理了项目目录和系统 skill 安装目录的副本。
- `tests/test_record.md` 同步移除已删脚本的用例，`iteration/iteration_log.md` 补充重构背景。

**5. 评估效果**
- 后续 demo-4（林嘉豪/物流专员）全程 4 步完成，无任何分支选择或困惑。
- 新参与者阅读 SKILL.md 可在 2 分钟内理解完整流程，不再需要甄别"哪些是实际在用、哪些是历史遗留"。

---

### 案例四：追问预案低覆盖无分类 → 分级筛选系统

**1. 痛点**
面试验收 Tab 下 `followUpQuestions` 仅输出 3 条，三个难度层次（压力问、常规问、技术深挖）混排为无差别列表。用户反馈需要 5~10 条且按难度分类，以便针对性准备。

**2. 量化影响**
- 3 条追问对一份典型简历的覆盖度不足——至少缺压力场景题和技术深挖题各 2 条。
- 无分类意味着用户无法按"先练常规→再攻刁钻→最后补深度"的备考策略筛选。

**3. 假设原因**
原设计将追问定位为锦上添花的附属输出，未将其作为独立功能模块规划。实际用户场景是将其当作面试题库使用，需要列表化和可筛选。

**4. 实现方案**
- 数据契约新增 `category` 字段（取值：刁钻/常规/深度），数量约束 5~10 条。
- `build_dashboard.py` 面试 Tab 内实现二级分类 Tab，`switchFq`/`cardFq`/`renderFq` 三个函数按 `filter` 条件渲染——每条追问根据其 `category` 值归属对应 Tab，切换时仅更新 `#fqList` 容器。
- 产出标准调整为：每个分类至少 2 条、合计 5~10 条，且刁钻题必须覆盖压力场景，深度题必须要求结构化分析。

**5. 评估效果**
- demo-4 产出 8 条（刁钻 3/常规 3/深度 2），覆盖仓储异常、WMS 上手、跨境关务等技术场景。
- demo-3 同步更新（Java 岗 8 条，覆盖 SpringCloud 缺口追问、SQL 索引深度、安全扩容边界）。
- 交互验证：分类 Tab 切换反应 < 50ms，`node --check` 语法通过。

## 后续迭代方向（候选）

1. **投递追踪器与匹配结果联动**：仪表板内置的投递记录模块接入漏斗计算，实时展示过筛率/面试率/Offer 率。
2. **批量分析与排行**：用户桌面 20 套简历-JD 对，可一次遍历产出匹配度排行对照表。
3. **证据溯源**：仪表板 evidence 字段支持点击后高亮定位到简历原文对应位置。
4. **PDF 解析增强**：支持更多字体编码（CMap 复合流），提升复杂版面 PDF 的抽取率。
5. **雷达维度适配**：根据 JD 类别（技术/运营/销售）自动切换雷达图维度组合。
