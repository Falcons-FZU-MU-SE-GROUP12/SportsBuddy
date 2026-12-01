# Falcons（第 12 组）· Beta 冲刺（一）：Alpha 阶段问题总结与改进方案

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 1：Alpha 阶段问题总结（20 分） |
| **团队名称** | Falcons（Group 12）— SportsBuddy 校园运动组局平台 |
| **代码仓库** | [Falcons-FZU-MU-SE-GROUP12/SportsBuddy](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy) |
| **复盘基线** | Alpha 冲刺（2026-11-21 ~ 2026-11-28），`v0.1.0`，16 个 Issue（#4–#19），80 条 pytest，178 项 `verify.mjs` |

---

## 一、Alpha 阶段客观复盘总览

在 Alpha 冲刺（作业五）中，Falcons 团队完成了 SportsBuddy 的后端 20 个 REST 接口、零依赖 ES Module 前端核心页面、并发竞态修复与首轮真实后端 UI 端到端测试（`e2e.mjs` 9/9 PASS），交付了可本地一键运行的 `v0.1.0` 版本。

但对照软件工程质量标准与实际联调过程，我们必须直面 Alpha 阶段暴露出来的 **五大典型缺陷（DEF-01 ~ DEF-05）** 与 **四类深层工程协作短板**。本篇复盘不回避问题，逐项给出根因剖析与可落地的 Beta 改进措施。

---

## 二、Alpha 阶段缺陷台账与深度根因分析（DEF-01 ~ DEF-05）

| 缺陷编号 | 严重级别 | 发现环节 | 现象描述 | 根因剖析 | Alpha 结束状态 | Beta 处置与防范 |
|---|---|---|---|---|---|---|
| **DEF-01** | P0 严重 | 11-24 并发探针 `race_probe.py` | 容量为 2 的活动在 12 并发请求下涌入 5–9 人，复现率 5/5（100%） | `services.py` 中“读名额 → 写报名”非原子，SQLite 默认事务延迟加锁导致竞态窗口 | 11-26 已修复（`BEGIN IMMEDIATE` + `FOR UPDATE` + 唯一约束） | 纳入 GitHub Actions CI 每次自动跑 `race_probe.py`，并扩充取消/重报边界用例（B8/B9） |
| **DEF-02** | P2 一般 | 11-24 测试回归 | `ruff check .` 报 2 处 `E501`（行宽 103 > 100），与日志宣称“0 错误”不符 | 缺乏自动化 CI 门禁，人工提交未在本地执行 `ruff check .` | 11-24 已修复（commit `af5f8b0`） | 新增 `.github/workflows/ci.yml` 强制门禁，红灯禁止合并（B8） |
| **DEF-03** | P0 阻断 | 11-28 真实后端 E2E | 前端输入正确账号密码，`POST /auth/login` 返回 200 但页面提示“请先登录” | `api/index.js` 中 `login()`/`register()` 未调用 `tokenStore.set()`；mock 模式不鉴权掩盖了该 Bug | 11-28 已修复并复验 E2E 9/9 PASS | 确立“任何页面必须通过 `?mock=0` 真实后端验收”铁律，新增 `shot_beta.mjs` 自动化留证（B10） |
| **DEF-04** | P2 一般 | 11-28 真实后端 E2E | 2 人满员活动记录考勤后详情变为“3/2 人”，发起人信用分无条件 80→82 | `services.py` 在 `attended_ids` 非空时无条件为发起人新建 `attended` 记录 | 11-28 晚间由后端紧急修复并补回归测试 | Beta 阶段同步补充 `CreditLog` 审计流水与出勤率统计，确保发起人与参与者口径彻底清晰（B2/B4） |
| **DEF-05** | P3 展示 | 11-28 真实后端 E2E | 活动卡片与筛选芯片把项目图标直接输出成英文键名 `badminton`/`basketball`，遮压标题 | 后端 `sports.icon` 存英文键名，前端 `sportIconOf()` 与筛选芯片直接拼接字符串，未做 emoji 映射 | **Alpha 遗留未修** | **Beta Day 1 首要任务（B1）**：全站引入 `SPORT_EMOJI` 与 `sportEmoji()`，并在 `verify.mjs` J 段锁定永不回退 |

---

## 三、超越单个 Bug：四大深层工程短板复盘

### 3.1 Mock 与真实后端的“契约漂移”问题

Alpha 阶段多次出现“mock 自检全绿、一接真实后端就报错”的情况：
1. **认证漂移（DEF-03）**：mock 不校验 `Authorization` 请求头，导致 `tokenStore.set()` 缺失潜伏到 11-28 才被 E2E 发现。
2. **信用分常量漂移**：后端 Issue #15（11-22）将规则改为 `80 / +2 / -2 / -10`，前端 `domain.js` 与 `mock.js` 直到 11-26（Issue #9）才同步，中间 4 天出现“界面弹窗提示扣 5 分、后端实际扣 2 分”的体验割裂；且 SRS V3.1 文档也滞后未更新。
3. **参与者列表结构漂移**：mock 的 `participants` 不含 `cancelled` 状态记录，真实后端包含，导致活动详情页人数统计失真（Issue #8 期间修复）。

### 3.2 时区处理与列表分页的隐性缺陷

