# Falcons（第 12 组）· Beta 冲刺日志 Day 1（2026-12-01）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 2：冲刺日志（Day 1 / 5） |
| **团队名称** | Falcons（Group 12）— SportsBuddy (`v0.2.0-beta`) |
| **冲刺日期** | 2026-12-01（Beta Sprint 第 1 个记录日） |
| **当日核心目标** | 清零 Alpha 遗留缺陷 DEF-05（全站项目图标 emoji 映射，B1），完成 SRS V3.1 信用分口径对齐与 `CreditLog` 审计模型落地（B2） |

---

## 2.1 Scrum Report（每日站立会报告）

### 2.1.1 团队 13 名成员进展表

| 学号 | 姓名 | 已完成任务 | 已投入工时 | 预计剩余工时 | 遇到的问题 | 下一步计划任务 |
|---|---|---|---:|---:|---|---|
| 832401112 | 黄志远 | 主持 Beta 启动会，冻结 B1–B12 基线看板（48 pts）与分工排期 | 2.5h | 8.5h | 期末周各成员课程时间分散，需统一异步站会提交窗口 | 跟进 Day 2 前后端提醒与统计接口联调 |
| 832401325 | 张子乐 | 核对 SRS V3.1 与后端 `config.py` 信用分差异，协助定稿《SRS 信用分口径对齐说明》 | 2.0h | 6.0h | 历史原型与代码存在 100/-5/-15 与 80/-2/-10 两套文案 | 梳理个人运动统计面板指标口径与用户问卷初稿 |
| 832401321 | 叶一凡 | 走查前端全部 11 个页面的文案与信用分规则提示一致性 | 1.5h | 6.5h | 部分提示语散落在 `activity.js` 与 `me.js` 需逐一核对 | 验收 Day 2 站内提醒卡片交互文案 |
| 832401311 | 林子均 | 排查 `me.js` 图标渲染并接入 `sportEmoji()`，设计“我的”页统计卡片结构 | 2.5h | 8.0h | 需兼顾 390px 与 320px 窄屏下的运动分布条排版 | Day 2 完成 `GET /me/stats` 与信用分变动卡片联调 |
| 832401310 | 李震浩 | 完成 `discover.js` 顶部提醒区域静态布局与样式草稿 | 2.0h | 7.0h | 提醒卡片为空时不能占据多余留白 | Day 2 接入 `GET /reminders` 真接口与详情/签到快捷入口 |
| 832401309 | 李昊泽 | 在 `store.js` 新增 `SPORT_EMOJI` 与 `sportEmoji()`，全站替换 `activities.js`/`discover.js`/`components.js` 图标（B1 完成） | 3.5h | 9.5h | 需确保筛选芯片与活动卡片在真后端与 mock 下行为一致 | 协助扩展 `api/index.js` 与 `mock.js` 的 Beta 新接口 |
| 832401307 | 何景浩 | 修复 `activity-new.js` 运动项目下拉与卡片图标显示，排查 #6/#11-#14 真后端联调细节 | 2.0h | 7.0h | 发起活动页时间输入框默认值需兼容移动端浏览器 | Day 2 完成 `manage.js` 顶部站内提醒条开发 |
| 832401323 | 张景天 | 在 `models.py` 新增 `CreditLog` ORM 模型，在 `services.py` 注册/签到/取消/爽约处埋点 `_record_credit_log()`（B2） | 3.5h | 8.5h | 100 分/0 分边界截断时需记录 `after - before` 真实差值而非理论值 | 升级 `seed_demo.py` 补充历史完结活动与初始信用流水 |
| 832401322 | 余成浩 | 设计 `SportStatItem` 与 `UserStatsOut` 数据聚合逻辑与 SQL 统计方案 | 2.0h | 7.5h | `completed_count` 与 `joined_count` 去重口径需与 Alpha 保持一致 | Day 2 实现 `get_user_stats()` 与项目分布统计 |
| 832401324 | 张新宇 | 在 `schemas.py` 新增 `CreditLogOut` Schema，在 `routers.py` 挂载 `GET /me/credit-logs`（B2） | 2.5h | 7.0h | `limit` 查询参数需做 `1..200` 边界校验 | Day 2 挂载 `GET /me/stats` 并同步更新根路由 `/` 清单 |
| 832401320 | 许博寓 | 将 `APP_VERSION` 升级至 `0.2.0-beta`，定稿 `docs/SRS-信用分口径对齐说明.md` 与 `CreditLog` 契约 | 3.5h | 9.5h | 需保证新增 `credit_logs` 表不破坏 Alpha 既有 80 条内存库测试 | Day 2 设计中文时间词 NLP 解析方案，筹备 GitHub Actions CI |
| 832401302 | 蔡耀华 | 复核 `recalculate_reliability()` 截断逻辑，整理福州大学四校区与运动项目同义词表 | 2.0h | 8.5h | 中文口语时间词（如“明晚”“周末下午”）跨天边界需明确 UTC+8 转换 | Day 2 编写 NLP 时间解析原型与信用加权评分权重方案 |
| 832401219 | 王少杰 | 梳理 Beta 回归测试矩阵，核验 DEF-05 修复前后真实后端卡片渲染对比 | 2.0h | 8.5h | 需把 DEF-05 图标检查固化为 `verify.mjs` 自动化断言防回退 | Day 2 编写 `CreditLog` 与 `GET /me/stats` 测试用例清单 |

