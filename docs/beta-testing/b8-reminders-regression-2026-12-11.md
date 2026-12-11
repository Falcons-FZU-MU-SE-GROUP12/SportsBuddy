# B8 通知 / 提醒边界回归记录 · 2026-12-11（Beta Day 4）

- **执行人**：张鑫宇（832401324，后端组）
- **关联 Issue**：[`#33 B8 通知中心`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/33) · [`#39 DEF-10 联动校验`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39)
- **被测公网后端**：https://sportmate-backend.fastapicloud.dev（Deployment `b848f88e-79c8-4dde-b77c-fcf639ac4baf`）

---

## 一、本地 B8 专项回归汇总（19/19 全部通过）

在 Day 4 新增 [`src/backend/tests/test_day4_b8_reminders_def10_regression.py`](../../src/backend/tests/test_day4_b8_reminders_def10_regression.py)（3 项），补充验证 DEF-10 拒绝对已结束活动取消报名后的提醒一致性、多账号严格隔离及提前取消再重报的同步恢复：

| 测试文件 | 用例数 | 覆盖范围 | 结果 |
| --- | --- | --- | --- |
| `tests/test_issue16_reminders_acceptance.py` | 3 | Alpha 站内提醒基础验收 | **PASS** |
| `tests/test_issue33_reminders_beta.py` | 3 | 空态、取消/重报、排除过时与已完赛 | **PASS** |
| `tests/test_issue33_b8_notification_centre_polish.py` | 5 | `within_hours`/`limit` 筛选、422 校验、`urgency`/`role`、与 `/me/stats` 对齐 | **PASS** |
| `tests/test_day3_b8_notification_boundaries.py` | 5 | <1 分钟「即将开始」、120m/1440m 阈值、满员保留、取消同步清空、极端合法边界 | **PASS** |
| `tests/test_day4_b8_reminders_def10_regression.py` | 3 | DEF-10 409 拦截后提醒/统计不脏、三账号严格隔离、提前取消再重报恢复 | **PASS** |

- B8 专项合计 **19 passed / 0 failed**；后端全量 `pytest` **178 passed / 0 failed**，`ruff` **0 errors**；前端 `verify.mjs` L 段 10 项（全量 **207 passed**）保持全绿。

---

## 二、公网 `b848f88e` B8 提醒边界实测（2026-12-11）

| 场景 / 请求 | 账号 | 期望 HTTP | 实测 HTTP | 耗时 | 实测核心返回 |
| --- | --- | --- | --- | --- | --- |
| `GET /reminders`（未登录） | 访客 | 401 | **401** | 944.8 ms | 鉴权拦截正常 |
| `GET /reminders?within_hours=0` | `demo_lisi` | 422 | **422** | 2,628.1 ms | 下界越界拦截 |
| `GET /reminders?within_hours=721` | `demo_lisi` | 422 | **422** | 1,494.2 ms | 上界越界拦截 |
| `GET /reminders?limit=0` | `demo_lisi` | 422 | **422** | 940.2 ms | `limit` 下界拦截 |
| `GET /reminders?limit=101` | `demo_lisi` | 422 | **422** | 1,169.0 ms | `limit` 上界拦截 |
| `GET /reminders` + `/me/stats` | `demo_org` | 200 | **200** | 773.7 ms | `count=4` == `stats.upcoming_reminders_count=4`，`roles={'organizer'}`，`urgencies=['today','today','upcoming','upcoming']` |
| `GET /reminders` + `/me/stats` | `demo_lisi` | 200 | **200** | 1,968.0 ms | `count=1` == `stats.upcoming_reminders_count=1`，`roles={'participant'}`，`urgencies=['today']`（历史已结束 `id=1` 被准确排除，且触发 DEF-10 409 后提醒数无变化） |
| `GET /reminders?within_hours=1&limit=1` | `demo_org` | 200 | **200** | 885.7 ms | `count=0` |
| `GET /reminders?within_hours=24&limit=10` | `demo_org` | 200 | **200** | 1,333.9 ms | `count=2` |
| `GET /reminders?within_hours=720&limit=100` | `demo_org` | 200 | **200** | 1,775.4 ms | `count=4` |
