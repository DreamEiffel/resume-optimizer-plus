# 简历优化师（resume-optimizer） `v2.0.2`

一个面向求职场景的简历诊断与面试准备工具。输入简历文件 + 岗位 JD，输出包含匹配度评估、竞争力分析、STAR 经历重构、MBTI 适配、面试追问预案的**自包含 HTML 仪表板**。

> 适用场景：互联网 / 快消 / 物流 / 金融等行业的校招、实习、社招简历诊断。

## 一、能力概览

### HTML 仪表板（5 个 Tab）

| Tab | 内容 |
|-----|------|
| 🎯 匹配度 | 综合匹配分 + **6 维 SVG 雷达图**（学历/技能/经验/工具/素质/加分）+ 命中/缺失关键词 + HR 诊断 |
| 💪 竞争力 | 总评 + 3 条优势（附原文佐证）+ 3 条劣势（附影响与改进建议） |
| 🛠 简历优化 | 按优先级排序的调整建议 + STAR 经历重构 |
| 🧬 MBTI 适配 | 适配度评级 + 角色画像 + 优势方向 + 面试盲区与应对 |
| 🎤 面试准备 | 1/3 分钟自我介绍 + **分类追问预案**（🔥刁钻 / 📋常规 / 🔍深度，5~10 条可筛选） |

### 数据可靠性

- 每条匹配关键词的 `evidence` 必须为简历原文的精确子串——发布前自动化校验拦截任意不一致。
- 仪表板数据仅存浏览器 `localStorage`（沙箱环境自动降级内存），不上传外部服务。

## 二、项目结构

```
项目根目录/
├── skill/                              Skill 包，2 个脚本
│   ├── SKILL.md                        技能定义
│   ├── scripts/
│   │   ├── extract_text.py             .docx/.pdf/.txt/.md → 纯文本
│   │   └── build_dashboard.py          analysis.json → 自包含 HTML
│   └── references/
│       ├── example-analysis.json       数据契约样例
│       ├── file-ingest-guide.md        文件输入参考
│       ├── jd-extraction-guide.md      JD 拆解参考
│       ├── star-playbook.md            STAR 重写参考
│       └── html-spec.md                HTML 模块布局说明
│
├── data/                               样例数据 & 解析器回归样本
│   ├── analysis.json                   数据契约样例
│   ├── applications.json               投递记录样例
│   └── samples/                        sample.docx / sample.pdf
│
├── test-runs/                          2 份端到端产物
│   ├── demo-3/                         陈宇轩·Java (72%)
│   └── demo-4/                         林嘉豪·物流专员 (80%)
│
├── tests/
│   └── test_record.md                  测试记录
│
├── iteration/
│   └── iteration_log.md                版本历史 + 4 例 5 步法迭代复盘
│
└── README.md
```

## 三、使用方式

### 在 WorkBuddy 中使用

将 `skill/` 目录复制到 WorkBuddy 技能路径后，对话中直接提供简历和 JD 文件即可触发：

```
用户：这是我的简历和投递 JD
Agent：提取文本 → 分析 → 渲染仪表板 → 呈现 HTML
```

### 手动运行脚本

```bash
# 1. 提取文件文本
python skill/scripts/extract_text.py --input "简历.docx" --output resume.txt
python skill/scripts/extract_text.py --input "JD.docx" --output jd.txt

# 2. 渲染仪表板（需已有 analysis.json）
python skill/scripts/build_dashboard.py \
  --analysis analysis.json \
  --output dashboard.html
```

### 仪表板内置功能

- 投递追踪器：记录公司/岗位/进展，≥3 条自动生成转化漏斗
- 导出/导入：JSON 格式备份与恢复
- 重新分析：将当前内容打包为提示词，贴回对话即可刷新分析

## 四、设计约束

- `analysis.json` 中 `evidence` 和 `starResults[].original` 必须为原文精确子串，每轮产出后自动校验。
- `mbtiAnalysis.provided=false` 时前端提示填写而非报错。
- 仪表板自包含，无外部 CDN 依赖。
- 沙箱 iframe / `file://` 协议下通过 `store` 适配层降级内存运行。

## 五、版本

- 当前版本：`v2.0.2`
- 迭代历史详见 `iteration/iteration_log.md`