### 2.1.2 代码提交与 Issue 记录

- **工作分支**：`feat/beta-sprint-deliverables`（基于 Alpha 稳定基线切出）
- **核心代码与文档变更**：
  - `src/backend/config.py`：`APP_VERSION` 更新为 `0.2.0-beta`；
  - `src/backend/models.py`、`schemas.py`、`services.py`、`routers.py`：落地 `CreditLog` 表与 `GET /me/credit-logs`（完成 **B2**）；
  - `src/frontend/frontend/src/store.js`、`shared/components.js`、`pages/activities.js`、`pages/discover.js`、`pages/activity-new.js`、`pages/me.js`：全站统一 `sportEmoji()` 彻底关闭 Alpha 遗留缺陷 **DEF-05**（完成 **B1**）；
  - `docs/SRS-信用分口径对齐说明.md`：正式归档 SRS V3.1 与代码信用分规则对齐表。
- **关联任务状态**：B1（4 pts）✅ 完成，B2（5 pts）✅ 完成；B3/B4 启动开发中。

### 2.1.3 测试与其他工作成果

- 后端回归：Alpha 既有 80 条 `pytest` 用例在新增 `CreditLog` 逻辑后继续 100% 通过，`ruff check .` 保持 0 错误。
- 前端自检：`verify.mjs` 既有 178 项全部通过，已开始编写 J 段 DEF-05 图标映射锁定断言。
- 文档产出：完成 Beta 博文 01（Alpha 问题总结）、02（事事预则立）、03（团队代码规范）初稿与 SRS 对齐说明。

### 2.1.4 站立会议照片

> **[待团队补拍]** 请在此处插入 **2026-12-01** 当日真实、非摆拍的站立会议照片（可打码保护隐私，严禁复用其他日期照片，否则当日博客记 0 分）。

---

## 2.2 PM Report（项目经理每日报告）

### 2.2.1 项目总体进度

| 进度指标 | 数值 | 说明 |
|---|---:|---|
| **总计划故事点（Total Scope）** | **48 pts** | Beta 初始规划 11 项任务（B1–B6、B8–B12） |
| **当日累计已完成（Completed）** | **9 pts** | B1（4 pts）+ B2（5 pts），完成率 **18.8%** |
| **当前剩余待办（Remaining）** | **39 pts** | 距理想线（9.6 pts）仅差 0.6 pts，节奏健康 |

### 2.2.2 燃起图（Burn-up Chart · Day 1）

![Beta Sprint Burn-up Chart Day 1](../charts/burnup-day1.png)

### 2.2.3 项目范围变更

- **无范围变更（0 pts）**。全队严格按照初始 48 pts 计划推进，优先清零 Alpha 遗留视觉缺陷与信用分口径偏差。

### 2.2.4 最新项目演示截图

- DEF-05 修复后，真后端活动表单与首页项目图标均已正确渲染为标准 emoji（羽毛球 🏸 / 篮球 🏀 / 跑步 🏃 等），不再出现英文键名压字问题：
  - 发起活动页真后端运行截图：[04-beta-activity-new.png](../evidence/shots/04-beta-activity-new.png)
  - 后端 OpenAPI Swagger 接口文档（含新增 `/me/credit-logs`）：[09-beta-swagger-docs.png](../evidence/shots/09-beta-swagger-docs.png)
