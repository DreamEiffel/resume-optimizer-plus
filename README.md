# 简历优化师（resume-optimizer） `v2.0.2`

把一份简历和一份岗位 JD 扔进去，出来一个**可直接打开的 HTML 仪表板**——告诉你匹配度多少、强在哪弱在哪、经历怎么改、面试会被问什么。

> 适用：互联网、快消、物流、金融等行业的校招 / 实习 / 社招。

---

## 安装（从 GitHub 下载后）

这是一份 WorkBuddy Skill。下载后放进你的 WorkBuddy 技能目录即可生效。

**1. 下载**

```bash
git clone https://github.com/DreamEiffel/resume-optimizer-plus.git
```

或者直接 Download ZIP 解压。

**2. 安装到 WorkBuddy**

把 `skill/` 文件夹复制到：

| 系统 | 路径 |
|------|------|
| Windows | `C:\Users\<你的用户名>\.workbuddy\skills\resume-optimizer\` |
| macOS / Linux | `~/.workbuddy/skills/resume-optimizer/` |

目标路径里应该有 `SKILL.md`、`scripts/`、`references/` 三个在根目录。

**3. 开始使用**

在 WorkBuddy 对话里输入：

> 帮我分析这份简历和 JD

然后把简历文件和 JD 文件拖进对话。如果知道自己的 MBTI 类型也可以一并告诉它。

### 没有 WorkBuddy？其他 Agent 一样用

这个 Skill 的核心是**平台无关的**——两个 Python 脚本 + 一份 JSON 数据契约，不绑定任何特定 Agent。

| 组件 | 作用 | 平台 |
|------|------|:--:|
| `scripts/extract_text.py` | .docx/.pdf/.txt → 纯文本 | 任意 Python 环境 |
| `scripts/build_dashboard.py` | analysis.json → 自包含 HTML | 任意 Python 环境 |
| `data/analysis.json` | 数据契约样例（含全字段） | 任意 LLM 按此格式产出分析 |
| `references/` | JD 拆解、STAR 重写、HTML 布局指南 | 给 Agent 看的"怎么做"手册 |
| `dashboard.html` | 最终交付物 | 任意浏览器双击打开 |

**在其他 Agent 中的用法和 WorkBuddy 一样：**

1. 把简历/JD 文件路径交给 Agent
2. Agent 调 `extract_text.py` 提取文本
3. Agent 按 `references/` 指南分析，生成 `analysis.json`
4. Agent 调 `build_dashboard.py` 渲染 `dashboard.html`
5. 把 HTML 给用户

**唯一平台相关的只有 `SKILL.md`**（WorkBuddy 的触发词/工作流格式）——其他 Agent 用户可以不看它，直接拿下面这两个脚本跑：

---

## 怎么用（10 秒上手）

```
给文件                        出结果
┌──────────┐               ┌─────────────────────┐
│ 简历.docx │──┐            │  📊 dashboard.html   │
│ JD.docx   │──┤  分析渲染   │  ├ 雷达图 + 匹配度   │
│ MBTI(可选)│──┘            │  ├ 优势劣势拆解      │
└──────────┘               │  ├ 简历逐条改法      │
                           │  ├ 性格适配建议      │
                           │  └ 面试追问题库      │
                           └─────────────────────┘
```

在 WorkBuddy 里，安装后直接在对话中说「帮我分析这份简历和 JD」即可，剩下的自动完成。

### 不用 WorkBuddy？手动脚本也能跑

```bash
# 1. 提取文件文本
python skill/scripts/extract_text.py --input 简历.docx --output resume.txt
python skill/scripts/extract_text.py --input JD.docx --output jd.txt

# 2. 渲染仪表板（需已有 analysis.json）
python skill/scripts/build_dashboard.py --analysis analysis.json --output dashboard.html
```

两个脚本都是纯 Python 标准库，`extract_text.py` 首次处理 .docx/.pdf 时会自动安装 `python-docx`/`pypdf`。

---

## 仪表板里有什么（5 个 Tab）

### 🎯 匹配度
- **综合匹配分数**（0-100）+ 进度条
- **6 维 SVG 雷达图**一眼看强弱——学历、核心技能、实操经验、工具系统、综合素质、加分项
- 已命中关键词列表（每条附简历原文出处）
- 缺失关键词（JD 要了但你没写）
- 一段 HR 视角的 3 秒诊断

### 💪 竞争力优劣势
- 总体竞争力评语（200 字）
- 3 条优势，每条附「简历原文摘录」作为佐证
- 3 条劣势，每条附「影响评估」+「可落地的改进建议」

### 🛠 简历优化
- 按优先级（高/中/低）排序的调整建议，每条说清楚：**改哪、怎么改、为什么有效**
- 2~3 段经历用 **STAR 法则**（情境→任务→行动→结果）重写，左边放原文、右边放优化版

### 🧬 MBTI 适配
- 岗位性格画像 + 适配度评级（高/中/低）
- 3 条优势发挥方向（你的性格在岗位上怎么用）
- 3 个面试盲区及应对策略（面试官会抓住你的性格弱点问什么）

### 🎤 面试准备
- **1 分钟版 + 3 分钟版**自我介绍（直接可以拿来背）
- **5~10 条追问预案**，按难度分成三个筛选页：
  - 🔥 刁钻——压力题、边界场景（"你没做过凭什么胜任？"）
  - 📋 常规——高频题（"介绍你的项目""为什么选我们"）
  - 🔍 深度——技术挖坑题（"索引怎么优化的？讲具体步骤"）

### 附赠：投递追踪器
- 记录每次投递的公司、岗位、进展（简历过筛 → 一面 → 二面 → Offer）
- 自动生成转化漏斗（投了多少→过了多少→面了多少→拿了几个 Offer）

---

## 项目结构

```
├── skill/                          # 核心 Skill 包
│   ├── SKILL.md                    技能定义（触发词、工作流、数据契约）
│   ├── scripts/
│   │   ├── extract_text.py         .docx/.pdf/.txt/.md → 纯文本
│   │   └── build_dashboard.py      analysis.json → 自包含 HTML
│   └── references/                 参考文档（JD拆解、STAR、HTML规范等）
│
├── data/                           样例数据
│   ├── analysis.json               完整 v2.0.2 契约样例
│   ├── applications.json           投递记录样例
│   └── samples/                    PDF/DOCX 解析器回归样本
│
├── test-runs/                      端到端验证产物
│   ├── demo-3/                     陈宇轩·Java 开发 (72%·INTJ)
│   └── demo-4/                     林嘉豪·物流专员 (80%·INFJ)
│
├── tests/          test_record.md
├── iteration/      iteration_log.md（4 例 5 步法迭代复盘）
└── README.md
```

---

## 设计原则

| 原则 | 说明 |
|------|------|
| **原文不可篡改** | `evidence` 和 `original` 必须是简历原文精确子串，发布前自动校验——写不出证据就留空，不编造 |
| **零依赖展示** | 仪表板是单个 HTML 文件，无 CDN、无外部 CSS/JS，双击即开 |
| **沙箱不崩** | `localStorage` 不可用自动降级内存，iframe / `file://` 下也能正常渲染 |
| **不上传数据** | 所有数据存在浏览器本地，用户可导出/导入 JSON 备份 |
