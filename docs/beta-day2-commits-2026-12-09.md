# Beta Day 2（2026-12-09）分人提交与分工对应说明

> 用于 Beta 冲刺日志 2（12/10 发布）与成员贡献核对，逐人列明所属任务、关联 Issue、精确 Commit 及涉及文件。

## 一、逐人交付与 Commit 对照

| 成员 | 分工任务 | 关联 Issue | Commit | 涉及文件 | 验证结果 |
| --- | --- | --- | --- | --- | --- |
| **张竞天** | B7 匹配接口公网部署复核 | `#32` | `4367897` | `docs/beta-testing/b7-public-api-check-2026-12-09.md` | 公网 `/health`、`GET/POST /match/parse`、`GET /match` 全部 200 OK |
| **于承昊** | B7 后端 LLM 优雅降级收尾 | `#32` | `1009a23` | `src/backend/tests/test_issue32_llm_fallback_hardening.py`、`docs/b7-llm-fallback-contract.md` | 新增 4 项故障降级测试全部通过、`ruff` 0 错误 |
| **张鑫宇** | B8 通知中心后端接口增强与上线 | `#33` | `d410c08` | `src/backend/schemas.py`、`converters.py`、`services.py`、`routers.py`、`tests/test_issue33_b8_notification_centre_polish.py`、`docs/b8-notification-centre-api.md` | 新增 5 项测试（后端全量 `pytest` **151 passed**），已部署公网 `f9ad59d2` |
| **林子均** | B8 通知中心前端页面与顶栏铃铛红点 | `#33` | `e26aa2c` | `src/frontend/frontend/src/pages/notifications.js`、`discover.js`、`me.js`、`store.js`、`main.js`、`assets/css/app.css` | `#/notifications` 页面、筛选、角色按钮、防御过滤与空态/异常兜底 |
| **李昊泽** | B8 通知中心接口联调、自检与运行截图 | `#33` | `e26aa2c` | `src/frontend/frontend/src/api/index.js`、`api/mock.js`、`src/frontend/tools/verify.mjs`、`docs/shots/beta-backend/issue33-*.png`（3 张） | `verify.mjs` 新增 L 段 10 项断言（总计 **207 passed**），3 张公网真后端截图通过 |
| **许博寓** | B10 后端侧公网双端冒烟与后端 README 同步 | `#35` | `ce6a89b` | `docs/beta-testing/public-smoke-2026-12-09.md`、`docs/shots/beta-backend/issue35-public-frontend-live-2026-12-09.png`、`src/backend/README.md` | GitHub Pages 前端 + FastAPI Cloud 后端双端只读冒烟 200 OK |

---

## 二、Day 2 个人进展表（可直接粘贴进 12/10 冲刺日志）

| 学号/姓名 | 完成任务 | 花费时间 | 预计剩余时间 | 问题/困难 | 下一步任务 |
| --- | --- | --- | --- | --- | --- |
| 张竞天 | 完成 B7 公网匹配接口只读部署复核（`/health`、`GET/POST /match/parse`、`GET /match` 与无 Key 降级链路全部 200 OK），归档 `docs/beta-testing/b7-public-api-check-2026-12-09.md`（commit `4367897`、`#32`） | 1.5h | 0.5h | 公网免费实例闲置后存在冷启动延迟，答辩前需预热 `/health` | 协助答辩前公网预热与监控，配合测试回归 |
| 于承昊 | 完成 B7 后端匹配接口收尾，新增 4 项 LLM 优雅降级故障回归用例（缺 Key / 超时 / HTTP 500 / 非法 JSON）与降级契约文档 `docs/b7-llm-fallback-contract.md`（commit `1009a23`、`#32`） | 2.0h | 0h | 第三方 LLM 网关可能返回非 JSON 错误页，已兜底 100% 回落规则引擎不报 500 | 协助测试与答辩前全链路回归 |
| 张鑫宇 | 完成 B8 通知中心后端接口增强：`GET /reminders` 新增 `within_hours`/`limit` 筛选与 `urgency`/`role` 字段、5 项单测与 `docs/b8-notification-centre-api.md`，后端 151 项全过并上线公网（commit `d410c08`、`#33`） | 2.0h | 0h | 需兼顾前端旧调用兼容与 422 边界校验，新参数全部设为可选并加 4 项越界用例 | 协助答辩演示通知中心后端接口与临期提醒 |
| 林子均 | 完成 B8 通知中心前端页面 `#/notifications`、找局页顶栏 🔔 铃铛红点与「我的」页快捷入口，实现已取消/已结束前端防御过滤及空态/500 报错清零红点兜底（commit `e26aa2c`、`#33`） | 2.5h | 0h | 未登录、空列表与接口 500 三种分支容易挂出假红点，已在 `loadRemindersCount()` 统一归零兜底 | 配合测试组验收通知中心页面并准备答辩演示 |
| 李昊泽 | 完成 B8 通知中心 `api/index.js` 与 `api/mock.js` 接口对接，在 `verify.mjs` 新增 L 段 10 项自检断言（全量 207 项全过），产出 3 张真后端运行截图并关闭 `#33`（commit `e26aa2c`、`#33`） | 2.0h | 0h | 需在公网真后端与空态两条路径分别留存截图，已按 `demo_lisi` 真后端 + 新账号空态完成采集 | 协助答辩 GIF 录制与公网前端复测 |
| 许博寓 | 完成 B10（`#35`）后端侧公网双端（GitHub Pages + FastAPI Cloud）只读冒烟实测与截图留存，同步 `src/backend/README.md` 测试口径与 Python 3.14 依赖提示（commit `ce6a89b`、`#35`） | 1.5h | 0h | 公网前端默认指向线上后端，冒烟全程采用只读请求避免污染演示库 | 配合 PM（黄致远）完成 `#35` 文档总对齐并关单 |
