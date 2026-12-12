# Beta Day 5（2026-12-12）B8 通知 / 提醒最终回归记录

- **执行人**：张鑫宇（832401324，后端组）
- **关联 Issue**：[`#33 [Beta][FE/BE] Notification centre polish`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/33)
- **被测版本与线上部署**：`main@95b5fdf` / FastAPI Cloud Deployment **`1a7a8b46-9429-48f3-a204-09e8ec0200f8`**

---

## 一、本地 B8 最终回归汇总（后端 19/19 + 前端 L 段 10/10）

| 测试套件 | 用例数 | 覆盖范围 | 实测结果 |
| --- | --- | --- | --- |
| `src/backend/tests/test_issue16_reminders_acceptance.py` | 3 | Alpha 站内提醒基础验收 | **3 passed** |
| `src/backend/tests/test_issue33_reminders_beta.py` | 3 | 新账号空态、取消/重报、排除过时与已完赛 | **3 passed** |
| `src/backend/tests/test_issue33_b8_notification_centre_polish.py` | 5 | `within_hours`/`limit` 过滤、422 越界、`urgency`/`role`、提前签到保留、与 `/me/stats` 同步 | **5 passed** |
| `src/backend/tests/test_day3_b8_notification_boundaries.py` | 5 | <1 分钟「即将开始」、120m/1440m 阈值、满员保留、取消清空、极端合法边界 | **5 passed** |
| `src/backend/tests/test_day4_b8_reminders_def10_regression.py` | 3 | DEF-10 409 拦截不脏提醒/统计、三账号严格隔离、提前取消再重报恢复 | **3 passed** |
| `src/frontend/tools/verify.mjs`（L 段） | 10 | 401/mock 结构、前端防御过滤、角色跳转、铃铛红点、空态与 500 归零兜底 | **10 passed** |

- 后端 B8 专项合计 **19 passed / 0 failed**（5.34s），叠加 `test_beta_negative_2026_12_09.py` 2 项 B8 负向用例共 **21/21** 全部通过；全仓后端 `pytest` **181 passed**、前端 `verify.mjs` **217 passed**、`ruff` **0 errors**。

---

## 二、公网终版 `1a7a8b46` B8 最终实测（2026-12-12）

| 场景 / 请求 | 账号 | 期望 HTTP | 实测 HTTP | 耗时 | 实测核心返回 |
| --- | --- | --- | --- | --- | --- |
| GitHub Pages `src/pages/notifications.js` | 访客 | 200 | **200** | 928.1 ms | 6,010 B，前端通知中心在线服务 |
| `GET /reminders`（未登录） | 访客 | 401 | **401** | 811.9 ms | 鉴权拦截生效 |
| `GET /reminders?within_hours=0` | `demo_lisi` | 422 | **422** | 698.0 ms | 下界越界拦截 |
| `GET /reminders?within_hours=721` | `demo_lisi` | 422 | **422** | 902.8 ms | 上界越界拦截 |
| `GET /reminders?limit=0` | `demo_lisi` | 422 | **422** | 906.1 ms | `limit` 下界拦截 |
| `GET /reminders?limit=101` | `demo_lisi` | 422 | **422** | 944.5 ms | `limit` 上界拦截 |
| `GET /reminders` + `/me/stats` | `demo_org` | 200 | **200** | 897.6 ms | `count=4` == `stats.upcoming_reminders_count=4`，`roles={'organizer'}`，`urgencies=['today','today','upcoming','upcoming']` |
| `GET /reminders` + `/me/stats` | `demo_lisi` | 200 | **200** | 734.4 ms | `count=1` == `stats.upcoming_reminders_count=1`，`roles={'participant'}`，`urgencies=['today']`（历史完赛已排除） |
| `GET /reminders?within_hours=1&limit=1` | `demo_org` | 200 | **200** | 724.0 ms | `count=0` |
| `GET /reminders?within_hours=24&limit=10` | `demo_org` | 200 | **200** | 979.6 ms | `count=2` |
| `GET /reminders?within_hours=720&limit=100` | `demo_org` | 200 | **200** | 710.6 ms | `count=4` |

- **最终结论**：B8 通知中心前后端在终版 `main@95b5fdf` 及线上实例 `1a7a8b46` 下 **0 缺陷、0 回归**，满足 Beta 发布与答辩演示标准。
