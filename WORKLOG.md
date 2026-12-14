# Falcons 工作日志（Work Log）

团队成员每次在仓库中**新增 / 修改 / 删除**文件后，都要在本文件登记一行。

## 为什么写

- 追溯「谁、在什么时候、改了什么」
- 作为绩效考核与贡献占比的依据
- 避免重复劳动、文件覆盖和协作冲突
- 让队长和助教快速了解项目进展

## 填写规则

1. 每次改动后，在日志表**最上方**新增一行（最新的在最上面）。
2. 必填：日期、成员（GitHub 用户名）、类型、涉及文件/目录、内容说明、关联作业。
3. 一次提交或一个 PR 对应一行；批量上传可合并为一行，在说明里列出主要文件。
4. 只写事实，不夸大；不确定的内容写「待确认」。
5. 修改他人负责的文件前，先在群里沟通，并在日志中注明。
6. 每周例会由队长检查日志是否完整。

**类型**：新增 / 修改 / 删除 / 重构 / 修复 / 文档

## 工作日志表

| 2026-12-13 | 张子乐、叶毅帆（产品组） | 新增 | `docs/product/data/` | B9 #34 归档问卷三原始工作簿和逐条清洗台账，30 份中保留 26 份、剔除 4 份 | 作业六 |
| 2026-12-08 | L1n2iJVn | 文档 | `docs/03-acceptance/issue26-def05-verification.md`、`docs/shots/issue26-*.png` | 复验 Issue #26 / DEF-05（B1）：在 `main@f6c6504` + 真实 FastAPI 后端下逐条核对三条验收标准，`node tools/verify.mjs` 183 项全过；补修复前（`a22084f` worktree）/ 修复后 390px 与 320px 三张运行截图（320px 实测 `scrollWidth == innerWidth == 320` 无横向溢出），产出验收证据文档；代码修复本身由 `80bacc8`/`64f3afe` 随 PR #25 合入 | 作业六 |
| 2026-11-28 | <GitHub 用户名> | 修改 | `src/frontend/frontend/src/pages/activity.js`、`src/frontend/tools/verify.mjs`、`src/frontend/tools/seed8.mjs`、`src/frontend/README.md`、`docs/issue8-activity-detail.md`、`docs/shots/issue8-*.png` | 完成 Issue #8「Activity detail page」前端部分：详情页四种状态接真实后端验证（按 id 加载 / 参与者状态可见 / 发起人管理入口），修参与者计数含已取消记录（DEF-01）与已结束/已取消顶部倒计时文案（DEF-02），verify.mjs 178 项全部通过（新增 I 段 17 项），产出 5 张真实后端运行截图与验收文档 | 作业五 |
| 2026-11-29 | <GitHub 用户名> | 修改 | `src/frontend/frontend/src/store.js`、`src/frontend/frontend/src/pages/{activities,activity-new,discover,me}.js`、`src/frontend/tools/verify.mjs`、`src/frontend/tools/seed1114.mjs`、`docs/issues-11-14-frontend-evidence.md`、`docs/shots/issue1[1-4]-*.png` | 修 DEF-05（运动图标显示英文键名→emoji 映射，verify 新增 J 段 5 项，183 项全过）；补 #11/#12/#13/#14 四个页面真实后端 UI 证据（5 张截图 + 造数脚本 seed1114.mjs）；提供 SRS 信用分口径修正说明 | 作业五 |
| 日期 | 成员 (GitHub) | 类型 | 涉及文件/目录 | 内容说明 | 关联作业 |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | 许博寓（snowball6657） | 修复/测试 | `src/frontend/frontend/src/shared/ui.js`、`src/frontend/frontend/index.html`、`src/frontend/tools/verify.mjs`、`README.md`、`WORKLOG.md` | 修复登录页点击密码框显隐小眼睛（及所有 `<form data-action="...">` 内输入框点击）冒泡命中 `<form>` 的 `data-action` 导致误触提交登录的问题：`ui.js` `actionEl()` 与 `click` 委托统一跳过 `FORM`（表单仅由 `submit` 事件触发），同步升级 `index.html` `importmap` 至 `?v=20261214c`；`verify.mjs` **230 项全过** + 无头 Edge 实测通过 | 作业六 |
| 2026-12-14 | 许博寓（snowball6657） | 修复/测试 | `src/frontend/frontend/index.html`、`src/frontend/frontend/src/api/http.js`、`src/frontend/frontend/src/pages/`（`discover.js`、`activity.js`、`activities.js`）、`src/frontend/frontend/src/shared/components.js`、`src/frontend/tools/`（`verify.mjs`、`e2e.mjs`、`check-def09.mjs`、`shot5.mjs`、`shot7.mjs`）、`README.md`、`WORKLOG.md` | 修复答辩前两项线上交互问题：① 「一句话找局」示例词条（`use-example`）点击前先同步更新 DOM `input[name="sentence"].value` 避免被 `restoreForm()` 旧快照回填覆盖，并直接触发 `runMatch()` 搜索，「找局」按钮补 `type="submit"` 保障回车与点击一致；② `tokenStore` 浏览器端改为严格纯 `sessionStorage` + `window.name`（`sportmate.tab_id`）单标签页绑定并主动清理遗留共享 `localStorage` token（连右键「复制标签页」也会自动剥离克隆会话且不踢掉原窗口），同时移除页面闭包陈旧 `let me = store.me` 并在 `index.html` 加入 `importmap` 版本号 `?v=20261214b` 破除浏览器子模块缓存；`verify.mjs` **229 项全过** + 无头 Edge 双标签页真机验证通过 | 作业六 |
| 2026-12-14 | 许博寓（snowball6657） | 修复/测试 | `src/frontend/frontend/src/api/`（`http.js`、`index.js`）、`src/frontend/frontend/src/pages/`（`activity.js`、`manage.js`）、`src/frontend/frontend/src/shared/ui.js`、`src/frontend/tools/verify.mjs`、`README.md`、`WORKLOG.md` | 答辩演示前修复两项高发交互缺陷：① `tokenStore` 改为按标签页隔离的 `sessionStorage` 优先存储（兼容 `localStorage` 首次继承与验收脚本），`api.logout()` 对继承会话不吊销服务端 token，彻底解决双窗口切账号互相回退串号；② 修复 `activity.js`（`join`/`leave`/`cancelActivity`）与 `manage.js`（`leave`/`cancelActivity`）弹窗在成功/异常时未关闭 `state.sheet`、重复点击及 `load()` 清空 flash 问题，补齐 `ui.js` `data-stop` 阻止冒泡；`verify.mjs` 新增 O 段 6 项回归（**228 项全过**） | 作业六 |
| 2026-12-13 | <GitHub 用户名> | 新增 | docs/beta-3.4-def前后对比.md、docs/beta-3.5-李昊泽个人反思.md、docs/shots/issue38-def09-BEFORE-checkall.png、docs/shots/issue38-def1{0,1}-BEFORE-*.png、docs/shots/beta-responsive/list-*.png | Beta 总结素材：产出 DEF-09/10/11 修复前后对比、活动列表 320/390/768/1280 响应式截图、个人反思 | 作业六 |
| 2026-12-12 | <GitHub 用户名> | 新增/修改 | src/frontend/tools/seed-def1011.mjs、docs/def091011-答辩素材.md、docs/shots/issue38-def10-finished-detail.png、docs/shots/issue38-def11-{3h,30m}-detail.png | DEF-09/10/11 最终复核：DEF-10 公网后端复验 409 且信用分不变；产出答辩演示素材（seed + 3 张截图）；verify 217 项全过 | 作业六 |
| 2026-12-13 | 许博寓（snowball6657） | 新增/修复/测试 | `src/frontend/frontend/src/`（`store.js`、`api/mock.js`、`pages/discover.js`、`pages/activity-new.js`、`pages/login.js`）、`src/frontend/tools/`（`e2e.mjs`、`verify.mjs`）、`README.md`、`docs/beta-testing/defect-log.md`、`docs/beta-summary-3.3-runnable-info.md`、`WORKLOG.md` | 响应答辩前巡检修复两项前端与测试工具问题：① B7 一句话找局新增「带草稿去发局」按钮与 `store.pendingDraft` 流转（支持游客登录后自动跳入发局页），`activity-new.js` 自动消费草稿预填标题/项目/校区/水平/起止时间，同步补齐 `mock.js` 返回 `draft`；② `e2e.mjs` 移除硬编码 Windows Edge 与 `TEMP` 路径，改为跨平台 `findBrowser()`（支持 Windows/macOS/Linux + `E2E_BROWSER` 覆写）与 `os.tmpdir()`；`verify.mjs` 新增 N 段 5 项断言（总计 **222 项全过**） | 作业六 |
| 2026-12-13 | 许博寓（snowball6657） | 修复/部署/文档 | `src/backend/`（`services.py`、`seed_demo.py`、`tests/test_b7_draft_future_time_fix.py`、`README.md`）、`.github/workflows/ci.yml`、`docs/beta-testing/`（`defect-log.md`、`final-regression-2026-12-12.md`、`final-test-data-2026-12-13.md`）、`docs/beta-summary-3.3-runnable-info.md`、`README.md`、`WORKLOG.md` | 响应答辩前全量巡检修复全部后端问题：① 修复 B7 `build_match_draft()` 在 18:00 CST 后查询「今晚」生成过去开始时间导致 `POST /activities` 400 的缺陷并新增 2 项测试（`pytest` 183 passed、`ruff` 0）；② 修正 `build_match_summary()` 误导文案「可使用下方发局草稿」；③ 优化 `seed_demo.py` 晚间篮球种子时间防止飘至次日凌晨；④ 同步修正 DEF-02 过期台账口径（后端 `date_from`/`date_to` 已下推 SQL）；⑤ 新增 GitHub Actions CI 工作流并重新部署上线 FastAPI Cloud（Deployment `ceaa429f`，22:15 CST 线上复测全过） | 作业六 |
| 2026-12-12 | 王少杰（060725） | 测试/文档 | `docs/test-logs-2026-12-12/`、`docs/shots/issue38-42-verify-2026-12-12/`、`docs/beta-testing/final-regression-2026-12-12.md`、`docs/beta-testing/defect-log.md` | Beta Day 5 最终回归（`95b5fdf`，代码与 `d9f93f6` 一致）：后端 `pytest` **181**/181、`ruff` 0、并发探针 exit 0、前端 verify **217**/217、真实 E2E **9/9**（11 图）；`check-1228` 15 条真机断言 **15/15**，对 DEF-09/10/11 做关闭后复验（全选勾选 1/1、已结束 409 且信用分 80→80、未开始入口回归）；产出最终回归报告与五天曲线（142→151→164→169→178→181，verify 197→207→217），台账 11 条缺陷 + 3 条口径问题全部收尾（DEF-02 后端未下推列为遗留） | 作业六 |
| 2026-12-12 | 许博寓（snowball6657） | 部署/文档 | `docs/beta-testing/public-smoke-2026-12-12.md`、`docs/beta-summary-3.3-runnable-info.md`、`docs/beta-day5-commits-2026-12-12.md`、`README.md`、`src/backend/README.md`、`WORKLOG.md` | Beta Day 5 部署终版 `main@95b5fdf` 至 FastAPI Cloud（Deployment `1a7a8b46`，`status=success`）；执行双端冒烟确认 GitHub Pages 8/8 资源 200（`ui.js` DEF-09、`activity.js` DEF-11、`notifications.js` B8 均上线）及线上后端全链路 200 / DEF-10 409；编写 12/13 Beta 总结博客 3.3「可运行信息」成稿并同步 181/217 终版计数 | 作业六 |
| 2026-12-12 | 张鑫宇（由 snowball6657 代提交） | 测试/文档 | `docs/beta-testing/day5-b8-final-regression-2026-12-12.md` | Beta Day 5（commit `779e8fe`，`#33`）B8 通知/提醒最终回归：后端 19/19 专项 + 2 项负向（21/21）与前端 `verify.mjs` L 段 10/10 全过；公网 `1a7a8b46` 实测 `notifications.js` 200 与 10 项 401/422/200 边界全部通过 | 作业六 |
| 2026-12-12 | 于承昊（由 snowball6657 代提交） | 测试/文档 | `docs/beta-testing/day5-def10-and-b7-recheck-2026-12-12.md` | Beta Day 5（commit `431fdc4`，`#32` / `#39`）DEF-10 后端复核（9/9 本地用例 + 公网 `1a7a8b46` `DELETE /activities/1/join` 返回 409、信用分 `82→82`）与 B7 降级链路最终复测（20/20 本地用例 + 公网连续 10 轮 100% HTTP 200，均值 1,196.1 ms） | 作业六 |
| 2026-12-12 | 张竞天（由 snowball6657 代提交） | 测试/文档 | `docs/beta-testing/day5-final-regression-and-warmup-2026-12-12.md` | Beta Day 5（commit `059ea95`）完成终版全量回归（后端 `pytest` **181 passed**、`ruff` 0 错误、`race_probe.py` exit 0、前端 `verify.mjs` **217 passed**）；运行 `warmup_public.py --rounds 2` 两轮 8/8 端点 200 并确认 FastAPI Cloud `1a7a8b46` 与 GitHub Pages（含 DEF-09/10/11）终版部署生效 | 作业六 |
| 2026-12-11 | JorgeHUANG7 | 恢复/整合 | `docs/product/`、`docs/03-acceptance/` | 恢复问卷 v2、试点 P01–P05、报告草稿 v0.1 与分析脚本，作为 B9 #34 证据 | 作业六 |
| 2026-12-11 | JorgeHUANG7 | 合并/关闭 | PR #40、#41；`docs/beta-testing/defect-log.md` | 合并 DEF-09（`233e498`）与 DEF-11+演示素材（`1e36aa4`）；关闭 #38/#39/#42；缺陷台账同步为已关闭 | 作业六 |
| 2026-12-11 | <GitHub 用户名> | 修复 | src/frontend/frontend/src/shared/ui.js、src/frontend/frontend/src/shared/components.js、src/frontend/frontend/src/pages/{activities,discover}.js、src/frontend/tools/verify.mjs、src/frontend/tools/{seed-def09,check-def09}.mjs、docs/issue38-def09.md、docs/shots/issue38-def09-after-checkall.png | 修 DEF-09（#38）：snapshotForm 跳过 data-state 驱动 checkbox，考勤「全选到场」/「只看还有空位」不再被 restoreForm 反向覆盖；verify 新增 M 段 10 项（217 项全过）；CDP 真机验证 全选后 checked 0→3、按钮变「确认考勤（3 人到场）」并截图 | 作业六 |
| 2026-12-11 | 许博寓（snowball6657） | 部署/文档 | `docs/beta-testing/public-smoke-2026-12-11.md`、`docs/beta-day4-commits-2026-12-11.md`、`README.md`、`src/backend/README.md`、`docs/beta-testing/defect-log.md`、`WORKLOG.md` | Beta Day 4（`#39`）部署含 DEF-10 修复的 `main` 后端至 FastAPI Cloud（Deployment `b848f88e`，`status=success`），完成 GitHub Pages（6/6 静态资源 200）+ 公网后端全链路冒烟与 `DELETE /activities/1/join` 线上 409 防护实测；同步文档测试计数（后端 `pytest` 178 / 前端 `verify` 207 / `ruff` 0） | 作业六 |
| 2026-12-11 | 张鑫宇（由 snowball6657 代提交） | 测试/文档 | `src/backend/tests/test_day4_b8_reminders_def10_regression.py`、`docs/beta-testing/b8-reminders-regression-2026-12-11.md` | Beta Day 4（commit `9a5ffc4`，`#33` / `#39`）B8 通知/提醒边界回归：新增 3 项测试（DEF-10 409 拦截后提醒与 `/me/stats` 不脏、三账号严格隔离、提前取消再重报恢复），B8 专项 19/19 全过并完成公网 `b848f88e` 10 项 401/422/200 边界复核 | 作业六 |
| 2026-12-11 | 张竞天（由 snowball6657 代提交） | 测试/文档 | `docs/beta-testing/day4-regression-and-warmup-2026-12-11.md` | Beta Day 4（commit `45af0c5`，`#39`）执行后端 169+ → **178** 全量回归、`ruff` 0 错误、`race_probe.py` exit 0；运行 `warmup_public.py --rounds 2` 完成两轮 8/8 公网预热并确认 Deployment `b848f88e` 已上线且 `DELETE /activities/1/join` 实测返回 409 不扣分 | 作业六 |
| 2026-12-11 | 于承昊（由 snowball6657 代提交） | 修复/测试 | `src/backend/services.py`、`src/backend/tests/test_issue39_def10_leave_guard.py` | Beta Day 4（commit `71eee4e`，`#39`）修复 DEF-10 后端缺陷：`leave_activity()` 先刷新时间状态并校验 `cancelled`/`finished`/`ongoing`/`now >= start_time` 统一返回 HTTP 409 不扣分、不删名单，且限定 `within_window` 仅在开赛前生效；新增 6 项回归测试覆盖四类受阻状态与正常取消回归 | 作业六 |
| 2026-12-10 | L1n2iJVn | 测试/文档 | `src/frontend/frontend/src/pages/notifications.js`、`src/frontend/tools/verify.mjs`（L 段）、`docs/shots/beta-backend/issue33-*.png` | B8（`#33`）通知中心复核：走查通知中心页面（紧迫度徽标 / 我发起「去管理」与我报名「去签到」/ 前端防御过滤 / 空态与 500 兜底 / 铃铛红点同步）与 `verify.mjs` L 段 10 项自检，核对 12/9 公网验收截图与 `e42fb34` 后端 5 项边界用例记录；三条 AC 均能对应到证据，复核通过，未发现阻塞问题 | 作业六 |
| 2026-12-10 | 许博寓（snowball6657） | 部署/文档 | `docs/beta-testing/public-smoke-2026-12-10.md`、`docs/beta-day3-commits-2026-12-10.md`、`README.md`、`src/backend/README.md`、`docs/beta-testing/defect-log.md`、`WORKLOG.md` | Beta Day 3 部署最新 `main` 后端至 FastAPI Cloud（Deployment `ad99b340`，`status=success`），完成 GitHub Pages（6/6 静态资源 200）+ 公网后端全链路只读冒烟；同步全仓测试基线（后端 `pytest` 164 / 前端 `verify` 207 / `ruff` 0）并归档 Day 3 分人记录 | 作业六 |
| 2026-12-10 | 张鑫宇（由 snowball6657 代提交） | 测试/文档 | `src/backend/tests/test_day3_b8_notification_boundaries.py`、`docs/beta-testing/b8-notification-boundary-2026-12-10.md` | Beta Day 3（commit `e42fb34`，`#33`）B8 通知中心最终用例与边界回归：新增 5 项边界测试（不足 1 分钟「即将开始」、120m/1440m 紧急度阈值、满员保留提醒、取消同步清空 `/me/stats`、`within_hours`/`limit` 上下界），完成公网 10 项 401/422/200 实测复核 | 作业六 |
| 2026-12-10 | 于承昊（由 snowball6657 代提交） | 测试/文档 | `src/backend/tests/test_day3_b7_fallback_stability.py`、`docs/beta-testing/b7-fallback-stability-2026-12-10.md` | Beta Day 3（commit `cde0c3b`，`#32`）B7 降级稳定性复测：新增 5 项稳定性测试（非 dict JSON 数组、缺失 `choices`、LLM 幻觉白名单清洗、`URLError` 拒绝连接、连续 10 次幂等一致性）并完成公网连续 10 轮 `/match/parse` 100% HTTP 200 实测（均值 847.6 ms） | 作业六 |
| 2026-12-10 | 张竞天（由 snowball6657 代提交） | 修复/测试/文档 | `src/backend/services.py`、`src/backend/tests/test_day3_activities_status_filter.py`、`src/backend/tools/warmup_public.py`、`docs/beta-testing/day3-regression-and-warmup-2026-12-10.md` | Beta Day 3（commit `2693e5f`）完成 Day 2 151 项基线全量回归 + `race_probe` exit 0；修复 `GET /activities?status=...` 未先刷新过期状态再筛选分页的接口缺陷并新增 3 项回归测试；编写答辩前公网预热脚本 `warmup_public.py` 并实测两轮 8/8 端点 200 OK | 作业六 |
| 2026-12-09 | 黄致远（由 snowball6657 代提交） | 新增/文档 | `docs/srs-credit-rules-sync.md`、`assignment3/srs/README.md`、`README.md`、`docs/DEMO.md`、`docs/beta-testing/defect-log.md`、`WORKLOG.md`、`docs/beta-day2-commits-2026-12-09.md` | B10（`#35`）文档口径总对齐与关单：新增 SRS V3.1 信用分权威对齐文档与勘误说明（DOC-02）；同步顶层 `README.md`、`docs/DEMO.md`（DEF-08 本地 `?api=` 覆写与 `?mock=1` 兜底、DOC-03 Python 3.14 提示）及缺陷台账（DEF-05–08、DOC-01 后端 151 / 前端 207 / ruff 0 全部闭环），核心文档 48 条相对链接 0 断链 | 作业六 |
| 2026-12-09 | 许博寓（snowball6657） | 修改/文档 | `docs/beta-testing/public-smoke-2026-12-09.md`、`src/backend/README.md` | B10（`#35`，commit `2579e38`）复测公网双端（GitHub Pages 含新上线 `notifications.js` + FastAPI Cloud `f9ad59d2` 含 B8 `GET /reminders` `urgency`/`role` 新字段全链路 200），同步 `src/backend/README.md` 测试数（151 passed）并索引信用分对齐与 B7/B8 契约文档 | 作业六 |
| 2026-12-09 | 李昊泽（由 snowball6657 代提交） | 测试/证据 | `src/frontend/frontend/src/api/index.js`、`src/frontend/frontend/src/api/mock.js`、`src/frontend/tools/verify.mjs`、`docs/shots/beta-backend/issue33-*.png`（3 张） | B8（`#33`，commit `e26aa2c`）通知中心前端接口/mock 对接、`verify.mjs` 新增 L 段 10 项自检（总计 207 项全过）及公网真后端 3 张运行截图验收 | 作业六 |
| 2026-12-09 | 林子均（由 snowball6657 代提交） | 新增 | `src/frontend/frontend/src/pages/notifications.js`、`src/frontend/frontend/src/pages/discover.js`、`src/frontend/frontend/src/pages/me.js`、`src/frontend/frontend/src/store.js`、`src/frontend/frontend/src/main.js`、`src/frontend/frontend/assets/css/app.css` | B8（`#33`，commit `e26aa2c`）新增通知中心页面 `#/notifications`（筛选/角色区分/前端防御过滤/空态与 500 兜底）、找局顶栏 🔔 铃铛红点与「我的」页入口 | 作业六 |
| 2026-12-09 | 张鑫宇（由 snowball6657 代提交） | 新增/修改/测试 | `src/backend/`（`schemas.py`、`converters.py`、`services.py`、`routers.py`、`tests/test_issue33_b8_notification_centre_polish.py`）、`docs/b8-notification-centre-api.md` | B8（`#33`，commit `d410c08`）`GET /reminders` 新增 `within_hours`/`limit` 筛选与 `urgency`/`role` 字段、5 项测试（后端全量 `pytest` 151 passed、`ruff` 0 错误）、接口文档并热更新上线公网（Deployment `f9ad59d2`） | 作业六 |
| 2026-12-09 | 于承昊（由 snowball6657 代提交） | 新增/测试 | `src/backend/tests/test_issue32_llm_fallback_hardening.py`、`docs/b7-llm-fallback-contract.md` | B7（`#32`，commit `1009a23`）后端 LLM 优雅降级四类故障回归用例（缺 Key / 超时 / HTTP 500 / 非法 JSON 均 200 降级为规则引擎并返回可用草稿）与接口降级说明文档 | 作业六 |
| 2026-12-09 | 张竞天（由 snowball6657 代提交） | 新增/文档 | `docs/beta-testing/b7-public-api-check-2026-12-09.md` | B7（`#32`，commit `4367897`）公网后端匹配接口只读复核记录（`/health`、`GET/POST /match/parse`、`GET /match` 与无 Key 降级实测全部 200 OK） | 作业六 |
| 2026-12-09 | snowball6657 | 新增/文档 | `docs/beta-testing/public-smoke-2026-12-09.md`、`docs/shots/beta-backend/issue35-public-frontend-live-2026-12-09.png`、`src/backend/README.md` | 完成 B10（`#35`）许博寓后端侧任务：执行 2026-12-09 公网双端（GitHub Pages 前端 + FastAPI Cloud 后端）只读冒烟实测并留存截图；同步 `src/backend/README.md` 测试数（142）与 Python 3.14 `pydantic>=2.12.5` 说明 | 作业六 |
| 2026-12-08 | <GitHub 用户名> | 修复 | src/frontend/frontend/src/pages/manage.js、src/frontend/tools/verify.mjs、docs/issue13-my-activities.md、docs/shots/issue28-*.png | Beta #28 我的活动接真实后端走查：对公网后端 sportmate-backend.fastapicloud.dev 走查 #/manage（demo_org/demo_lisi），发现并修复 DEF-06（已结束活动误显示取消活动按钮），verify 新增 K 段 14 项断言（197 项全过），产出 3 张公网运行截图，关闭 #13/#28 | 作业六 |
| 2026-12-08 | snowball6657 | 新增/文档 | `docs/coding-standard-backend.md`、`docs/shots/beta-backend/*.png`（7 张）、`docs/deploy-backend-render.md`、`docs/beta-backend-verification-2026-12-08.md`、`docs/DEMO.md`、`README.md`、`src/backend/README.md`、`src/backend/requirements.txt`、`src/backend/.python-version` | 完成 Beta 后端公网部署上线（FastAPI Cloud：`https://sportmate-backend.fastapicloud.dev`，Deployment `5432185c`，`/health` 200、`AUTO_SEED=true`、CORS `*`）及 9 项公网接口全链路实测；采集 `#30`–`#33` 与 `#27`/`#28` 联调运行截图 7 张；补齐后端编码规范并同步部署与演示文档 | 作业六 |
| 2026-12-08 | snowball6657 | 新增/修改/修复 | `render.yaml`、`src/backend/`（`config.py`、`main.py`、`models.py`、`schemas.py`、`services.py`、`routers.py`、`seed_demo.py`、`render.yaml`、`Dockerfile`、`.env.example`、`tests/`）、`docs/deploy-backend-render.md`、`docs/beta-backend-verification-2026-12-08.md` | 完成 Beta 冲刺后端 B5–B8（`#30`–`#33`）：新增 CORS/AUTO_SEED/LLM 环境变量与 4 场未来演示活动幂等种子（`#31`）；补全根目录与后端 Render Blueprint、`/health` 数据库检测及公网访问文档（`#30`）；实现 `GET`/`POST /match/parse` 一句话解析+LLM 优雅降级+发局草稿及 B2/B3 接口联调（`#32`）；修复 `GET /reminders` 未排除 `finished` 活动并新增 3 条回归用例（`#33`）；全量 `ruff` 0 错误、`pytest` 129 passed、`race_probe.py` 与真实 `uvicorn` 冒烟通过 | 作业六 |
| 2026-11-29 | JorgeHUANG7 | 新增 | `docs/DEMO.md`、`README.md` | 新增答辩演示启动说明（换电脑如何启动前后端、演示账号、常见问题），README 增加 Demo 入口 | 作业五 |
| 2026-11-28 | zhangjt123 | 修复 | `src/backend/services.py`、`src/backend/tests/test_flow.py`、`src/backend/tests/test_issue12_attendance_acceptance.py` | 修复 DEF-04：考勤不再把发起人自动记为「已到场」，参与者人数/信用分不再虚增（新增回归用例验证满员 2 人考勤后人数仍为 2、发起人信用分保持 80） | 作业五 |
| 2026-11-28 | zhangjt123 | 新增 | `src/backend/services.py`、`src/backend/converters.py`、`src/backend/schemas.py`、`src/backend/routers.py`、`src/backend/tests/test_issue16_reminders_acceptance.py` | 完成 Issue #16 站内提醒（简版）：新增 `GET /reminders` 返回我参与且即将开始的活动（不含已取消），含倒计时文案；3 条验收用例通过 | 作业五 |
| 2026-11-28 | zhangjt123 | 修改 | `src/backend/tools/race_probe.py` | 订正 race_probe 头部注释：由「存在竞态窗口/复现缺陷」改为「DEF-01 已修复/回归验证」，与现状一致 | 作业五 |
| 2026-11-28 | zhangjt123 | 修改 | `src/backend/render.yaml` | 修正 Render 部署：补 `rootDir: src/backend`、部署链接改指本仓库（main.py 在 src/backend 下） | 作业五 |
| 2026-11-28 | zhangjt123 | 文档 | `docs/issue-close-evidence-2026-11-28.md` | 补充 Issue #4/#6/#10 关闭依据（验收测试文件、用例数、引用提交，全量 80 项 pytest 通过），供队长关闭 | 作业五 |
| 2026-11-28 | 060725 | 修改 | `src/frontend/frontend/src/api/index.js` | 修复登录/注册未持久化 token 的阻断缺陷 DEF-03，真后端下可正常登录 | 作业五 |
| 2026-11-28 | 060725 | 新增 | `src/frontend/tools/e2e.mjs`、`docs/e2e/`、`docs/test-logs-2026-11-28/`、`docs/test-report-2026-11-28.md` | 新增真实后端 UI E2E（login→review）与 11-28 回归报告与日志；README 测试命令同步更新 | 作业五 |
| 2026-11-28 | Haoze Li | 修改 | `src/frontend/frontend/src/pages/activity.js`、`src/frontend/tools/verify.mjs`、`src/frontend/tools/seed8.mjs`、`src/frontend/README.md`、`docs/issue8-activity-detail.md`、`docs/shots/issue8-*.png` | 完成 Issue #8「Activity detail page」前端部分：详情页四种状态接真实后端验证，修参与者计数含已取消记录与已结束/已取消顶部倒计时文案，verify.mjs 178 项通过（新增 I 段 17 项），产出 5 张运行截图与验收文档 | 作业五 |
| 2026-11-26 | JorgeHUANG7 | 修复 | `src/backend/tools/race_probe.py` | 修复 ruff RUF002/UP017：docstring 全角标点改 ASCII，timezone.utc 改 datetime.UTC | 作业五 |
| 2026-11-26 | Haoze Li | 新增/修改 | `src/frontend/`、`docs/issue9-join-leave.md`、`docs/shots/` | 完成 Issue #9：报名/取消接真实后端，信用分常量对齐后端（80/2/10），新增 verify H 段（140→161）、seed9 与 5 张运行截图 | 作业五 |
| 2026-11-26 | zhangjt123 | 修复 | `src/backend/db.py`、`src/backend/services.py` | 修复 DEF-01 并发报名超员：SQLite 事务改用 `BEGIN IMMEDIATE`（Postgres 用 `SELECT…FOR UPDATE`）+ `(activity_id,user_id)` 唯一约束兜底，报名改为加锁后重查人数、满员返回 409；`tools/race_probe.py` 复测 12 并发仅 2 个 201、10 个 409，退出码 0（不再超员） | 作业五 |
| 2026-11-26 | zhangjt123 | 新增 | `src/backend/seed_demo.py`、`src/backend/README.md` | Issue #19 演示环境：新增幂等演示种子脚本（3 账号 + 3 活动 + 2 报名，可重复执行），README 补一键演示/演示账号/Docker/Render 部署说明，修正测试数并标注 DEF-01 已修复 | 作业五 |
| 2026-11-26 | zhangjt123 | 新增 | `src/backend/tests/test_issue14_reviews_acceptance.py` | 为 Issue #14 增加评价验收测试（星数与标签保存、重复评价 409、仅到场者可评），3 条用例全部通过 | 作业五 |
| 2026-11-26 | zhangjt123 | 新增 | `src/backend/tests/test_issue13_my_activities_acceptance.py` | 为 Issue #13 增加我的活动验收测试（我发起/我报名分组、状态与详情 id、需登录），3 条用例全部通过 | 作业五 |
| 2026-11-26 | zhangjt123 | 新增 | `src/backend/tests/test_issue12_attendance_acceptance.py` | 为 Issue #12 增加考勤验收测试（组织者勾选到场、爽约扣 10 分、仅发起人可记考勤），3 条用例全部通过 | 作业五 |
| 2026-11-26 | zhangjt123 | 新增 | `src/backend/tests/test_issue11_checkin_acceptance.py` | 为 Issue #11 增加签到验收测试（签到码签到成功、未报名 404、重复签到 409、定位围栏 300 米），4 条用例全部通过 | 作业五 |
| 2026-11-24 | Haoze Li (PR #23) | 新增/修改 | `src/frontend/` | 合入 Issue #7：活动列表分页/筛选/竞态防护、naive UTC 时区修复、320px 护栏；verify 140 项通过 | 作业五 |
| 2026-11-24 | zhangjt123 | 新增 | `src/backend/tests/test_issue9_join_leave_acceptance.py` | 为 Issue #9 增加报名/取消报名验收测试（报名更新状态与名额、满员 409、信用分低于 60 拦截 403、开始前取消释放名额且可重新报名），5 条用例全部通过 | 作业五 |
| 2026-11-24 | zhangjt123 | 新增 | `src/backend/tests/test_issue8_activity_detail_acceptance.py` | 为 Issue #8 增加活动详情验收测试（按 id 加载、报名名单与状态可见、满员状态联动、签到码仅发起人可见），4 条用例全部通过 | 作业五 |
| 2026-11-24 | JorgeHUANG7 | 修复 | `src/backend/tests/test_issue7_activity_list_acceptance.py` | 修复 DEF-02：拆分两处超长 assert 行，使 `ruff check .` 恢复 0 错误（commit af5f8b0） | 作业五 |
| 2026-11-24 | 060725 | 新增 | `src/backend/tests/test_issue15_credit_matrix.py`、`src/backend/tools/race_probe.py`、`docs/alpha-test-report-2026-11-24.md`、`docs/shots/alpha-test-evidence-2026-11-24.png`、`README.md` | 为 Issue #15 补 12 条信用分规则验收用例（全量 54 项通过），新增并发报名探针复现超员缺陷 DEF-01（容量 2 实际入队 7/7/8），产出 Alpha 测试报告与证据图，README 补充测试命令 | 作业五 |
| 2026-11-22 | 3054664804 | 新增 | `src/backend/tests/test_issue10_persistence_acceptance.py` | 为 Issue #10 增加持久化验收测试 | 作业五 |
| 2026-11-22 | Lip666-dev | 新增 | `src/backend/tests/test_issue7_activity_list_acceptance.py` | 为 Issue #7 增加活动列表验收测试 | 作业五 |
| 2026-11-22 | zhangjt123 | 新增 | `src/backend/tests/test_issue6_create_activity_acceptance.py` | 为 Issue #6 增加发起活动验收测试 | 作业五 |
| 2026-11-22 | snowball6657 | 新增 | `src/backend/tests/test_issue4_auth_acceptance.py` | 为 Issue #4 增加认证验收测试 | 作业五 |
| 2026-11-22 | L1n2iJVn | 新增/修改 | `src/frontend/frontend/`（`src/api/reviews.js`、`src/api/http.js`、`src/main.js`、`src/router.js`、`src/store.js`、`src/pages/user.js`、`src/pages/me.js`、`assets/css/app.css`、`index.html`）、`src/frontend/tools/`（`verify.mjs`、`shot5.mjs`、`seed-demo.mjs`）、`src/frontend/README.md`、`docs/issue5-profile.md`、`docs/shots/` | 完成 Issue #5「User profile page」：个人主页接真实 FastAPI 后端（`?mock=0` 运行时开关），新增 `withReviewers()` 补评价人昵称（后端 `ReviewOut` 只有 `reviewer_id`），修复页面注册丢路由参数导致 `#/user/1` 请求 `/users/NaN` 的 bug、`review` 路由 id 丢失、评价分布条不显示的 CSS 问题；新增造数脚本与无头 Edge 截图脚本，`node tools/verify.mjs` 112 项全部通过，产出 390px 与桌面运行截图及验收文档 | 作业五 |
| 2026-11-22 | Betty-bear86 | 重构 | `src/backend/`（`ruff.toml`、`db.py`、`models.py`、`routers.py`、`services.py`、`tests/`、`README.md`、`requirements-dev.txt`） | 按作业五代码规范统一后端风格：新增 ruff 配置（py311、100 字符行宽），修复导入排序、未使用导入、UTC 别名、超长行、未使用解包变量等；`ruff check .` 0 错误、34 项测试全部通过 | 作业五 |
| 2026-11-22 | Betty-bear86 | 修改 | `src/backend/config.py`、`src/backend/services.py`、`src/backend/main.py`、`src/backend/tests/test_flow.py`、`src/backend/README.md` | 按 Issue #15 实现信用分规则：初始 80、签到 +2、爽约 -10、临近取消 -2、范围 [0,100]；签到成功即加分，考勤确认不重复计分，补上下限测试，34 项测试全通过 | 作业五 |
| 2026-11-22 | JorgeHUANG7 | 新增 | GitHub Issues #4–#19 | 创建 Alpha Sprint 16 个任务 Issue（S1–S16，共 63 点），建立提交与日志证据链 | 作业五 |
| 2026-11-01 | JorgeHUANG7 | 修改 | `assignment4/slides/`、`assignment4/blog/` | 墨刀链接统一改为带 screen/canvas 的完整链接，二维码与 PDF 同步更新 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 修改 | `assignment4/slides/`、`assignment4/blog/` | 墨刀链接改为干净分享链接并更新二维码；PPT/PDF/博客同步 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 新增/修改 | `assignment4/slides/`、`assignment4/blog/` | 上传作业四 PPT 与 PDF（修复超链接、统一产品名），博客补 PPT 链接 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 新增 | `assignment4/evidence/`、`assignment4/blog/` | 上传两张团队非摆拍讨论照并插入博客第 6 章 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 修改 | `assignment4/blog/` | 补充队长评价与整体评价 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 修改 | `assignment4/blog/` | 补充第 6 章团队感受与成员评价（12 人评论 + 团队总结） | 作业四 |
| 2026-11-01 | 060725 | 修改 | `assignment4/testing/SportsBuddy_作业四_差距分析与测试报告.md`、`assignment4/testing/assets/` | 将差距分析与测试报告由 Word 转为 Markdown（提取 4 张配图到 `assets/`），删除原 `.docx` | 作业四 |
| 2026-11-01 | 060725 | 新增 | `assignment4/testing/SportsBuddy_作业四_差距分析与测试报告.docx`、`WORKLOG.md` | 上传作业四「差距分析与软件测试报告」（Word）：按 CSDN 评分点核对交付物缺口，记录原型未发布（GitHub Pages 404）、原型 4 个浏览器端缺陷（12 屏同时渲染、长页面无法滚动等）、前端 2 个阻断性 bug（登录不保存 token、带参数路由丢失参数），并附读取清单与测试结论 | 作业四 |
| 2026-11-01 | JorgeHUANG7 | 新增 | `assignment4/blog/` | 上传作业四博客：格式说明、分工表、墨刀原型链接、设计理念、难点与解决、协作；PPT/照片待补 | 作业四 |
| 2026-10-29 | Betty-bear86 | 新增 | `assignment4/evidence/` | 完成匹配算法与大模型 API 接入调研报告：梳理双塔召回 + DeepFM 精排架构与 LLM 重排 / 解释方案，对比 Qwen、DeepSeek、豆包定价并测算日活 1 万下月成本约 1—3 万元，明确靠谱度页面分层逻辑（召回→精排→Top5 LLM 评分→前端展示） | 作业四 |
| 2026-10-29 | 060725 | 新增 | `assignment3/testing/`、`WORKLOG.md` | 上传 sportmate-app 交付包测试报告：verify.mjs 自检 99/99、5 个入口页 36 个本地资源可达、HTTP 状态/MIME 正常、类图 15 类无溢出、乱码校验通过、原型再生成 0 差异；过程中处理 3 个环境问题（GBK 编码、缺 Pillow、需先起服务），未发现代码缺陷，真机 UI 人工验收待确认 | 作业三 |
| 2026-10-27 | JorgeHUANG7 | 新增 | `assignment4/`、`WORKLOG.md`、`CONTRIBUTING.md` | 创建作业四目录与上传说明；新增团队工作日志并纳入协作规范 | 作业四 / 基础设施 |
| 2026-10-27 | L1n2iJVn | 新增 | `src/sportmate-app/` | 上传原型交付包：前端应用、单文件移动端原型（12 屏可点）、12 屏展板、类图、分享包 | 作业四 |
| 2026-10-18 | JorgeHUANG7 | 新增/修改 | `assignment3/srs/`、`assignment3/slides/`、`assignment3/blog/` | 上传 SRS V3.1（Word/PDF）、需求分析 PPT（PPTX/PDF）、作业三博客；更新 README | 作业三 |
| 2026-10-17 | Haoze Li | 新增/修改 | `assignment3/diagrams/`、`assignment3/prototypes/`、`src/` | 上传类图、12 屏原型与前后端源码；删除临时 zip | 作业三 |
| 2026-10-16 | snowball457 | 新增 | `src/backend/`、`src/frontend/`、`src/frontend-starter/`、`assignment3/` | 新增 FastAPI 后端、前端应用、类图与原型，按目录约定归档 | 作业三 |
| 2026-10-16 | snowball6657 | 合并 | PR #3 | 合并作业三交付物分支 | 作业三 |
| 2026-10-15 | Falcons_Group12 | 修改 | `README.md`、`CONTRIBUTING.md`、`assignment3/` | 按作业重构仓库结构，补充协作规范与作业三目录 | 基础设施 |
| 2026-10-11 | Falcons_Group12 | 新增 | `assignment2/` | 作业二博客、SRS V2.2、选题 PPT | 作业二 |

## 新增日志模板（复制这一行到表格最上方）

```markdown
| 2026-MM-DD | 你的GitHub用户名 | 新增/修改/删除 | `文件或目录` | 一句话说明改了什么、为什么 | 作业X |
```

## 示例

```markdown
| 2026-10-28 | example-user | 修改 | `assignment4/blog/` | 新增作业四博客的墨刀工具说明与原型链接 | 作业四 |
```
