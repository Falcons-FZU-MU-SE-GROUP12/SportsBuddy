# Beta 回归报告 · 2026-12-10（Day 2）

- 被测版本：`b17000a`（当日 main 依次为 `a764052` → `27bc0e4` → `b17000a`；`27bc0e4` 含队友 4 个提交，`b17000a` 为测试侧本次证据提交）
- 回归范围：后端 169 项、ruff、并发探针、前端 207 项、真实浏览器 E2E 9 步
- 附加：`#12` / `#28` 待补测的两条真机场景（此前无任何自动化断言与截图）
- 原始记录：`../test-logs-2026-12-10/`、`../shots/issue12-verify-2026-12-10/`、`../shots/issue28-verify-2026-12-10/`

## 一、回归结果：全绿

| 检查项 | 结果 |
| --- | --- |
| `pytest -q` | **169 passed / 0 failed / 0 error**（20.97s） |
| `ruff check .` | All checks passed |
| `race_probe.py` | exit 0，未复现超员 |
| `verify.mjs` | **207/207** |
| `e2e.mjs` | **9/9 步**，11 张截图 |

后端从 151 涨到 169：`27bc0e4` 带来 13 条队友用例（B7 降级、B8 边界、状态筛选），本次再补 5 条 `/match/parse` 响应契约（reason 结构、分值有序、limit/count 一致、draft 字段、长度边界）。前端 207 与 E2E 9/9 未变，因为这一批没有改前端。

## 二、`#12` 考勤提示：补测通过

`submitAttendance()` 的写法是 `await load()` 之后再 `flash()`，而 `load()` 开头会 `clearFlash()`。真机验证：

1. 进行中场次，组织者勾选到场人员 → 点「确认考勤」
2. 页面出现 `考勤已提交：到场 1 人，爽约 0 人（<昵称> +2）`
3. **等 1.8 秒再读页面，提示仍在**

证据：`../shots/issue12-verify-2026-12-10/02-attendance-flash.png`、`03-attendance-flash-persist.png`。

## 三、DEF-09：管理页「全选到场」无效（高）

**现象**：点「全选到场」后按钮文案变成 `确认考勤（1 人到场）`，但人员勾选框仍为空；此时提交等于把全员记为爽约，每人扣 10 分。实测报名者信用分 80 → 70。

**根因**：`src/frontend/frontend/src/shared/ui.js:48-53` 的 `restoreForm()` 在每次重渲染后用**渲染前**的快照回填 checkbox（`el.checked = hit.checked`），把 `state.attended` 驱动出来的 `checked` 又盖回去了。`activity-manage.js` 的 `check-all` / `check-none` 依赖 state 驱动勾选，因此必然被覆盖。

**证据链**：探针显示点击确实到达 `data-action="check-all"`、DOM 上有 `<input ... checked="">`，但 `input.checked === false`；提交结果为 `到场 0 人，爽约 1 人`。

**建议修法**：给由 state 控制的 checkbox 加标记（如 `data-state="1"`），`snapshotForm()` 跳过；或只恢复当前焦点控件，不做全量回填。

## 四、DEF-10：已结束活动仍可「取消报名」并扣分（高）

**现象**：活动 12:39–14:39 已结束，16:40 打开详情仍显示「取消报名」；点确认后提示 `已取消报名。距离开始不足 2 小时，信用分被扣了 2 分。`，信用分 82 → 80，参与者 1/6 → 0/6。

**根因（前后端各一处）**：

1. 前端 `pages/activity.js:312` 在 `isJoined` 分支无条件渲染「取消报名」，没有判断 `d.status` 与开始时间。
2. 后端 `services.py:641 leave_activity()` 只挡 `attended / no_show`，缺 `finished / cancelled` 与"已开始"校验；且 `within_window = utcnow() > start_time - 2h` 对已开始场次恒为真，因此必然按"临期取消"扣 2 分。

**建议修法**：

- 前端：仅 `d.status === 'open' && start_time > now` 时渲染按钮，否则显示「活动已结束」。
- 后端（必须）：`leave_activity()` 开头补 `if activity.status in (finished, cancelled) or utcnow() >= activity.start_time: raise ServiceError("活动已开始或已结束，无法取消报名")`。
- 文案：`within_window` 只应在开始前成立；已开始的场次不应出现"距开始不足 2 小时"。

## 五、结论

1. 主流程回归没有退化：169 / 207 / 9-9 / ruff 0，后端用例数从 151 增至 169（队友 13 条 + 本次 5 条），无失败。
2. 两条补测拉出两个**影响信用分**的缺陷（DEF-09、DEF-10），都在"组织者记录考勤 / 报名者退出"这一条链上，优先级高于观感类问题。
3. 修复后需复跑 `check-1228.ps1`：DEF-09 的断言是「全选后 `input[name=attended]:checked` 数量 == 勾选框总数」，DEF-10 的断言是「已结束活动详情无 `取消报名`，且 `/me` 的信用分不变」。

