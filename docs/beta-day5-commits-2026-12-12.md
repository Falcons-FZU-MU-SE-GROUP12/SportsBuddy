# Beta Day 5（2026-12-12）后端 4 人分人提交与分工对应说明

> 用于 Beta 终版冲刺日志与 12/13 总结博客核对，逐人列明 Day 5 所属任务、精确 Commit、涉及文件与实测验收结果（冻结终版基线：`pytest` **181 passed**、`verify.mjs` **217 passed**、`ruff` **0 errors**、`race_probe.py` **exit 0**）。

## 一、逐人交付与 Commit 对照

| 成员（学号） | Day 5 分工任务 | Commit | 涉及文件 | 验证结果 |
| --- | --- | --- | --- | --- |
| **张竞天**（`832401323`） | 最终后端回归；公网预热；确认部署 | `059ea95` | `docs/beta-testing/day5-final-regression-and-warmup-2026-12-12.md` | 后端 `pytest` **181/181**、`ruff` 0、`race_probe` exit 0、前端 `verify` **217/217**；`warmup_public.py` 两轮 8/8 HTTP 200；确认 `1a7a8b46` 与 GitHub Pages DEF-09/10/11 均上线 |
| **于承昊**（`832401322`） | DEF-10 后端复核；B7 降级链路复测 | `431fdc4` | `docs/beta-testing/day5-def10-and-b7-recheck-2026-12-12.md` | DEF-10 本地 **9/9** + 公网 `DELETE /activities/1/join` **409**（`82→82`）；B7 本地 **20/20** + 公网连续 10 轮 100% HTTP 200（均值 1,196.1 ms） |
| **张鑫宇**（`832401324`） | B8 通知 / 提醒最终回归 | `779e8fe` | `docs/beta-testing/day5-b8-final-regression-2026-12-12.md` | 后端 B8 **19/19**（含负向 21/21）+ 前端 L 段 **10/10** 全过；公网 `1a7a8b46` 实测 `notifications.js` 200 + 10 项 401/422/200 边界全过 |
| **许博寓**（`832401320`） | 部署最新 `main`；双端冒烟；总结 3.3 可运行信息 | 本提交（Day 5 部署与 3.3 成稿） | `docs/beta-testing/public-smoke-2026-12-12.md`、`docs/beta-summary-3.3-runnable-info.md`、`docs/beta-day5-commits-2026-12-12.md`、`README.md`、`src/backend/README.md`、`WORKLOG.md` | 部署最新 `main@95b5fdf` 至 FastAPI Cloud（Deployment **`1a7a8b46`**，`success`）；GitHub Pages 8/8（含 `ui.js` DEF-09、`activity.js` DEF-11）+ 线上全链路冒烟全过；输出可直接粘贴的总结博客 **3.3 可运行信息** 成稿 |

---

## 二、Day 5 个人进展表（可直接粘贴进冲刺日志）

| 学号/姓名 | 完成任务 | 花费时间 | 预计剩余时间 | 问题/困难 | 下一步任务 |
| --- | --- | --- | --- | --- | --- |
| 832401323 / 张竞天 | 完成终版 `main@95b5fdf` 最终后端回归（`pytest` **181 passed / 0 failed**、`ruff` 0 错误、`race_probe.py` exit 0，同步核验前端 `verify.mjs` **217 passed**）；运行 `warmup_public.py --rounds 2` 完成两轮 8/8 公网预热；确认 FastAPI Cloud 终版 Deployment **`1a7a8b46`** 与 GitHub Pages（含 DEF-09 `ui.js`、DEF-11 `activity.js`）全部生效，归档 `docs/beta-testing/day5-final-regression-and-warmup-2026-12-12.md`（commit `059ea95`） | 1.5h | 0h | 为保证测试组最终回归报告（181/217）口径完全一致，本轮严格在冻结代码基线上复核不做额外变更 | 答辩开讲前 3 分钟运行 `warmup_public.py` 完成热身 |
| 832401322 / 于承昊 | 完成 DEF-10（`#39`）后端终版复核（本地 6+3 共 **9/9** 用例全过，公网 `1a7a8b46` 实测 `DELETE /activities/1/join` 返回 **409** 且信用分 `82→82`、流水 `2→2`、参与人数 `1→1`）与 B7（`#32`）降级链路最终复测（本地 **20/20** 全过，公网连续 10 轮 `GET/POST /match/parse` 100% HTTP 200，均耗时 1,196.1 ms，无 Key 稳定降级并输出草稿），归档 `docs/beta-testing/day5-def10-and-b7-recheck-2026-12-12.md`（commit `431fdc4`） | 1.5h | 0h | 公网跨区调用偶有 2s 左右抖动，实测 10/10 均稳定在 2.5s 内无超时与 5xx | 配合 12/13 总结复盘与答辩演示 B7/DEF-10 链路 |
| 832401324 / 张鑫宇 | 完成 B8（`#33`）通知 / 提醒最终回归：后端 5 组测试文件 **19/19**（含负向 21/21）与前端 `verify.mjs` L 段 **10/10** 全绿；在公网终版 `1a7a8b46` + GitHub Pages 实测 `notifications.js` 200 及 10 项 401/422/200 边界（`demo_org` 4 条、`demo_lisi` 1 条与 `/me/stats` 严格一致），归档 `docs/beta-testing/day5-b8-final-regression-2026-12-12.md`（commit `779e8fe`） | 1.0h | 0h | 合并 DEF-09/10/11 改动后需确认未引入提醒列表与红点计数回归，实测前后端 0 回归 | 配合答辩展示通知中心提醒与边界保护 |
| 832401320 / 许博寓 | 将最新 `main@95b5fdf` 重新部署至 FastAPI Cloud（Deployment **`1a7a8b46`**，`status=success`），完成 2026-12-12 公网双端终版冒烟（验证 GitHub Pages 8/8 含 `ui.js` DEF-09 与 `activity.js` DEF-11 均已上线，后端全链路 200 且 DEF-10 409 生效）并归档 `docs/beta-testing/public-smoke-2026-12-12.md`；撰写 12/13 Beta 总结博客 **3.3「可运行信息」** 成稿 `docs/beta-summary-3.3-runnable-info.md`，同步 `README.md` / `src/backend/README.md` 至 181/217 终版计数 | 2.0h | 0h | `defect-log.md` 此前提示 DEF-11 待公网复核且需与测试组保持台账分工，本次完成双端上线验证后保留 `defect-log.md` 交由王少杰做最终收尾 | 协助 12/13 总结博客合稿与答辩现场线上巡检 |
