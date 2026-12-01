# Falcons（第 12 组）· Beta 冲刺日志 Day 3（2026-12-05）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 2：冲刺日志（Day 3 / 5） |
| **团队名称** | Falcons（Group 12）— SportsBuddy (`v0.2.0-beta`) |
| **冲刺日期** | 2026-12-05（Beta Sprint 第 3 个记录日） |
| **当日核心目标** | 完成一句话找局中文时间解析（B5）、信用加权匹配与可解释推荐（B6）以及 GitHub Actions CI 门禁（B8）；评审并正式纳入范围变更 B7（+4 pts） |

---

## 2.1 Scrum Report（每日站立会报告）

### 2.1.1 团队 13 名成员进展表

| 学号 | 姓名 | 已完成任务 | 已投入工时 | 预计剩余工时 | 遇到的问题 | 下一步计划任务 |
|---|---|---|---:|---:|---|---|
| 832401112 | 黄志远 | 主持 Day 3 范围评审会，正式批准纳入 **B7（+4 pts）** 并协同完成 CI 流水线配置（B8） | 2.5h | 4.0h | 范围扩大后需把控 Day 4 测试收口时间，避免挤占答辩准备 | Day 4 统筹 B7 验收与全量测试/E2E 回归 |
| 832401325 | 张子乐 | 完成 12 题校园用户使用调查问卷（含 SUS 题项与 CSV 字段规范）定稿 | 2.0h | 2.0h | 需明确区分演示模板行与真实回收样本，防止误统计 | Day 4 准备问卷星投放链接并协助试测搜索功能 |
| 832401321 | 叶一凡 | 审核推荐理由文案（如“高信用发起人 · 常玩项目”）与时间标签可读性 | 1.5h | 3.5h | 多标签同时命中时在 390px 卡片内需允许自然换行 | Day 4 整理 Beta 答辩演示主线与功能截图清单 |
| 832401311 | 林子均 | 优化“我的”页统计卡片在 320px/390px 下的折行表现，协助联调 `GET /me/stats` | 2.0h | 2.5h | 长活动标题在信用流水卡片中需要省略号截断 | Day 4 协助前端组补齐 `verify.mjs` K 段用例 |
| 832401310 | 李震浩 | 完成 `mock.js` 中 `/reminders`、`/me/stats`、`/me/credit-logs` 处理器联调 | 2.0h | 2.0h | 需保证离线模式与真后端返回的 JSON 字段名完全一致 | Day 4 为 `mock.js` 增加 `GET /activities?q=` 关键词过滤 |
| 832401309 | 李昊泽 | 在 `discover.js` 显示 `time_hint`，在 `components.js` 渲染 `organizer_reliable`/`favorite_match`/`explanation`（B6） | 3.5h | 3.5h | 需兼容旧匹配响应中缺失可选新字段的情况 | Day 4 开发活动列表关键词搜索栏（B7）与 `shot_beta.mjs`（B10） |
| 832401307 | 何景浩 | 优化 `app.css` 推荐理由微提示行与标签徽章样式，核验签到与考勤页布局 | 2.0h | 2.5h | 绿色/蓝色/橙色标签在浅灰底上的对比度需满足可读性 | Day 4 协助复测全站 9 个真后端页面视觉细节 |
| 832401323 | 张景天 | 定位 `list_activities(only_available=True)` 分页缺陷并设计先过滤后分页的改造方案 | 2.5h | 3.5h | 需兼顾数据库查询效率与精确分页结果 | Day 4 完成 `GET /activities?q=` 搜索与分页修复（B7） |
| 832401322 | 余成浩 | 复核 `GET /me/stats` 异常边界（0 参与、多项目并列排序）并协助整理测试数据 | 2.0h | 2.5h | 同一活动若既是发起人又是参与者不可重复计数（按活动 ID 去重） | Day 4 配合编写后端统计与边界单元测试（B9） |
| 832401324 | 张新宇 | 联调 `/match` 与 `/match/parse` 传入登录用户 `favorite_sports` 偏好列表（B6） | 2.0h | 3.0h | 未登录游客调用 `/match/parse` 时 `favorite_sports` 需优雅降级为空列表 | Day 4 协助核对 `GET /activities?q=` Swagger 参数文档 |
| 832401320 | 许博寓 | 协同落地中文时间解析后端代码（B5）并上线 `.github/workflows/ci.yml` 双 Job 门禁（B8） | 3.5h | 3.0h | CI 环境使用 Linux Python 3.11 + Node 20，需确保脚本路径跨平台无硬编码 | Day 4 编写 Beta 专项测试套件（B9）与 `start-beta.cmd` |
| 832401302 | 蔡耀华 | 完成 `parse_natural_language()` 9 类中文时间词/四校区同义词解析与 `match_activities()` 信用加权+解释生成（B5/B6） | 3.5h | 2.0h | 严格时间窗返回 0 条结果时需保留自动降级兜底逻辑，避免推荐页空白 | Day 4 补充 NLP 解析与排序权重自动化测试用例（B9） |
| 832401219 | 王少杰 | 在本地模拟 CI 全套命令（`ruff` + `pytest` + `race_probe` + `verify.mjs`），验证门禁有效拦截能力（B8） | 2.5h | 3.5h | 需确保新增测试文件同样严格遵守 `ruff.toml` 100 字符行宽规则 | Day 4 执行全量 110+ pytest、200+ verify、E2E 与 9 张真截图 |

