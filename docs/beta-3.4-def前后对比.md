# Beta 冲刺总结 3.4 · DEF-09/10/11 修复前后对比 + 响应式复测

> 责任人：李昊泽（DEF 前后对比）/ 李震浩（响应式复测）；汇总进「Beta 冲刺总结」3.4 功能演示。
> 截图均为真实运行（本地 FastAPI + `?mock=0`），修复前用同一份代码临时回退对应修复复现。

## 一、DEF-09 管理页「全选到场」无效

| 修复前 | 修复后 |
|---|---|
| [issue38-def09-BEFORE-checkall.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def09-BEFORE-checkall.png) | [issue38-def09-after-checkall.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def09-after-checkall.png) |

- **修复前**：点「全选到场」后按钮变成「确认考勤（3 人到场）」，但 3 个勾选框仍是空的（CDP 断言 `checked=0`），提交会把 3 人全记爽约。
- **修复后**：3 个勾选框全部勾上（`checked=3`），提交名单与界面一致。
- 根因：`ui.js` 的 `restoreForm` 用渲染前快照回填 checkbox，覆盖了 state 驱动的勾选。

## 二、DEF-10 已结束活动仍可「取消报名」

| 修复前 | 修复后 |
|---|---|
| [issue38-def10-BEFORE-finished-detail.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def10-BEFORE-finished-detail.png) | [issue38-def10-finished-detail.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def10-finished-detail.png) |

- **修复前**：已结束活动的「我的参与状态」里仍出现「取消报名」，点下去能抹掉报名记录并误扣 2 分。
- **修复后**：只保留「评价同场伙伴」，**无**「取消报名」；后端同时校验返回 409「活动已结束，无法取消报名」。
- 根因：取消入口缺状态判断（`open/full` 且未开始才允许取消）。

## 三、DEF-11 8 小时内未开始场次看不到「取消报名」

| 修复前 | 修复后 |
|---|---|
| [issue38-def11-BEFORE-3h-detail.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def11-BEFORE-3h-detail.png) | [issue38-def11-3h-detail.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def11-3h-detail.png) |

- **修复前**：3 小时后开始的活动，详情页只有「去签到」，**没有**「取消报名」（naive UTC 被 `new Date` 当本地时间，整体偏 8 小时，被误判为已开始）。
- **修复后**：正常出现「取消报名」，且因距开始 >2h 不显示扣分警告。
- 对比：`issue38-def11-30m-detail.png`（30 分钟后开始）显示「取消报名」+「距开始不足 2 小时会扣 2 分」。
- 根因：时间解析统一走 `format.js` 的 `parseServerTime`（补 `Z` 按 UTC 解析）。

## 四、响应式复测（活动列表，320/390/768/1280）

| 320px | 390px | 768px | 1280px |
|---|---|---|---|
| [list-320.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/beta-responsive/list-320.png) | [list-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/beta-responsive/list-390.png) | [list-768.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/beta-responsive/list-768.png) | [list-1280.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/beta-responsive/list-1280.png) |

四档宽度下筛选芯片、活动卡片、底部 Tab 均正常，无横向溢出；桌面宽度下内容居中（max-width 约束）。

## 五、复核结论

- `node tools/verify.mjs` → **217 项全部通过**（含 DEF-09 的 M 段 10 项）
- 三个缺陷对应 Issue #38 / #39 / #42 均已关闭
- 复现脚本：`tools/seed-def09.mjs`、`tools/seed-def1011.mjs`、`tools/check-def09.mjs`
