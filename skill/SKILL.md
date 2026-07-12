---
name: resume-optimizer
description: "AI-native resume optimizer and job-search strategist. Decomposes a JD, performs semantic resume-to-JD matching with synonym reasoning (the part a grep can never do), adapts strategy to MBTI, reframes experience into quantified STAR stories, and predicts interview follow-ups — then renders a self-contained interactive HTML dashboard. Use when the user wants resume diagnosis, JD match analysis, STAR rewriting, self-introduction, or application tracking."
description_zh: "AI 原生简历优化与求职策略技能"
version: 2.0.0
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
display_name: "简历优化师"
visibility: "public"
---

# 简历优化师

以 AI 推理为核心的简历优化技能：理解 JD 与简历的语义等价关系、量化匹配度、按 MBTI 定制策略、用 STAR 重构经历、预测面试追问——最后渲染为自包含 HTML 仪表板。

## 何时触发

用户提到：分析简历 / 简历优化 / 我和这个岗位匹配吗 / 怎么提高竞争力 / 帮我诊断简历 / 生成求职报告。

## 前置条件

用户必须提供 **简历文件** 和 **JD 文件**（.docx / .pdf / .txt / .md）。MBTI 类型可选。

## 工作流程（唯一路径）

### ① 提取文本

用 `scripts/extract_text.py` 把文件变成纯文本。失败则回退 Read 工具。

```bash
python scripts/extract_text.py --input "简历.docx" --output resume.txt
python scripts/extract_text.py --input "JD.docx" --output jd.txt
```

### ② AI 分析（核心）

**⚠️ 铁律：一切分析必须基于用户文件的真实原文。不得虚构项目、编造技能、添加文件中不存在的工作经历。**

在拿到简历和 JD 原文后，执行 5 项推理：

1. **语义匹配**：逐条比对 JD 要求与简历内容，做同义推理（JD 写「用户增长」≈ 简历写「拉新获客」），计算 0-100 的匹配度分数。每条命中关键词必须附带简历原文作为证据。同时给出 6 维雷达评分（学历匹配 / 核心技能 / 实操经验 / 工具系统 / 综合素质 / 加分项，各自 0-100），供仪表板画雷达图。
2. **竞争力诊断**：给出总评 + 3 条优势（附简历原文佐证）+ 3 条劣势（附影响分析 + 可落地改进建议）。
3. **STAR 重写**：从简历中选 2-3 段经历，按情境-任务-行动-结果重写，`original` 必须是简历原文原句，`rewritten` 是在原文基础上强化量化与结构，**不添加原文中没有的事实**。
4. **MBTI 适配**（可选）：若用户提供 MBTI，给出适配度评级、角色画像、优势方向、盲区与应对策略。
5. **自我介绍 + 追问预案**：生成 1 分钟 / 3 分钟两版自我介绍，预测 **5~10 个面试追问**（封顶 10 条），每条按难度分类——`刁钻`（压力问 / 边界场景）、`常规`（高频问题）、`深度`（技术深挖）——并给出备答框架。

输出为 `analysis.json`，结构严格遵循下方数据契约。

### ③ 渲染仪表板

```bash
python scripts/build_dashboard.py \
  --analysis analysis.json \
  --output dashboard.html
```

脚本产出**自包含** HTML（无需网络、无 CDN 依赖），包含匹配度圆环、竞争力优劣势、简历优化建议、MBTI 适配、面试准备 5 个 Tab。

### ④ 呈现结果

将 dashboard.html 呈现给用户即可。

## 数据契约

```json
{
  "profile": { "mbti": "INTJ" },
  "resume": "原始简历全文",
  "jd": "原始JD全文",
  "analysis": {
    "matchScore": 72,
    "radarScores": { "学历匹配": 100, "核心技能": 85, "实操经验": 75, "工具系统": 60, "综合素质": 90, "加分项": 40 },
    "radarAnalysis": "雷达图解读：长板在学历/核心技能/综合素质(≥85)，短板在工具系统(60)和加分项(40)…",
    "matchedKeywords": [ { "word": "Java", "evidence": "简历原文佐证", "frequency": 6 } ],
    "missingKeywords": [ { "word": "SpringCloud", "frequency": 1 } ],
    "hrDiagnosis": "HR 3秒视角的一段诊断",
    "competitiveness": {
      "summary": "一段总体竞争力评语",
      "strengths": [ { "point": "优势点", "detail": "说明", "evidence": "简历原文摘录" } ],
      "weaknesses": [ { "point": "劣势点", "detail": "说明", "impact": "影响", "improvement": "可落地改进建议" } ]
    },
    "resumeAdvice": [ { "aspect": "调整方面", "priority": "高/中/低", "action": "具体改法", "reason": "为何有效" } ],
    "mbtiAnalysis": { "provided": true, "fitLevel": "高", "rolePortrait": "", "strengths": [""], "blindSpots": [{"weakness":"","strategy":""}] },
    "starResults": [ { "title": "经历1", "original": "原文", "rewritten": "STAR重写", "transferable": [""] } ],
    "selfIntroduction": { "short": "1分钟版", "long": "3分钟版" },
    "followUpQuestions": [ { "category": "刁钻/常规/深度", "question": "追问", "answerFramework": "备答思路" } ]
  }
}
```

## 辅助脚本

| 脚本 | 用途 |
|------|------|
| `scripts/extract_text.py` | .docx/.pdf/.txt/.md → 纯文本 |
| `scripts/build_dashboard.py` | analysis.json → 自包含 HTML 仪表板 |

## 注意事项

- **事实性铁律**：`evidence`/`original` 必须是原文原句；`rewritten`/`improvement` 基于原文展开，不编造经历。宁可少写，不写假的。
- `mbtiAnalysis.provided=false` 时前端显示「填写 MBTI 可获得更精准分析」。
- 仪表板数据仅存浏览器本地（localStorage，不可用时回退内存），不上传外部服务。
- 仪表板内的「交给 AI 重新分析」按钮供终端用户自行触发重算，与 Skill 内的 AI 分析流程无关。
