# Falcons（第 12 组）· Beta 冲刺日志 Day 2（2026-12-03）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 2：冲刺日志（Day 2 / 5） |
| **团队名称** | Falcons（Group 12）— SportsBuddy (`v0.2.0-beta`) |
| **冲刺日期** | 2026-12-03（Beta Sprint 第 2 个记录日） |
| **当日核心目标** | 落地站内提醒前端体验（B3），交付个人运动统计接口 `GET /me/stats` 与“我的”页面统计/信用流水双面板（B4） |

---

## 2.1 Scrum Report（每日站立会报告）

### 2.1.1 团队 13 名成员进展表

| 学号 | 姓名 | 已完成任务 | 已投入工时 | 预计剩余工时 | 遇到的问题 | 下一步计划任务 |
|---|---|---|---:|---:|---|---|
| 832401112 | 黄志远 | 主持 Day 2 站会，核查 B3/B4 联调契约并同步燃起图进度 | 2.0h | 6.5h | 需关注内部试测中关于活动列表检索不便的反馈 | Day 3 组织范围评审，协调 NLP 与 CI 落地 |
| 832401325 | 张子乐 | 完成个人统计面板口径核对，起草 12 题校园用户使用调查问卷 | 2.0h | 4.0h | 问卷题目需控制在 3 分钟内完成以保证校园回收率 | Day 3 结合 SUS 量表细化问卷选项与字段映射 |
| 832401321 | 叶一凡 | 走查提醒卡片倒计时文案与信用分流水正负号颜色规范 | 1.5h | 5.0h | 提醒列表超过 3 条时首页首屏过长，建议截断为最多展示 3 条 | 协助产品组准备问卷星导入版本与演示脚本 |
| 832401311 | 林子均 | 在 `me.js` 完成「📊 我的运动统计」与「📜 信用分变动记录」双卡片开发并接通真后端（B4） | 3.5h | 4.5h | `sport_breakdown` 为空时需提供友好空态而非空白卡片 | Day 3 复核 320px/390px 窄屏样式并支持测试组验收 |
| 832401310 | 李震浩 | 在 `discover.js` 接入 `api.getReminders()`，实现“⏰ 即将开始 · 站内提醒”卡片与详情/签到跳转（B3） | 3.0h | 4.0h | 未登录态访问首页时不能触发 401 报错，改为仅登录态请求并静默容错 | Day 3 补齐 `mock.js` 中 `/reminders`、`/me/stats`、`/me/credit-logs` 离线分支 |
| 832401309 | 李昊泽 | 在 `api/index.js` 封装 `getReminders()`、`getMyCreditLogs()`、`getMyStats()` 并联调 | 2.5h | 7.0h | 试测时发现活动多了之后仅靠筛选芯片找特定场馆不方便，建议增加关键词搜索 | Day 3 接入匹配解释标签与推荐理由展示（B6） |
| 832401307 | 何景浩 | 在 `manage.js` 顶部接入站内提醒横幅（B3），微调 `app.css` 提醒与流水卡片样式 | 2.5h | 4.5h | 提醒卡片与下方“我发起的/我报名的”标签切换需保持视觉层次清晰 | Day 3 配合核查签到页与考勤管理页真后端样式 |
| 832401323 | 张景天 | 升级 `seed_demo.py` 为演示账号补齐 `favorite_sports`、初始流水与 1 场历史完结活动（保持幂等） | 2.5h | 6.0h | 幂等重跑时需判断历史活动是否已存在，避免重复叠加信用分 | Day 3 排查 `list_activities(only_available=True)` 分页缺条隐患 |
| 832401322 | 余成浩 | 在 `services.py` 实现 `get_user_stats()`（含出勤率、历史场次与 `sport_breakdown` 降序聚合）（B4） | 3.0h | 4.5h | 新用户 `completed + no_show == 0` 时出勤率除零边界处理为 `100.0%` | Day 3 协同测试组编写统计接口边界用例 |
| 832401324 | 张新宇 | 在 `routers.py` 挂载 `GET /me/stats` 并同步更新 `main.py` 根路由接口清单（B4） | 2.0h | 5.0h | 需保持与 Swagger 标签 `["认证"]` 分组一致 | Day 3 校验 OpenAPI 文档完整性与字段示例 |
| 832401320 | 许博寓 | 完成中文时间词 NLP 解析接口契约设计与 GitHub Actions CI 工作流草案 | 3.0h | 6.5h | 东八区“今晚/明天”转为 UTC 时间窗口需避开跨日偏差 | Day 3 落地 NLP 解析代码、CI 流水线（B5/B8） |
| 832401302 | 蔡耀华 | 完成 9 类中文时间表达正则规则与可靠性加权公式设计（`WEIGHT_RELIABILITY = 10.0`） | 3.0h | 5.5h | 无时间词句子不能误填 `available_from`，需保证 Alpha 旧用例零回归 | Day 3 实现 `parse_natural_language()` 与 `match_activities()` 升级（B5/B6） |
| 832401219 | 王少杰 | 在真实后端下走查站内提醒与“我的”页统计/信用流水，编写 Beta 测试用例草案 | 2.5h | 6.0h | 发现活动列表 `only_available=True` 在满员活动较多时分页条数偏少 | Day 3 在站会提出分页缺陷与关键词搜索需求，推进测试自动化 |