1. **naive UTC 时区坑**：Alpha 中期（Issue #7）因 SQLite 存储 naive UTC 时间、前端拼接带 `Z` 参数做字符串比对，导致“今天”筛选整天查不出活动。虽已在前端收敛至 `format.js`，但后端 NLP 时间解析（Beta B5）同样涉及本地时区（东八区 UTC+8）与 UTC 的转换，必须建立统一规范。
2. **分页逻辑隐患**：在 Alpha 复盘排查 `list_activities()` 时发现，当传入 `only_available=True` 时，后端先执行 SQL `offset/limit` 分页，再在内存中过滤已满员/已结束活动，导致单页返回条数不足甚至误判无下一页——该问题已在 Beta 规划中立项修复（B7）。

### 3.3 前后端进度不均衡：Issue #6、#11–#14 联调滞后

回顾 Alpha 冲刺燃起图（63 点任务最终正式关闭 7 个 Issue 共 26 点）：
- 后端验收测试已覆盖全部 16 个 Issue（80 条 pytest 通过）；
- 但前端在 Alpha 后期才集中收口 #5、#7、#8、#9，导致发起活动（#6）、签到（#11）、考勤（#12）、我的局（#13）、评价（#14）及站内提醒（#16）在真实后端下的端到端联调与界面展示证据不完整。
- 核心原因在于前期缺乏**前后端契约冻结时间点**与**任务拆分粒度偏粗**（5 点大任务跨越多天，燃起图出现前慢后快的“曲棍球棒”形态）。

### 3.4 团队分工可见度与协作工程基础设施不足

1. **缺乏 CI 自动化流水线**：`ruff`、`pytest`、`race_probe.py`、`verify.mjs` 全部依赖个人手动运行，导致 DEF-02 规范回归与跨模块破坏无法在提交瞬间被拦截。
2. **启动门槛偏高**：换电脑演示时需要分别开两个终端、手动激活虚拟环境、运行 `seed_demo.py`、指定 `?mock=0`，不利于助教验收与校园用户试用。
3. **团队产出不均与同步延迟**：从 Alpha `WORKLOG.md` 可以看出，核心提交集中在部分高频成员，产品组与部分前端成员的任务交付缺少每日可视化跟踪，Beta 阶段必须以 **13 人每日站会进度表 + 精确到小时的估算与剩余工时** 提升透明度。

---

## 四、Beta 阶段改进措施对照表（Action Items）

针对上述问题，Falcons 制定了 7 条可量化验证的 Beta 改进项，并直接映射到 Beta 任务 B1–B12：

| 改进编号 | 针对的 Alpha 问题 | Beta 具体改进举措 | 验收标准（可量化） | 关联任务 |
|---|---|---|---|---|
| **IMP-01** | DEF-05 英文图标压字 & #6/#11-#14 联调收口 | 全站引入 `sportEmoji()` 映射，所有页面走 `?mock=0` 真后端验证并截图留证 | `verify.mjs` J 段 0 失败；9 张 Beta 真实截图无任何英文 icon 键名 | B1, B10 |
| **IMP-02** | SRS V3.1 与代码信用分口径不一致 & 缺乏流水 | 编写《SRS 信用分口径对齐说明》；后端新增 `CreditLog` 表与 `GET /me/credit-logs`，前端“我的”页面可视化展示 | 规则常量后端/前端/SRS 三方 100% 一致；流水增减与总分严丝合缝 | B2, B4 |
| **IMP-03** | Mock 与真后端漂移 | 保持 `mock.js` 与后端 OpenAPI 同步更新，并由 `verify.mjs` + 真实后端 `e2e.mjs` + `shot_beta.mjs` 双重校验 | `verify.mjs` ≥ 200 项通过 + `e2e.mjs` 9/9 PASS（`tokenFallbackUsed: false`） | B9, B10 |
| **IMP-04** | 缺乏 CI 门禁导致 DEF-02/回归 | 上线 `.github/workflows/ci.yml`，并行执行 `ruff`、`pytest`、`race_probe.py`、`verify.mjs` | GitHub Actions 流水线配置就绪，本地与 CI 检验命令完全一致 | B8 |
| **IMP-05** | 差异化亮点（智能匹配、站内提醒、数据激励）未完全释放 | 升级一句话找局支持中文时间解析 + 高信用/常玩项目加权与可解释推荐；落地首页/管理页站内提醒与个人运动统计 | `GET /match/parse` 支持 9 类中文时间词；`GET /reminders`、`GET /me/stats` 前后端闭环 | B3, B4, B5, B6 |
| **IMP-06** | 列表检索不便 & `only_available` 分页缺陷 | 增加 `GET /activities?q=` 关键词搜索栏，改为先过滤可报名状态再执行 `offset/limit` 分页 | 关键词匹配 4 字段（标题/地点/描述/项目）；分页边界测试全绿 | B7 |
| **IMP-07** | 演示启动步骤繁琐 & 缺乏真实用户声音 | 提供 Windows 一键启动脚本 `start-beta.cmd`；设计 12 题校园用户使用调查问卷与 `analyze_survey.py` 自动化分析脚本 | 双击脚本自动灌库并拉起前后端；问卷流水线可直接输出 SUS 分数与统计图 | B11, B12 |

---

## 五、小结

Alpha 阶段让我们走通了“从 0 到 1”的技术验证，而复盘暴露出的五个缺陷与四类工程短板，恰恰是 Beta 阶段“从能跑通到好用、可靠、可运维”的最佳路标。在接下来的 [Beta 冲刺计划《事事预则立》](./02-事事预则立.md) 中，我们将上述 7 条改进项拆解为 12 个可执行任务与 5 个冲刺节点，逐项闭环验收。
