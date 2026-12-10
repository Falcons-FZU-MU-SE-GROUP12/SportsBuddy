# B8 通知中心最终用例与边界回归记录 · 2026-12-10（Beta Day 3）

- **执行人**：张鑫宇（832401324，后端组）
- **关联 Issue**：[`#33 [Beta][FE/BE] Notification centre polish`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/33)
- **被测公网后端**：https://sportmate-backend.fastapicloud.dev（Deployment `ad99b340-ed94-4ec3-a720-fef0f290ae8a`）

---

## 一、Day 3 新增 B8 最终边界回归用例（5 项）

新增 [`src/backend/tests/test_day3_b8_notification_boundaries.py`](../../src/backend/tests/test_day3_b8_notification_boundaries.py)，补齐通知中心上线前最后 5 组关键边界与状态联动校验：

| 用例名 | 覆盖边界 | 实测结论 |
| --- | --- | --- |
| `test_b8_imminent_under_one_minute_uses_starting_soon_copy` | 距开赛不足 60 秒（45s） | **PASS** — `starts_in_minutes=0`、`urgency="imminent"`、文案含「即将开始」 |
| `test_b8_urgency_tier_exact_thresholds` | 118m / 125m / 23h50m / 25h 阶梯边界 | **PASS** — 精准分段 `imminent` / `today` / `today` / `upcoming` 且按开赛时间升序 |
| `test_b8_full_upcoming_activity_stays_in_reminders_for_both_roles` | 满员（`status="full"`）即将开始活动 | **PASS** — 发起人（`organizer`）与已报名者（`participant`）均保留提醒 |
| `test_b8_cancelled_activity_immediately_clears_reminders_and_stats` | 活动取消后提醒与统计同步 | **PASS** — 双方 `/reminders` 即刻清空且 `/me/stats.upcoming_reminders_count == 0` |
| `test_b8_within_hours_and_limit_exact_extremes_and_multi_role_ordering` | 合法上下界 `within_hours=1/720`、`limit=1/100` 与混合角色排序 | **PASS** — 极端合法参数均返回 200 且筛选、角色归属与排序完全准确 |

- 汇总 B8 后端测试：Day 1 回归（3 项）+ Day 2 接口增强（5 项）+ 负向用例（2 项）+ Day 3 最终边界（5 项）= **15 项 B8 专项测试全部通过**；后端全量 `pytest` **164 passed / 0 failed**，前端 `verify.mjs` L 段 10 项（全量 **207 passed**）持续全绿。

---

## 二、公网 B8 边界实测记录（2026-12-10 · Deployment `ad99b340`）

| 场景 / 请求 | 账号 | 期望 HTTP | 实测 HTTP | 耗时 | 实测核心返回 |
| --- | --- | --- | --- | --- | --- |
| `GET /reminders`（未登录） | 访客 | 401 | **401** | 940.5 ms | 鉴权拦截生效 |
| `GET /reminders?within_hours=0` | `demo_lisi` | 422 | **422** | 720.3 ms | 下界越界拦截 |
| `GET /reminders?within_hours=721` | `demo_lisi` | 422 | **422** | 1,066.5 ms | 上界越界拦截 |
| `GET /reminders?limit=0` | `demo_lisi` | 422 | **422** | 1,055.4 ms | `limit` 下界拦截 |
| `GET /reminders?limit=101` | `demo_lisi` | 422 | **422** | 1,104.2 ms | `limit` 上界拦截 |
| `GET /reminders` + `/me/stats` | `demo_org` | 200 | **200** | 717.1 ms | `count=4` 与 `stats.upcoming_reminders_count=4` 严格一致；`roles={'organizer'}`，`urgencies=['today','today','upcoming','upcoming']` |
| `GET /reminders` + `/me/stats` | `demo_lisi` | 200 | **200** | 712.9 ms | `count=1` 与 `stats.upcoming_reminders_count=1` 严格一致；`roles={'participant'}`，`urgencies=['today']`（历史完赛已排除） |
| `GET /reminders?within_hours=1&limit=1` | `demo_org` | 200 | **200** | 706.0 ms | `count=0`（最近演示活动距今约 4 小时） |
| `GET /reminders?within_hours=24&limit=10` | `demo_org` | 200 | **200** | 720.3 ms | `count=2`（筛选 24h 内 2 场） |
| `GET /reminders?within_hours=720&limit=100` | `demo_org` | 200 | **200** | 740.7 ms | `count=4`（合法最大值全量返回） |