### 2.1.2 代码提交与 Issue 记录

- **核心交付文件**：
  - 后端：`src/backend/schemas.py`（`SportStatItem`/`UserStatsOut`）、`src/backend/services.py`（`get_user_stats`）、`src/backend/routers.py`（`GET /me/stats`）、`src/backend/main.py`、`src/backend/seed_demo.py`；
  - 前端：`src/frontend/frontend/src/api/index.js`、`src/api/mock.js`、`pages/discover.js`、`pages/manage.js`、`pages/me.js`、`assets/css/app.css`。
- **关联任务状态**：B3（4 pts）✅ 完成，B4（5 pts）✅ 完成；B5/B6/B8 进入主力开发。

### 2.1.3 测试与其他工作成果

- `seed_demo.py` 连续执行两次验证严格幂等：3 个演示账号、历史完结活动与信用流水记录数均不翻倍。
- 真后端 `?mock=0` 下登录 `demo_lisi`，首页顶部正确展示即将开始活动倒计时提醒，“我的”页面完整展示出勤率、项目分布与信用分 `+2` / `0` 变动流水。
- **内部试测发现两项可快速提升体验的改进点**：① 活动列表缺少关键词搜索框；② `only_available=True` 先分页后过滤存在缺条隐患。已提报项目经理纳入 Day 3 范围变更评审。

### 2.1.4 站立会议照片

> **[待团队补拍]** 请在此处插入 **2026-12-03** 当日真实、非摆拍的站立会议照片（可打码保护隐私，严禁复用其他日期照片，否则当日博客记 0 分）。

---

## 2.2 PM Report（项目经理每日报告）

### 2.2.1 项目总体进度

| 进度指标 | 数值 | 说明 |
|---|---:|---|
| **总计划故事点（Total Scope）** | **48 pts** | 维持初始基线 48 pts（B7 需求将在 Day 3 评审决定） |
| **当日累计已完成（Completed）** | **18 pts** | Day 1 (9 pts) + B3 (4 pts) + B4 (5 pts)，完成率 **37.5%** |
| **当前剩余待办（Remaining）** | **30 pts** | 贴近理想线（19.2 pts），团队交付节奏稳定 |

### 2.2.2 燃起图（Burn-up Chart · Day 2）

![Beta Sprint Burn-up Chart Day 2](../charts/burnup-day2.png)

### 2.2.3 项目范围变更

- **当日未正式变更（0 pts）**；记录候选项 B7（活动列表关键词搜索 + `only_available` 分页缺陷修复，预估 4 pts），将于 Day 3 站会评估团队余力后决定是否正式纳入。

### 2.2.4 最新项目演示截图

- 首页站内提醒卡片真后端效果：[01-beta-discover-reminders.png](../evidence/shots/01-beta-discover-reminders.png)
- “我的”页面运动统计与信用分变动流水真后端效果：[05-beta-me-stats-credit.png](../evidence/shots/05-beta-me-stats-credit.png)
- “我的局/管理”页面顶部提醒条真后端效果：[06-beta-manage-reminders.png](../evidence/shots/06-beta-manage-reminders.png)
