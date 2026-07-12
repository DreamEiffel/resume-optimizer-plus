# HTML 仪表板规范（数据契约 / 模块 / 视觉 / 调用）

`scripts/build_dashboard.py` 把 AI 分析结果渲染成**自包含** HTML 仪表板。本文档定义
数据契约、页面模块、视觉令牌，以及脚本调用方式，供 AI 产出 `analysis.json` 时对齐。

## 一、数据契约（脚本以此为准）

### analysis.json
```json
{
  "profile": { "name": "", "school": "", "major": "", "grade": "", "mbti": "" },
  "resume": "原始简历文本",
  "jd": "原始JD文本",
  "analysis": {
    "matchScore": 68,
    "matchedKeywords": [ { "word": "数据分析", "evidence": "简历原文出处", "frequency": 5 } ],
    "missingKeywords": [ { "word": "SQL", "frequency": 3 } ],
    "hrDiagnosis": "HR 3秒诊断文本",
    "mbtiAnalysis": {
      "provided": true,
      "fitLevel": "高",
      "rolePortrait": "岗位性格画像",
      "strengths": ["优势1"],
      "blindSpots": [ { "weakness": "盲区", "strategy": "应对" } ]
    },
    "starResults": [
      { "title": "经历1 - 补强方向：XX", "original": "原始", "rewritten": "STAR重写", "transferable": ["数据分析"] }
    ],
    "selfIntroduction": { "short": "1分钟版", "long": "3分钟版" },
    "followUpQuestions": [ { "question": "追问", "answerFramework": "备答框架" } ],
    "review": {
      "highMatchFeatures": ["..."],
      "failureCommonalities": ["..."],
      "suggestions": ["..."]
    }
  }
}
```
- `mbtiAnalysis.provided=false` → 前端显示填写提示，不报错。
- `analysis.review`（可选）→ 由 AI 在 ≥3 条投递记录时补充，供 `review.py` 汇总。

### applications.json（记录数组）
```json
[ { "id": 1739123456789, "company": "字节跳动", "position": "数据分析实习生", "result": "二面", "date": "2026-01-15" } ]
```
`result` ∈ {简历过筛, 一面, 二面, 三面, HR面, Offer, 拒信, 默拒}。

## 二、页面模块（自上而下）
1. 头部：标题 + 匹配度圆环（SVG）+ 副标题。
2. 个人档案：姓名/学校/专业/年级/MBTI，可编辑存 localStorage。
3. 📎 上传简历 / JD 文件（浏览器内，模块 3 上方独立卡片）：用户可在仪表板里直接选文件，前端**本地读取**后填入文本域并保存——不上传服务器、不重跑 AI。支持 `.txt/.md/.csv/.json/.html` 等纯文本类，以及 **`.pdf` / `.docx` / `.docm`**：PDF 用浏览器原生 `DecompressionStream` 解压 FlateDecode 流并抽取文本（尽力还原 ToUnicode 中文），DOCX 用原生解 ZIP + 解压 `word/document.xml`。`.doc` 旧格式不支持，提示另存为 `.docx` 或在对话中由 AI 解析。扫描件 / 复杂编码若解析不完整，对话层 AI 解析仍是可靠后备（见 `references/file-ingest-guide.md`）。
4. 简历与 JD 文本（可折叠，默认展开）：显示/编辑已上传或已分析的文本；「保存到本地」仅持久化文本编辑，浏览器内不会重跑 AI。
4. 匹配度仪表盘：大号百分比 + 进度条、命中(绿)/缺失(红)标签、HR 诊断引用框。
5. MBTI 适配：有则评级/优势/盲区；无则提示。
6. STAR 重构：每经历卡片，左原文(灰)右重构(白，可复制)+能力标签。
7. 自我介绍 + 追问预案：Tab 切换 1/3 分钟版；追问列表。
8. 投递追踪器：表单 + 倒序记录表（含删除）。
9. 复盘报告：≥3 条可用；漏斗 + 各岗位过筛率 +（AI 定性结论）。
10. 数据管理：导出 / 导入 / 清空（二次确认）。

## 三、视觉令牌
- 主色 `--brand:#4A6BFF`；背景 `--bg:#f8fafc`；卡片 `#fff` 圆角 12px，阴影 `0 2px 8px rgba(0,0,0,.06)`。
- 标签圆角 16px、内边距 4px 12px、字号 13px；最大宽度 1200px 居中、左右内边距 20px；移动端响应式。

## 四、调用方式
```bash
python scripts/build_dashboard.py --analysis analysis.json \
    [--applications applications.json] --output dashboard.html
```
产物 `dashboard.html` 自包含，双击即可在浏览器打开；所有数据存于该浏览器 localStorage，不上传任何服务器。
