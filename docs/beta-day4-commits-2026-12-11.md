# Beta Day 4（2026-12-11）后端 4 人分人提交与分工对应说明

> 用于 Beta 冲刺收尾日志与成员贡献核对，逐人列明 Day 4 所属任务、精确 Commit、涉及文件与实测结果（不含前端组、产品组、算法组与测试组关单任务）。

## 一、逐人交付与 Commit 对照

| 成员（学号） | Day 4 分工任务 | 关联 Issue | Commit | 涉及文件 | 验证结果 |
| --- | --- | --- | --- | --- | --- |
| **于承昊**（`832401322`） | DEF-10 后端：`leave_activity` 状态校验 + 不扣分；加 4 类测试 | `#39` | `71eee4e` | `src/backend/services.py`、`src/backend/tests/test_issue39_def10_leave_guard.py` | 6/6 DEF-10 回归用例全过（覆盖 `finished`/考勤完赛/`cancelled`/`ongoing`/开赛临界/正常取消）；`ruff` 0 错误 |
| **张竞天**（`832401323`） | 后端回归 169+；`warmup_public.py` 预热；确认部署 | `#39` | `45af0c5` | `docs/beta-testing/day4-regression-and-warmup-2026-12-11.md` | 全量 `pytest` **178 passed**、`race_probe.py` exit 0、`verify.mjs` 207 passed；两轮 8/8 公网预热 200；确认 `b848f88e` 线上 409 生效 |
| **张鑫宇**（`832401324`） | B8 通知 / 提醒边界回归 | `#33` / `#39` | `9a5ffc4` | `src/backend/tests/test_day4_b8_reminders_def10_regression.py`、`docs/beta-testing/b8-reminders-regression-2026-12-11.md` | 新增 3 项（DEF-10 409 联动、三账号隔离、取消重报恢复），B8 专项 **19/19** 全过；公网 `b848f88e` 10 项 401/422/200 边界全过 |
| **许博寓**（`832401320`） | 部署修复版 `main`；公网双端冒烟；文档计数同步 | `#39` | 本提交（Day 4 部署与计数同步） | `docs/beta-testing/public-smoke-2026-12-11.md`、`docs/beta-day4-commits-2026-12-11.md`、`README.md`、`src/backend/README.md`、`docs/beta-testing/defect-log.md`、`WORKLOG.md` | 部署 FastAPI Cloud Deployment **`b848f88e`**（`success`）；GitHub Pages 6/6 + 公网全链路 + 线上 `DELETE /activities/1/join` 409 验证通过；文档统一同步为 178 / 207 |

---

## 二、Day 4 个人进展表（可直接粘贴进冲刺日志）

| 学号/姓名 | 完成任务 | 花费时间 | 预计剩余时间 | 问题/困难 | 下一步任务 |
| --- | --- | --- | --- | --- | --- |
| 832401322 / 于承昊 | 修复 DEF-10（`#39`）后端缺陷：在 `src/backend/services.py` 的 `leave_activity()` 入口先调用 `refresh_activity_status()`，对 `cancelled`、`finished`、`ongoing` 及 `now >= start_time` 统一抛出 HTTP 409 且不扣信用分、不写流水、不删名单，并限定 `within_window` 仅在开赛前生效；新增 6 项回归测试 `test_issue39_def10_leave_guard.py`（覆盖 4 类阻断场景 + 临界点 + 正常取消回归），`ruff` 0 错误（commit `71eee4e`） | 2.0h | 0h | 原 `within_window = utcnow() > start_time - 2h` 对已开始/已结束活动恒为真且缺少状态前置校验，先刷新时间状态并在开赛前拦截后彻底消除误扣分 | 配合前端与测试组王少杰复验关闭 `#39` |
| 832401323 / 张竞天 | 完成后端全量回归（169+ → **178 passed / 0 failed**、`ruff` 0 错误、`race_probe.py` exit 0、前端 `verify.mjs` 207 passed）；执行 `warmup_public.py --rounds 2` 完成两轮 8/8 公网预热；确认 FastAPI Cloud 修复版 Deployment `b848f88e` 已上线且 `DELETE /activities/1/join` 实测返回 409（信用分 `82→82`、参与人数 `1→1`），归档 `docs/beta-testing/day4-regression-and-warmup-2026-12-11.md`（commit `45af0c5`） | 1.5h | 0h | 需在不写脏公网演示库的前提下验证 DEF-10 线上生效，利用已完赛种子活动 `id=1` 验证 409 拦截并核对信用分/流水/人数三项不变量 | 配合测试组最终回归与答辩前公网预热 |
| 832401324 / 张鑫宇 | 完成 B8（`#33`）通知 / 提醒边界回归：新增 3 项回归用例 `test_day4_b8_reminders_def10_regression.py`（覆盖 DEF-10 409 拦截后提醒与 `/me/stats` 一致性、三账号跨用户严格隔离、提前取消再重报恢复），B8 专项 **19/19** 全过；在公网 `b848f88e` 实测 10 项 401/422/200 边界（含 `demo_org` 4 条、`demo_lisi` 1 条与 `/me/stats` 严格一致），归档 `docs/beta-testing/b8-reminders-regression-2026-12-11.md`（commit `9a5ffc4`） | 1.5h | 0h | 需确认 DEF-10 新增 409 拦截不会破坏已结束活动的提醒过滤及 `/me/stats` 统计计数，已通过自动化与线上双账号复测确认零回归 | 协助答辩演示通知中心接口与边界校验 |
| 832401320 / 许博寓 | 将 DEF-10 修复版 `main` 部署至 FastAPI Cloud（Deployment **`b848f88e`**，`status=success`）；执行 2026-12-11 公网双端冒烟（GitHub Pages 6/6 静态资源 200 + FastAPI Cloud 全链路接口与线上 `DELETE /activities/1/join` 409 防护验证）并归档 `docs/beta-testing/public-smoke-2026-12-11.md`；同步 `README.md`、`src/backend/README.md`、`defect-log.md`（DOC-01/DEF-06）最新基线（后端 178 / 前端 207 / `ruff` 0）与 Day 4 日志 | 2.0h | 0h | 保持与测试组王少杰职责边界清晰，文档计数与部署状态同步到位的同时保留 `DEF-09`/`DEF-10` 台账状态与 `#38`/`#39` 关单权由测试复验后更新 | 配合测试组复验后如前端合入再做终版双端巡检 |
