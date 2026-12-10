# Beta Day 3（2026-12-10）分人提交与分工对应说明

> 用于 Beta 冲刺日志 3（12/11 发布）与答辩前成员贡献核对，逐人列明 Day 3 所属任务、精确 Commit、涉及文件与实测验证结果。

## 一、逐人交付与 Commit 对照

| 成员（学号） | Day 3 分工任务 | Commit | 涉及文件 | 验证结果 |
| --- | --- | --- | --- | --- |
| **张竞天**（`832401323`） | 最终回归 151；公网预热；修接口问题 | `2693e5f` | `src/backend/services.py`、`src/backend/tests/test_day3_activities_status_filter.py`、`src/backend/tools/warmup_public.py`、`docs/beta-testing/day3-regression-and-warmup-2026-12-10.md` | 基线 151/151 + `race_probe` exit 0；修复 `GET /activities?status=` 状态刷新滞后并加 3 项回归；公网两轮预热 8/8 HTTP 200 |
| **于承昊**（`832401322`） | B7 降级稳定性复测 | `cde0c3b` | `src/backend/tests/test_day3_b7_fallback_stability.py`、`docs/beta-testing/b7-fallback-stability-2026-12-10.md` | 新增 5 项进阶异常/幻觉清洗/连续 10 次幂等测试全部通过；公网连续 10 轮 `/match/parse` 100% HTTP 200（均值 847.6 ms） |
| **张鑫宇**（`832401324`） | B8 通知最终用例与边界回归 | `e42fb34` | `src/backend/tests/test_day3_b8_notification_boundaries.py`、`docs/beta-testing/b8-notification-boundary-2026-12-10.md` | 新增 5 项边界测试（<1m/120m/1440m 阈值、满员保留、取消清空 `/me/stats`、极端合法参数）；公网 10 项 401/422/200 边界全过 |
| **许博寓**（`832401320`） | 部署最新 `main`；公网双端冒烟 | 本提交（Day 3 部署与冒烟） | `docs/beta-testing/public-smoke-2026-12-10.md`、`docs/beta-day3-commits-2026-12-10.md`、`README.md`、`src/backend/README.md`、`docs/beta-testing/defect-log.md`、`WORKLOG.md` | 最新后端部署至 FastAPI Cloud（Deployment `ad99b340`，`success`）；GitHub Pages 6/6 静态资源 + 公网后端全链路只读冒烟 200；全量 `pytest` **164 passed**、`verify` **207 passed**、`ruff` **0 errors** |

---

## 二、Day 3 个人进展表（可直接粘贴进 12/11 冲刺日志）

| 学号/姓名 | 完成任务 | 花费时间 | 预计剩余时间 | 问题/困难 | 下一步任务 |
| --- | --- | --- | --- | --- | --- |
| 832401323 / 张竞天 | 完成 Day 2 基线 151 项全量回归与 `race_probe.py` 并发探针验证；排查并修复 `GET /activities?status=...` 未先刷新过期状态再筛选分页的接口缺陷（新增 3 项回归用例）；编写答辩前公网预热脚本 `src/backend/tools/warmup_public.py` 并实测两轮 8/8 端点 200 OK，归档 `docs/beta-testing/day3-regression-and-warmup-2026-12-10.md`（commit `2693e5f`） | 2.0h | 0h | 数据库持久化活动在时间自然流逝后未主动刷新 `status`，若先 SQL 过滤会导致 `?status=open` 混入已结束活动，已统一在过滤与分页前调用 `refresh_activity_status()` | 答辩前 3 分钟运行 `warmup_public.py` 保障公网热态 |
| 832401322 / 于承昊 | 完成 B7（`#32`）降级稳定性深度复测：新增 5 项自动化测试 `test_day3_b7_fallback_stability.py`（覆盖非 dict JSON 数组、缺失 `choices`、LLM 幻觉字段白名单清洗、`URLError` 拒绝连接、连续 10 次 GET/POST 幂等一致性），并在公网 `ad99b340` 连续执行 10 轮 `/match/parse` 实测（10/10 HTTP 200，均值 847.6 ms），归档 `docs/beta-testing/b7-fallback-stability-2026-12-10.md`（commit `cde0c3b`） | 1.5h | 0h | 上游大模型网关可能返回 HTTP 200 错误 JSON 或越界幻觉字段，已通过结构异常捕获与项目/校区/水平白名单校验确保 100% 安全降级 | 配合最终答辩演示一句话找局与降级草稿 |
| 832401324 / 张鑫宇 | 完成 B8（`#33`）通知中心最终边界回归：新增 5 项边界用例 `test_day3_b8_notification_boundaries.py`（覆盖不足 1 分钟「即将开始」、120m/1440m 紧急度临界分段、满员活动保留提醒、取消活动即刻清空 `/reminders` 与 `/me/stats`、`within_hours=1/720` 与 `limit=1/100` 极端合法值），并在公网复核 10 项 401/422/200 边界场景，归档 `docs/beta-testing/b8-notification-boundary-2026-12-10.md`（commit `e42fb34`） | 1.5h | 0h | 通知中心提醒条数与 `/me/stats` 计数在活动取消和满员状态切换时需保持强一致，已通过自动化与线上双账号实测验证完全同步 | 配合最终答辩展示通知中心与角色差异化跳转 |
| 832401320 / 许博寓 | 将最新 `main`（含 Day 3 状态筛选修复与 164 项测试基线）部署至 FastAPI Cloud（Deployment `ad99b340`，`status=success`）；执行 2026-12-10 公网双端（GitHub Pages 6/6 静态资源含 `notifications.js` + FastAPI Cloud 全链路只读接口与 `?status=open`/`finished`）冒烟并归档 `docs/beta-testing/public-smoke-2026-12-10.md`；同步 `README.md`、`src/backend/README.md`、`defect-log.md` 测试数（后端 164 / 前端 207 / `ruff` 0）与 Day 3 日志 | 2.0h | 0h | 公网演示需避免写脏生产数据库，全程采用只读请求核验双端并通过 `--app-id` 非交互热更新部署 | 协助答辩现场公网巡检与应急兜底 |
