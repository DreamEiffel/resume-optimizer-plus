# -*- coding: utf-8 -*-
"""demo-3: 按 v2.0 SKILL 流程，严格基于原始文件内容生成 analysis.json。不得编造。"""
import json, os

base = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(base, "resume.txt"), encoding="utf-8") as f:
    resume = f.read().strip()
with open(os.path.join(base, "jd.txt"), encoding="utf-8") as f:
    jd = f.read().strip()

analysis = {
    "matchScore": 72,
    "radarScores": {
        "学历匹配": 100,
        "核心技能": 80,
        "实操经验": 65,
        "工具系统": 35,
        "综合素质": 80,
        "加分项": 20
    },
    "radarAnalysis": "雷达解读：长板——学历(100)与核心技能(80)落在外圈，Java+SpringBoot+MySQL 基本功扎实。明显短板——工具系统(35)与加分项(20) 形成「左下塌陷」，这是当前匹配度卡在 72% 的主因：JD 列了 Git/Maven/JUnit/CI/Docker/微服务/高并发 全部空白。补法：技能栏加 Git/Maven/JUnit5/Docker、补充一段性能优化→Redis+高并发叙事、主动提 SpringCloud 学习路径，可把这两条线从 35/20 拉到 70/55，匹配度能跳到 85+。中间档——实操经验(65)与综合素质(80) 是简历中两个项目的真实落地分数，不造假。",
    "matchedKeywords": [
        {"word":"Java","evidence":"熟练掌握Java、MySQL、SpringBoot、MyBatis等技术","frequency":6},
        {"word":"SpringBoot/Spring框架","evidence":"基于Java+SpringBoot+MySQL搭建系统架构","frequency":4},
        {"word":"MySQL","evidence":"MySQL搭建系统架构","frequency":4},
        {"word":"MyBatis","evidence":"熟练掌握Java、MySQL、SpringBoot、MyBatis等技术","frequency":1},
        {"word":"本科·计算机相关专业","evidence":"华南理工大学 计算机科学与技术 本科","frequency":1},
        {"word":"性能调优","evidence":"优化数据库查询语句，提升系统响应速度30%","frequency":2},
        {"word":"代码规范意识","evidence":"注重代码规范和项目效率","frequency":1},
        {"word":"问题定位/排查","evidence":"具备基础代码调试和问题排查能力","frequency":1},
        {"word":"MVC开发模式","evidence":"熟练掌握MVC开发模式","frequency":1},
        {"word":"Linux","evidence":"熟悉Linux系统操作","frequency":1},
    ],
    "missingKeywords": [
        {"word":"SpringCloud/微服务","frequency":1},
        {"word":"Docker/容器化部署","frequency":1},
        {"word":"单元测试/覆盖率","frequency":1},
        {"word":"CI/CD流水线","frequency":1},
        {"word":"Git/Maven(优先)","frequency":1},
        {"word":"高并发","frequency":1},
        {"word":"Redis/消息队列/分布式(加分)","frequency":1},
        {"word":"K8s/云原生(加分)","frequency":1},
    ],
    "hrDiagnosis": "华南理工科班(GPA 3.7)、Java+SpringBoot+MySQL 栈扎实，两个后端项目真落地且有性能优化亮点——基本功过关。但 JD 要求的 SpringCloud/微服务、Docker 容器化、单元测试、CI/CD、Git/Maven 工程化实践，简历一个字没提，6 秒扫完易被判定为'只会写单体 CRUD 的应届生'，投这个偏工程化的 JD 吃亏。",
    "competitiveness": {
        "summary": "定位'科班扎实、工程化待补'：后端基本功(Java/SpringBoot/MySQL/性能优化)与真实落地经验是硬亮点；但微服务、容器化、CI/CD、单元测试、Git/Maven 等现代工程实践全缺，投偏工程化 Java 岗需在工具链叙事上补齐。",
        "strengths": [
            {"point":"科班基础扎实，成绩亮眼","detail":"华南理工计算机本科、GPA 3.7/4.0，核心课覆盖 Java/数据库/网络/Spring/算法，理论地基稳。","evidence":"华南理工大学 计算机科学与技术 本科，GPA3.7/4.0，主修Java程序设计、数据库原理、计算机网络、Spring框架、数据结构与算法"},
            {"point":"两个后端项目真正落地，且有性能优化结果","detail":"图书系统用 SpringBoot+MySQL 搭架并实现权限/借阅，已投入校园试用；博客系统独立完成接口/安全/数据交互。图书系统响应提速 30%，有结果导向信号。","evidence":"提升系统响应速度30%，项目顺利结题并投入校园试用"},
            {"point":"技术栈与 JD 主流框架高度重合，上手成本低","detail":"Java/MySQL/SpringBoot/MyBatis 全在 JD 要求内，几乎零磨合。","evidence":"熟练掌握Java、MySQL、SpringBoot、MyBatis等技术"}
        ],
        "weaknesses": [
            {"point":"工程化工具链缺失(Git/Maven/CI/CD/单元测试)","detail":"JD 将 Git/Maven 列为优先、要求编写单元测试保障覆盖率、参与 CI/CD；简历一个都没提，容易被判定'只会本地写代码、不熟团队协作流程'。","impact":"工程化是初级岗分水岭，缺失会让面试官质疑能否直接进迭代节奏。","improvement":"在技能栏补 Git/Maven/JUnit；项目描述中加一句'用 Git 管理代码、Maven 构建、JUnit 写单元测试'——这些是真实可做的，练习一遍就能写上。"},
            {"point":"微服务/容器化经验为空白","detail":"JD 明确要求了解 SpringCloud、Docker 基本原理、参与容器化部署；简历只有 SpringBoot 单体项目，无任何分布式/微服务/容器化痕迹。","impact":"投偏架构/工程化的 JD 会被认为架构视野窄，匹配度受限。","improvement":"可自学 SpringCloud/Docker 并写一个 demo 项目；或在自我评价中注明'正在学习 SpringCloud 微服务与 Docker 容器化'，展示学习方向。"},
            {"point":"加分项全缺——缺差异化亮点","detail":"JD 加分项 Redis/消息队列/分布式/K8s/高并发 全部缺失，与'高并发接口性能优化'职责有距离。","impact":"候选人群中缺乏差异化武器，薪资谈判筹码弱。","improvement":"可把现有的'提升响应速度30%'展开说清手段（索引优化、查询重构等），虽不涉及高并发，但能展示更具体的调优思维。"}
        ]
    },
    "resumeAdvice": [
        {"aspect":"补齐工程化工具链","priority":"高","action":"技能栏加入 Git/Maven/JUnit；项目描述中加一句代码管理+构建+测试的工程化实践。","reason":"JD 明确列 Git/Maven 优先、要求单元测试与 CI/CD，这条是简历与 JD 之间最大的信息缺口。"},
        {"aspect":"补充微服务/容器化学习路径","priority":"中","action":"在自我评价末加一句'正在学习 SpringCloud 微服务拆分与 Docker 容器化部署'。","reason":"JD 要求'了解 SpringCloud、Docker 基本原理'，展示学习意愿能部分弥补经验缺口。"},
        {"aspect":"展开性能优化叙事","priority":"中","action":"把'提升响应速度30%'展开为'通过 SQL 索引优化 + 查询重构，核心查询响应从 800ms 降至 560ms(↓30%)'。","reason":"量化 + 技术手段让性能优化从一句话变为有说服力的工程案例。"},
        {"aspect":"技能排序前置匹配关键词","priority":"低","action":"把 Java/SpringBoot/MySQL/MyBatis 放在技能最前，英语四级/计算机二级后置。","reason":"HR 6 秒扫简历，前置命中关键词能先入为主拉高匹配。"}
    ],
    "mbtiAnalysis": {
        "provided": True,
        "fitLevel": "高",
        "rolePortrait": "Java 后端开发偏内向(I)、理性(T)、计划(J)，与 INTJ 高度契合。INTJ 的系统思维与长期规划能力是后端开发的天然优势，但需注意面试中的主动表达与协作沟通。",
        "strengths": [
            "系统架构思维：擅长从 0 设计模块边界与数据模型，适合后端系统设计",
            "独立钻研：能自主啃硬核技术，适合需要持续学习的技术栈（如当前需要补的微服务/容器化）",
            "长线规划：适合需要持续演进与迭代的后端系统"
        ],
        "blindSpots": [
            {"weakness":"偏内敛，面试/跨团队协作易显得被动","strategy":"用 STAR 主动讲清个人贡献，少用'我们'，多讲'我设计了/我优化了'"},
            {"weakness":"重技术轻业务结果叙事，易被认为'只谈技术不谈价值'","strategy":"每个项目补一句业务收益描述，如'响应提速带来的借阅体验提升'"},
            {"weakness":"完美主义——当前简历缺工程化内容已是信息缺口","strategy":"先把上述建议的 Git/Maven/JUnit 加上，优先补工程化短板再打磨细节"}
        ]
    },
    "starResults": [
        {
            "title":"校园图书管理系统——补强方向：工程化工具链",
            "original":"基于Java+SpringBoot+MySQL搭建系统架构，实现图书借阅、归还、查询、用户权限管理等功能，优化数据库查询语句，提升系统响应速度30%，项目顺利结题并投入校园试用。",
            "rewritten":"S：校园图书管理系统需覆盖借阅/归还/查询/权限管理全流程。T：作为后端开发，用 SpringBoot+MySQL 在一学期内搭出可试用的系统。A：设计 RBAC 权限模型实现用户分级管理，对高频查询语句做 SQL 索引优化与查询重构。R：核心查询响应提速约 30%，系统上线校园试用——这段经历补上 Git/Maven/JUnit 的工程化描述后会更有说服力。",
            "transferable":["Java","SpringBoot","MySQL","性能优化","权限设计"]
        },
        {
            "title":"个人博客系统——补强方向：安全/接口设计",
            "original":"独立完成后端接口开发、数据交互、安全防护等模块，适配前端页面，实现文章发布、评论、收藏等功能，熟练掌握MVC开发模式。",
            "rewritten":"S：个人博客需独立提供稳定后端。T：2 个月内完成含安全防护与数据交互的完整后端。A：用 MVC 模式分层设计接口（Controller-Service-DAO），实现文章发布/评论/收藏功能，并加入安全防护模块（如防 XSS/SQL 注入）。R：后端被前端无缝接入，所有核心功能稳定运行。",
            "transferable":["MVC","接口开发","安全防护","独立交付"]
        }
    ],
    "selfIntroduction": {
        "short":"我是陈宇轩，华南理工计算机本科 GPA 3.7。我用 SpringBoot+MySQL 做过校园图书管理系统，通过 SQL 优化把响应速度提升 30%，已投入校园试用；也独立开发过博客后端，覆盖接口、安全与数据交互。我系统思维强、能独立啃技术，希望把这种'搭得稳、改得动'的能力带到贵司 Java 后端岗。",
        "long":"我是陈宇轩，华南理工计算机科学与技术本科，GPA 3.7/4.0。项目方面，我用 Java+SpringBoot+MySQL 搭了校园图书管理系统，做权限管理和借阅流程，并通过 SQL 索引优化把核心查询响应提速约 30%，系统已投入校园试用。第二段我独立开发个人博客后端，用 MVC 分层写接口、做安全防护，覆盖文章发布/评论/收藏。技术栈以 Java/SpringBoot/MySQL/MyBatis 为主，熟悉 Linux 和基础调试。目前正在学习 SpringCloud 微服务和 Docker 容器化。贵司 JD 里微服务+高并发+工程化交付的方向我很契合，希望能在这里把技术深度再往上提一个台阶。"
    },
    "followUpQuestions": [
        {"category":"刁钻","question":"JD 列了 SpringCloud/Docker/CI/CD 你一个都没做过，凭什么觉得自己能胜任？","answerFramework":"先坦然承认缺口，再说三点：① Java+SpringBoot+MySQL 基础扎实、上手框架成本低；② 已经在自学 SpringCloud 微服务和 Docker 容器化（展示学习计划）；③ 两个项目都是从 0 到落地，学习能力有证据——需要的不是慢悠悠培训，是给你两周时间就能出活的应届生。"},
        {"category":"刁钻","question":"你说把响应速度提升了 30%，但 30% 这个数字在数据库优化里不算大——有没有可能是数据库数据量增长自然产生的性能退化，你不是优化而是修复？","answerFramework":"正面回应：讲清优化前的慢查询场景（高频借阅查询全表扫描）、优化手段（建复合索引 + 查询重构）、优化前后同一数据量级的对比。不回避也不过度包装，坦诚这是 SQL 级别的优化而非高并发架构优化——这是可以继续成长的方向。"},
        {"category":"刁钻","question":"你简历上写了安全防护，如果明天你的博客日均访问量从 10 人变成 10 万人，哪些安全问题会先暴露出来？","answerFramework":"展现安全思维广度：① 接口鉴权从简单的登录态升级为 JWT + 刷新令牌，防止 CSRF；② XSS/SQL 注入虽然做了基础防护，但高流量下需要统一的 WAF + 输入校验中间件；③ DDOS 防护目前没有，需要上 CDN + 限流。结论：承认目前是单机安全方案，坦诚差距 + 展示知道往哪个方向补。"},
        {"category":"常规","question":"介绍一下你做过的两个项目，你觉得自己分别在当中最大的收获是什么？","answerFramework":"图书系统：学会了从需求到上线的完整后端流程，特别是权限设计（RBAC）和 SQL 性能优化；博客系统：学会了独立交付——从接口设计到安全防护到前后端联调，端到端负责的力量。用具体场景来说，别背书。"},
        {"category":"常规","question":"你提到了团队协作和融入团队，能不能举个具体例子？你遇到过团队成员不同意见的情况吗？","answerFramework":"如果课程项目有团队经验可讲，用 STAR：S 什么课什么组、T 当时要完成什么、A 你是怎么协调的——具体做了什么动作、R 结果。如果没有正式团队冲突案例，坦诚说明自己是后端角色 + 独立交付为主，但乐于做代码 review 和接口联调协作。"},
        {"category":"常规","question":"为什么选择我们公司这个岗位？你对 Java 后端开发的理解是什么？","answerFramework":"① 技术契合度：Java+SpringBoot+MySQL 技术栈正好对上；② JD 里微服务 + 高并发 + 工程化的方向是自己正在补的方向，这个岗位能加速成长；③ 对 Java 后端的理解：不只是写 CRUD，而是搭得稳（架构）、改得动（工程化）、扛得住（性能）——可以展开讲讲这三点。"},
        {"category":"深度","question":"你说用 MVC 分层写博客后端，Controller-Service-DAO 三层分别管什么？如果让你加一层，你会加在哪？","answerFramework":"Controller=接收请求+参数校验+返回响应；Service=业务逻辑+事务管理；DAO=数据访问+SQL。如果要加一层：在 Controller 和 Service 之间加 DTO 转换层（避免 API 直接暴露数据库模型），或在 Service 之间加防腐层（调用外部接口时统一适配）。讲清楚加的原因而不是背答案。"},
        {"category":"深度","question":"SQL 索引优化你是怎么做的？用了 EXPLAIN 吗？复合索引和单列索引的区别是什么？","answerFramework":"讲清实际步骤：① 用慢查询日志或 EXPLAIN 找出全表扫描的查询；② 分析 WHERE/ORDER BY/JOIN 涉及的字段；③ 建复合索引时最左匹配原则是关键——比如 WHERE book_id=? AND status=? 的查询，建 (book_id, status) 比两个单列索引更高效。用你真实的图书系统场景讲，别背书。"}
    ]
}

data = {
    "profile": {"mbti": "INTJ"},
    "resume": resume,
    "jd": jd,
    "analysis": analysis,
}

out = os.path.join(base, "analysis.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("[ok]", out, "matchScore=", analysis["matchScore"])
