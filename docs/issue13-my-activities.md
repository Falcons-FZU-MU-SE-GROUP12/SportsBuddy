# Issue #28 · 我的活动（My Activities）接真实后端走查 + 截图

Team Falcons（Group 12）· Sports Buddy · Beta Sprint B3（2026-11-30 ~ 12-13）

| 项 | 内容 |
|---|---|
| Issue | [#28 [Beta][FE/BE] Real-backend UI evidence and close #13 (my activities)](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28)（关闭 #13，3 点） |
| 页面 | P-10 我的局 `#/manage` |
| 接口 | `GET /activities/mine`（→ `{ organized, joined }`）、`DELETE /activities/{id}/join`、`POST /activities/{id}/cancel` |
| 走查后端 | 公网真实后端 `https://sportmate-backend.fastapicloud.dev`（后端 B3 联调已由 [于承昊](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28#issuecomment-7505224723) 完成并部署） |
| 演示账号 | `demo_org / demo_lisi / demo_wangwu`（密码 `demo123456`） |
| 建议提交 | `fix(manage): hide cancel button on finished activities (#28)` |

---

## 1. 走查结论与 AC 对照

| AC | 结论 | 证据 |
|---|---|---|
| Organized/joined tabs correct | ✅ 两个 tab 计数正确（demo_org：我发起 5 · 我报名 0；demo_lisi：我发起 0 · 我报名 2），默认落在「我发起的」，空态各有引导 | `issue28-organized-390.png`、`issue28-empty-390.png` + verify K 段 |
| Status and links correct | ✅ 状态徽标（可报名/已结束）正确；链接正确：开放场「看签到码」→管理页、结束/进行中「记录考勤」→考勤、报名侧「去签到/评价伙伴/详情/取消报名」各自跳对路由 | `issue28-joined-390.png` + verify K 段 |
| Screenshots + test evidence | ✅ 3 张公网后端截图 + `verify.mjs` K 段 14 项断言（197 项全过）+ 后端 `test_issue13_my_activities_acceptance.py` 通过 | 见下 |
| #13 closed | 🔄 由本 PR 合并后关闭（PR body 写 `Closes #13, Closes #28`） | — |

## 2. 走查发现并修复一个缺陷（DEF-06）

- **现象**：`demo_org` 的「我发起的」里，**已结束的活动仍显示「取消活动」按钮**（首版截图可见）。
- **根因**：`manage.js` 的 organizedRow 只对 `cancelled` 隐藏取消按钮，漏了 `finished`；
  后端 `cancel_activity` 会拒绝「已结束的活动不能取消」，点击只会得到一个错误提示。
- **修复**：取消按钮改为仅在 `open / full / ongoing` 时显示（finished / cancelled 均隐藏）。
- **回归**：`verify.mjs` K 段断言「取消/结束场不显示取消活动按钮」（`取消活动` 数量 = 2），197 项全过。
  修复后的截图见 `issue28-organized-390.png`（「上周羽毛球热身局 · 已结束」只剩「记录考勤 + 详情」）。

## 3. 运行截图（公网真实后端，`?api=https://sportmate-backend.fastapicloud.dev`）

| 截图 | 账号 / 视图 | 内容 |
|---|---|---|
| [issue28-organized-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue28-organized-390.png) | demo_org · 我发起的 | 5 场（4 开放 + 1 已结束），开放场「看签到码/详情/取消活动」，已结束「记录考勤/详情」 |
| [issue28-joined-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue28-joined-390.png) | demo_lisi · 我报名的 | 可报名场「去签到/详情/取消报名」+ 已结束场「评价伙伴/详情」 |
| [issue28-empty-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue28-empty-390.png) | demo_org · 我报名的 | 空态「还没有报名任何活动」+ 去找局 |

## 4. 自动化测试

```text
$ cd src/frontend && node tools/verify.mjs
...
J. DEF-05 运动图标 emoji 映射 ······  5 项通过
K. Issue #13 我的活动验收 ·········· 14 项通过
────────────────────────────────────────
全部通过：197 项检查
```

K 段覆盖：两个 tab 与计数、默认 tab、我发起的按状态给「看签到码/记录考勤/取消活动」、
我报名的按状态给「去签到/评价伙伴/取消报名」、临近开始标签、两个空态、取消/结束场无取消按钮。

后端（于承昊）B3 集成回归：`test_issue32_nlp_and_b2_b3_integration.py` + `test_issue13_my_activities_acceptance.py`
通过，公网后端 `demo_lisi` 实测 `organized: 0, joined: 2`。

## 5. 怎么复现

```powershell
# 前端（零依赖）
cd src/frontend
node tools/server.mjs     # http://127.0.0.1:5178/frontend/

# 走查公网真实后端（无需本地起后端）
#   http://127.0.0.1:5178/frontend/?mock=0&api=https://sportmate-backend.fastapicloud.dev#/manage
#   登录 demo_org / demo_lisi（密码 demo123456）

node tools/verify.mjs     # 197 项自检
```

## 6. 边界与说明

1. 走查只针对「我的活动」页；签到/评价/考勤的跳转目标页在 #11/#12/#14 各自验收。
2. 公网后端为免费实例，冷启动首请求会慢；前端 `main.js` 已预热 `/health`。
3. 后端 `mine.joined` 返回的是活动列表（不含本人报名状态字段），所以「我报名的」只展示活动状态
   徽标，不单独展示「我已签到/已到场」——如需展示需后端在 `mine` 里补本人注册状态，属范围外优化。
4. 截图脚本需在普通桌面环境跑（DSH 沙盒禁 Chromium 命名管道 IPC）。
