# Issue #38 · DEF-09 考勤全选无效（误判全员爽约）修复与真机验证

Team Falcons（Group 12）· Sports Buddy · Beta Sprint（2026-11-30 ~ 12-13）

| 项 | 内容 |
|---|---|
| Issue | [#38 [Beta][FE][P1] 管理页「全选到场」无效，提交会把全员记为爽约并扣分（DEF-09）](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/38) |
| 页面 | P-06 管理活动 `#/activity-manage/:id`（发起人考勤唯一入口） |
| 建议提交 | `fix(ui): stop restoreForm from reverting state-driven checkboxes (#38)` |
| 严重度 | P1：误操作把实际到场者记为爽约并扣 10 分，且无二次确认 |

---

## 1. 现象与根因

**现象**（真机复现，见 issue 描述）：点「全选到场」后按钮文案从 `确认考勤（0 人到场）` 变成
`（1 人到场）`——**state 变了**；但勾选框仍是空的，直接提交会发空名单 → 到场 0 人、爽约 N 人、
每人扣 10 分。

**根因**：`shared/ui.js` 的 `snapshotForm()` / `restoreForm()` 在每次重渲染后，用**渲染前**的
checkbox 快照回填 DOM：

```js
for (const [k, list] of Object.entries(snap.checks)) {
  for (const el of els) {
    const hit = list.find((x) => x.value === el.value)
    if (hit) el.checked = hit.checked   // 旧值 false 覆盖了新渲染的 checked
  }
}
```

而 `check-all` 是靠 `state.attended` 驱动 `checked` 重渲染的，于是被这层「保护用户输入」逻辑反向覆盖。
**同一根因还波及**活动列表 / 找局的「只看还有空位」勾选框（点击后视觉不随 state 变）。

## 2. 修法（最小改动）

1. `shared/ui.js`：`snapshotForm()` 跳过带 `data-state="1"` 的元素（不记录、也就不回填）。
2. 给三处由 state 驱动的 checkbox 加 `data-state="1"`：
   - `shared/components.js` 的 `memberRow` 考勤勾选框（`name="attended"`）
   - `pages/activities.js` 的「只看还有空位」
   - `pages/discover.js` 的「只看还有空位」

`check-all` / `check-none` 保持「改 state → rerender」不变（这本身就是"以 state 为准"）。

## 3. 真机验证（CDP 无头 Edge，本地真实后端）

`tools/check-def09.mjs` 驱动：登录组织者 → 管理页 → 点「全选到场」→ 断言 DOM 勾选数与按钮文案。

```text
点击前     {"checked":0, "total":3, "btn":"全选到场"}
点击全选后 {"checked":3, "total":3, "btn":"确认考勤（3 人到场）"}
```

- 修复后：点「全选到场」→ 3 个勾选框全部真的勾上，提交按钮变为 `确认考勤（3 人到场）`。
- 截图：[issue38-def09-after-checkall.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue38-def09-after-checkall.png)
- 造数脚本 `tools/seed-def09.mjs`（组织者 + 3 报名者、活动已满员、考勤未记录）可复现。

## 4. 自动化测试

`verify.mjs` 新增 M 段 10 项断言（207 → **217 项全部通过**）：

```text
M. DEF-09 考勤全选/全不选与 state 驱动 checkbox（#38）
  ✓ M 考勤勾选框带 data-state="1"
  ✓ M memberRow checked 由参数驱动（true 勾、false 不勾）
  ✓ M 活动列表勾选框带 data-state
  ✓ M 找局勾选框带 data-state
  ✓ M ui.js snapshotForm 跳过 data-state 元素
  ✓ M 列表取消勾选后 view 无 checked
  ✓ M 列表重新勾选后 view 有 checked
  ✓ M 找局取消勾选后 view 无 checked
  ✓ M 全选到场后渲染 checked 数 == 参与人数
  ✓ M 全不选后渲染 checked 数 == 0
────────────────────────────────────────
全部通过：217 项检查
```

## 5. 复现

```powershell
# 后端（Python 3.11+）
cd src/backend
py -m uvicorn main:app --port 8000

# 前端（零依赖）
cd src/frontend
node tools/server.mjs
node tools/seed-def09.mjs      # 组织者 + 3 报名者，活动已满员
node tools/verify.mjs          # 217 项自检

# 真机验证（普通桌面环境；DSH 沙盒禁 Chromium 命名管道 IPC）
node tools/check-def09.mjs --base="http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8000" `
  --id=1 --token=<组织者token，见 tools/seed-def09.json> --out=../docs/shots/issue38-def09-after-checkall.png
```

## 6. 边界与说明

1. 修复只改前端快照/回填逻辑，未动后端；`record_attendance` 行为不变（仍以提交名单为准）。
2. 测试组请复跑 `check-1228.ps1`（原复现脚本）确认 `input[name=attended]:checked` 数量 == 总数。
3. DEF-10（#39，已结束活动仍可取消报名）是另一条线（李震浩/何景豪 + 后端 `leave_activity` 校验），
   与本次 DEF-09 同属考勤/报名链路，合并后建议一起回归。
