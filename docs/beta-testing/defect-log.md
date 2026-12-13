# 缺陷台账（DEF）

> 测试组维护。每天冲刺日志的「缺陷动态」和 12/13 总结博客的 3.2 都从这里取数。
> 状态只有四种：`待修` → `已修待验` → `已关闭`；以及 `遗留（附原因）`。

## 一、当前台账

| 编号 | 标题 | 严重度 | 状态 | 证据 / 复现 | 修复位置 |
| --- | --- | --- | --- | --- | --- |
| DEF-01 | 并发报名导致超员（容量 2 的活动被报进 3 人） | 高 | 已关闭 | `src/backend/tools/race_probe.py`，exit 0 = 守住 | Alpha 11/26 修复：SQLite `BEGIN IMMEDIATE` + 锁内重读人数 |
| DEF-02 | 筛选「今天」查不出当天活动 | 中 | **已关闭（前后端双端修复）** | #7 验收 G 段；后端实测 `GET /activities?date_from=...&date_to=...` 已生效；12/13 复核实测 12/01–12/02 → 0 条、12/13–12/14 → 1 条 | 前端统一发 naive UTC（`toBackendUtc()`）；后端 `routers.py` + `services.py` 已将 `date_from`/`date_to` 归一化后下推至 SQL `WHERE`（`services.py` L377–383） |
| DEF-03 | 快速连点筛选，旧响应覆盖新结果 | 中 | 已关闭 | #7 受控时序回归 | 前端 `state.reqId` 请求令牌，过期响应丢弃 |
| DEF-04 | 发起人被系统自动记为"已到场" | 中 | 已关闭 | `8ce3f13`（11-28） | 考勤只记参与者，发起人需手工勾 |
| DEF-05 | 运动图标渲染成英文键名（卡片显示 `badminton 羽毛球`） | 低（观感） | **已关闭** | PR `#25` 合入 `main`（`1c582f3`），`verify.mjs` 当前 **207** 项全过（Day 1 为 197，Day 2 新增 B8 L 段 10 项），12/09 公网前端实测图标已显示 emoji | `store.js` 新增 `SPORT_EMOJI` + `sportEmoji()`，四处统一映射 |
| DEF-06 | 公网后端无实例（B5 原先只有部署配置） | 高 | **已关闭** | 2026-12-08 / 12-09 / 12-10 / 12-11 复测 `https://sportmate-backend.fastapicloud.dev/health` → **200**，`database=ok`、`auto_seed=true`、`counts={sports:10,users:3,activities:5}`；Day 4 最新部署 `b848f88e` 含 DEF-10 后端 409 防护及 B7/B8 全链路生效 | 提交 `55a8c23` / `d410c08` / Day 3–4 部署至 FastAPI Cloud，证据见 `public-smoke-2026-12-08.md`～`2026-12-11.md` |
| DEF-07 | 前端未公网托管（B6 #31 原仅完成 API base 可配置） | 中 | **已关闭** | 2026-12-08/09 GitHub Pages 上线并实测 HTTP 200：`https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/`，跨域登录与活动列表均通过 | 提交 `73ccf75`、`56bddb8`、`3ad59b6`，证据见 `docs/deploy-frontend-pages.md` 与 `issue35-public-frontend-live-2026-12-09.png` |
| DEF-08 | `index.html` 默认指向公网后端导致本地开发/本地 E2E 若不传 `?api=` 会打到公网库 | 中 | **已关闭（文档+工具双护栏）** | `e802d35` 修复 `e2e.mjs` URL 拼接并强制本地 E2E 注入 `?api=http://127.0.0.1:8000`；`README.md` 与 `docs/DEMO.md` 已醒目标注本地覆写与 `?mock=1` 兜底 | `src/frontend/tools/e2e.mjs`、`README.md`、`docs/DEMO.md` |
| DEF-09 | 管理页「全选到场」点了没反应：按钮文案变「确认考勤（1 人到场）」，但勾选框仍为空，直接提交把全员记为爽约、每人扣 10 分（实测 80→70） | 高 | **已关闭**（PR #40 合入 `233e498`；verify M 段 **217**；真机截图 `issue38-def09-after-checkall.png`；**关闭后复验 2026-12-12 @`95b5fdf`：全选勾选 1/1、提交「到场 1 人、爽约 0 人」，15/15 全绿**） | 2026-12-10 真机：`docs/shots/issue12-verify-2026-12-10/check.txt`，探针显示点击已到达 `check-all`、DOM 有 `<input checked="">` 但 `input.checked === false`；2026-12-11 在 `2c8eed5` 复跑：`docs/shots/issue38-verify-2026-12-11/check.txt`，勾选 `0/1`（200/600/1200ms 三档均 0），且 `git diff a50cb46..2c8eed5 -- src/frontend/frontend/src/shared/ui.js` 为空 | 根因 `src/frontend/frontend/src/shared/ui.js` 的 `restoreForm()` 用渲染前快照回填 checkbox，覆盖 state 驱动的 `checked`；影响 `activity-manage.js` 的 `check-all` / `check-none` |
| DEF-10 | 已结束活动仍显示「取消报名」，点击真的取消成功并扣 2 分，提示「距开始不足 2 小时」与实际（已结束约 2 小时）矛盾 | 高 | **已关闭**（PR #41 合入 `1e36aa4`；后端 409、前端按状态隐藏；部署 `b848f88e`，终版部署 `1a7a8b46`；**关闭后复验 2026-12-12 @`95b5fdf`：已结束 409、信用分 80→80、进行中 409、未开始 200，15/15 全绿**） | 2026-12-10 复现：`docs/shots/issue28-verify-2026-12-10/04b-finished-cancel-attempt.png`（信用分 82→80，参与者 1/6→0/6）。2026-12-11 `2c8eed5` 验收：已结束 409、进行中 409、信用分 80→80 不变、未开始 API 200；`#28` 已结束详情无按钮。证据：`docs/shots/issue39-verify-2026-12-11/check.txt`、`docs/test-logs-2026-12-11/` | 前端 `pages/activity.js:312` 无条件渲染按钮；后端 `services.py` 的 `leave_activity()` 缺 `finished/cancelled` 与"已开始"校验，且 `within_window` 对已开始场次恒为真。修复后前端新条件用 `new Date()` 解析 naive UTC，产生 DEF-11 |
| DEF-11 | 未开始（`open`）且已报名的活动不显示「取消报名」：距开始不足 8 小时即被判成"已开始" | 高 | **已关闭**（PR #41 合入 `1e36aa4`；改用 `hasStarted()` 判断取消入口；**关闭后复验 2026-12-12 @`95b5fdf`：未开始详情「取消报名」回归 PASS，15/15 全绿**） | `2c8eed5` 真机：`docs/shots/issue39-verify-2026-12-11/05-open-detail-has-cancel.png`（应有按钮，实际无）；活动 3 `status=open`、`start_time=2026-12-11 19:58:34`（naive UTC，+5h），而 `new Date('2026-12-11T19:58:35')` 在 +8 下解析为 `11:58:35Z`（过去） | `src/frontend/frontend/src/pages/activity.js:298` 的 `new Date(d.start_time).getTime() > Date.now()` 违反 `shared/format.js` 的"时间只允许走 `parseServerTime`"约定；改用 `parseServerTime()` 或 `hasStarted()` 即可 |