### 2.1.2 代码提交与 Issue 记录

- **核心交付文件**：
  - `src/backend/schemas.py`：`MatchQuery` 新增 `time_hint`，`MatchReason` 新增 `organizer_reliable`、`favorite_match`、`explanation`；
  - `src/backend/services.py` & `routers.py`：完成中文时间词解析与可靠性/偏好加权匹配（完成 **B5**、**B6**）；
  - `src/frontend/frontend/src/pages/discover.js` & `shared/components.js`：解析栏展示 `时间「...」`，推荐卡片渲染高信用发起人/常玩项目标签与中文推荐理由；
  - `.github/workflows/ci.yml`：上线 `backend-check`（`ruff` + `pytest` + `race_probe.py`）与 `frontend-check`（`verify.mjs`）双 Job CI 门禁（完成 **B8**）。
- **关联任务状态**：B5（6 pts）✅ 完成，B6（5 pts）✅ 完成，B8（3 pts）✅ 完成；新增 **B7（4 pts）** 进入 Day 4 开发。

### 2.1.3 测试与其他工作成果

- NLP 实测示例：输入“今晚旗山羽球小白”→ 准确解析为项目 `羽毛球`、地点 `旗山校区`、水平 `beginner`、时间窗 `今晚`（UTC 范围与 `time_hint="今晚"`），推荐卡片展示「高信用发起人 · 项目匹配 · 地点匹配」中文理由。
- CI 全量四项本地复跑全部退出码 `0`，门禁就绪。

### 2.1.4 站立会议照片

> **[待团队补拍]** 请在此处插入 **2026-12-05** 当日真实、非摆拍的站立会议照片（可打码保护隐私，严禁复用其他日期照片，否则当日博客记 0 分）。

---

## 2.2 PM Report（项目经理每日报告）

### 2.2.1 项目总体进度

| 进度指标 | 数值 | 说明 |
|---|---:|---|
| **总计划故事点（Total Scope）** | **52 pts** | 原基线 48 pts + Day 3 正式纳入 B7（+4 pts） |
| **当日累计已完成（Completed）** | **32 pts** | 累计完成 B1–B6、B8（当日 +14 pts），完成率 **61.5%** |
| **当前剩余待办（Remaining）** | **20 pts** | 略超理想线（31.2 pts），具备吸纳 B7 范围变更的充足余力 |

### 2.2.2 燃起图（Burn-up Chart · Day 3）

![Beta Sprint Burn-up Chart Day 3](../charts/burnup-day3.png)

### 2.2.3 项目范围变更

- **正式范围变更：+4 pts（总范围 48 pts → 52 pts）**。
  - **变更项**：新增任务 **B7 — 活动列表关键词搜索（`GET /activities?q=`）与 `only_available=True` 分页缺陷修复**。
  - **变更依据**：Day 2 内部试测反馈仅靠运动芯片找具体场馆/标题耗时较长，且测试组发现 `only_available=True` 在 SQL 分页后再过滤会导致页内条数不足。由于团队在 Day 3 已反超理想线，经 PM 评审后正式纳入，定于 Day 4 收口。

### 2.2.4 最新项目演示截图

- 一句话找局中文时间解析与可解释推荐卡片真后端截图：[02-beta-nlp-match.png](../evidence/shots/02-beta-nlp-match.png)
- 签到页与活动管理考勤页真后端走查截图：[07-beta-checkin-page.png](../evidence/shots/07-beta-checkin-page.png)、[08-beta-attendance-manage.png](../evidence/shots/08-beta-attendance-manage.png)
