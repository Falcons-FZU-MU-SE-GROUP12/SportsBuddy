# Issue #11–#14 前端真实后端 UI 证据 + DEF-05 修复

Team Falcons（Group 12）· Sports Buddy · Alpha Sprint 收尾（2026-11-29）

> 对应组长反馈的三点：① #11–#14 缺真实后端 UI 证据；② DEF-05 活动卡片图标显示英文键名；
> ③ SRS 信用分口径落后。本文件覆盖前两项，第三项见文末说明。
> 截图引用 GitHub 绝对地址，需先把 `docs/shots/` 下的 PNG 推上 main。

---

## 1. 四个页面的真实后端运行截图（全部 `?mock=0`，请求打到 127.0.0.1:8000）

| 页面 | Issue | 截图 | 内容 |
|---|---|---|---|
| 签到 P-07 | #11 | [issue11-checkin-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue11-checkin-390.png) | 我的状态「已报名」（来自真实 `GET /activities/2`）+ 方式一 4 位签到码输入 + 方式二 定位签到 |
| 活动管理 P-06 | #12 | [issue12-manage-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue12-manage-390.png) | 发起人视角：签到码 8-7-6-9、到场情况列表（成员A/B 已到场、成员C 爽约、发起人 已到场）、全选/全不选/重新提交考勤 |
| 我的局 P-10 | #13 | [issue13-mine-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue13-mine-390.png)、[issue13-organized-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue13-organized-390.png) | 「我报名的」（羽毛球→去签到/取消报名、篮球→评价伙伴）与「我发起的」（看签到码/记录考勤/取消活动）两个 tab |
| 评价 P-08 | #14 | [issue14-review-390.png](https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/issue14-review-390.png) | 已到场对象（成员B、发起人A）各一张星级+标签+评论卡片；爽约的成员C 显示「本次不可评价」 |

造数脚本 `tools/seed1114.mjs`（4 用户 + 2 活动）可复现以上所有状态；考勤实扣分证据：
`actA 考勤 {"1":+2,"4":-10}`（发起人 +2、爽约成员C −10，成员A/B 已在签到时 +2、考勤不重复计分）。

## 2. DEF-05 修复：运动图标显示英文键名

- **根因**：后端 `/sports` 的 `icon` 是英文键名（`basketball`、`badminton`…），前端 `sportIconOf`
  直接返回它；卡片和筛选芯片因此显示 "badminton 羽毛球" 而不是 🏸。
- **修法**（`store.js`）：新增 `SPORT_EMOJI` 映射 + `sportEmoji()`——英文键名→emoji、已是 emoji 的原样透传、
  未知的给兜底 🤸；列表 / 发起 / 找局 / 我的 四处芯片统一改走 `sportEmoji`。
- **回归**：`verify.mjs` 新增 J 段 5 项断言，总数 **178 → 183 项全部通过**。

## 3. 自动化测试

```text
$ cd src/frontend && node tools/verify.mjs
...
I. Issue #8 活动详情验收 ·········· 17 项通过
J. DEF-05 运动图标 emoji 映射 ······  5 项通过
────────────────────────────────────────
全部通过：183 项检查
```

## 4. SRS 信用分口径（组长第 ③ 点）

SRS 文档（`assignment3/srs/需求规格说明书V3.1.docx`）仍写「初始 100、临期取消 −5」，
实现与后端 `config.py` 一致的是：

| 项 | 实现值 |
|---|---|
| 新账号初始信用分 | **80** |
| 签到成功 | **+2** |
| 爽约 | **−10** |
| 临近开始（<2h）取消 | **−2** |
| 分数范围 | **[0, 100]**（截断） |
| 报名门槛 | **< 60 分不可报名** |

前端常量已在 Issue #9 对齐并加 H0 断言防漂移；SRS 那句文字需文档负责人同步改一下（建议直接引用
`src/backend/config.py` 的 `RELIABILITY_*` 常量值）。

---

*证据说明：截图均为真实后端 `?mock=0` 下截取，页面脚本打印的请求全部打到 `127.0.0.1:8000`；
`tools/verify.mjs` 183 项自检、后端 `pytest` 54 项全过。*