> 注：2026-12-11 晚 PR #40、#41 已合入 `main`（`233e498`、`1e36aa4`）：**DEF-09 / DEF-10 / DEF-11 均已修复并关闭**；DEF-01～08 此前已关闭。当前 Beta 仅剩 B9 调研（#34）待收口。DEF-11 修复已于 2026-12-12 随 `95b5fdf` 部署上线（Deployment `1a7a8b46`，Pages 8/8 资源 200，见 `public-smoke-2026-12-12.md`），无需再部署。2026-12-12 测试侧在 `95b5fdf` 完成**关闭后复验**：`check-1228` **15/15**、pytest **181**、verify **217**、E2E **9/9**（`docs/test-logs-2026-12-12/`、`docs/shots/issue38-42-verify-2026-12-12/check.txt`）。

## 二、口径类问题（归 #35 文档同步）

| 编号 | 现象 | 影响 | 处理与状态 |
| --- | --- | --- | --- |
| DOC-01 | 后端/前端用例数多处不一致（旧 README 写 76 / 129） | 博客数据被质疑 | **已同步（#35 / 终版复核）**：`README.md`、`src/backend/README.md` 统一更新为当前 `main` 实测值（后端 `pytest` **183** = 12/12 终版基线 181 + 12/13 B7 晚间草稿修复 2 项；前端 `verify` **222** = 12/12 终版基线 217 + 12/13 N 段草稿与跨平台 E2E 守卫 5 项、`ruff` **0**、E2E **9/9**） |
| DOC-02 | 信用分：SRS V3.1 写初始 100 / 临期 −5，实现是 80 / +2 / −10 / −2 | 答辩被追问 | **已同步（#35）**：新增权威对齐文档 `docs/srs-credit-rules-sync.md` 与 `assignment3/srs/README.md` 勘误说明，并在 `README.md` / `src/backend/README.md` 显式引用 |
| DOC-03 | `requirements.txt` 钉 `pydantic==2.10.4`，Python 3.14 无预编译轮子 | 新同学环境搭不起来 | **已同步（#35）**：新增 `src/backend/.python-version`（3.12），并在 `README.md`、`src/backend/README.md`、`docs/DEMO.md` 写明 Python 3.14 改用 `pydantic>=2.12.5` |

## 三、登记规则

1. 编号连续，`DEF-06` 起接着编，不复用。
2. 每条必须带**可复现**：命令、或点击路径、或截图文件名。写不出复现步骤的，不算缺陷，算"待确认"。
3. 修完不自动关闭：必须由测试复跑一次，贴结果，才从 `已修待验` 改成 `已关闭`。
4. 遗留的要写原因和影响面（若后续新增遗留缺陷需注明触发条件与影响面；例：DEF-02 曾记「后端未下推」，12/13 实测已下推，文档口径须及时更正）。
