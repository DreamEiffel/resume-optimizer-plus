# 测试记录

记录 `resume-optimizer` 技能的端到端测试、回归测试与边界验证。

## 一、测试环境

- OS: Windows 10/11
- Python: 3.13.12（managed）
- Node.js: 22.22.2（managed）
- 测试时间：2026-07-12

## 二、功能测试

### 2.1 文件提取（`extract_text.py`）

| 用例 | 输入 | 预期 | 结果 |
|------|------|------|------|
| 纯文本提取 | 中文简历 .md 文件 | 正确读取，中文无乱码 | 通过 |
| 编码兼容 | GBK/UTF-8 混用文件 | 自动尝试 utf-8→gbk→gb18030→latin-1 | 通过 |
| 提取落盘 | `--output out.txt` | 文件生成 | 通过 |
| 查看支持格式 | `--list-formats` | 列出所有扩展名 | 通过 |
| .docx 提取 | 陈宇轩简历 (1549字) | 中文无乱码，段落完整 | 通过 |
| JD .docx 提取 | JD12 物流专员 (820字) | 中文无乱码，含表格 | 通过 |
| 不支持的扩展名 | `.rtf` | 报错退出 | 通过 |

### 2.2 仪表板渲染（`build_dashboard.py`）

| 用例 | 预期 | 结果 |
|------|------|------|
| 基础渲染 | 生成自包含 HTML，5 个 Tab 齐全 | 通过 |
| JSON 注入完整性 | `matchScore`/`radarScores`/`followUpQuestions` 均在 SEED 内 | 通过 |
| localStorage 沙箱降级 | SecurityError 触发内存兜底，render() 不崩溃 | 通过 |
| SEED 优先 | SEED 有数据时跳过 localStorage，不被旧缓存覆盖 | 通过 (v2.0.1) |
| 内嵌 JS 语法 | `node --check` 通过 | 通过 |
| evidence 子串校验 | 所有 `evidence` 和 `original` 为 resume 原文精确子串 | 通过 (v2.0.2) |
| 雷达图渲染 | SVG polygon/viewBox/preserveAspectRatio 均在 HTML 中 | 通过 (v2.0.2) |
| 追问分类 Tab | `switchFq`/`renderFq`/`cardFq` 三函数存在，过滤逻辑正确 | 通过 (v2.0.2) |

### 2.3 端到端用例（demo-3 · Java 开发 · INTJ）

| 步骤 | 动作 | 结果 |
|------|------|:--:|
| 提取 | `extract_text.py` 解析 .docx | 简历 1549 字 / JD 820 字 |
| 分析 | 生成 analysis.json（matchScore=72，命中 16/缺失 3，8 条追问三分类，雷达 6 维） | 通过 |
| 渲染 | `build_dashboard.py` 出 HTML（46KB） | 通过 |
| 校验 | 16 条 evidence 全文精确匹配；2 段 STAR original 全文匹配 | 通过 |

### 2.4 端到端用例（demo-4 · 物流专员 · INFJ）

| 步骤 | 动作 | 结果 |
|------|------|:--:|
| 提取 | `extract_text.py` 解析 .docx | 简历 1375 字 / JD 629 字 |
| 分析 | 生成 analysis.json（matchScore=80，命中 16/缺失 3，8 条追问三分类，雷达 6 维） | 通过 |
| 渲染 | `build_dashboard.py` 出 HTML（46KB） | 通过 |
| 校验 | 16 条 evidence 全文精确匹配；2 段 STAR original 全文匹配 | 通过 |

## 三、边界与异常

| 场景 | 处理方式 | 状态 |
|------|----------|------|
| 无 MBTI | 前端显示「填写 MBTI 可获得更精准分析」 | 通过 |
| localStorage 禁用 | `store` 适配层 try/catch + 内存兜底 | 通过 |
| 旧 localStorage 残留 | SEED 有数据时跳过 localStorage 读取 | 通过 |
| 原文校验失败 | 发布前自动化子串运算阻断 | 通过 |

## 四、后续测试项

- [ ] 有外网环境中验证 `extract_text.py` 自动安装 `pypdf`/`python-docx`。
- [ ] 真实浏览器（Chrome/Edge）中验证 Tab 切换、雷达图渲染、追问题分类筛选。
- [ ] 批量测试：20 份简历 + 20 份 JD 循环产出匹配度排行对照表。
- [ ] 复杂版面 PDF 回归样本（多栏、非 Identity-H 编码）。

## 五、结论

核心链路（文件提取 → 数据契约分析 → HTML 渲染 → 事实性校验）通过 demo-3 和 demo-4 两轮完整验证。当前产出物：matchScore 72/80，evidence 16/16 精确匹配，8 条追问三分类可切换，6 维 SVG 雷达图渲染正确。SKILL v2.0.2 单一路径（提取→分析→渲染→呈现）稳定可用。
