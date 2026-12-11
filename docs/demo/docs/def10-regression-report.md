# DEF-10 修复引入时区回归（P1，阻断）— 抓图时发现

**发现人**：何景豪（抓 DEF-10 演示图时对照断言发现）
**发现时间**：2026-12-11 19:04（GMT+8）
**影响代码**：`src/frontend/frontend/src/pages/activity.js:297-299`（李震浩 #39 前端改动）
**影响版本**：`main` @ 468fdea（#39 截图提交之后的所有版本）
**严重级别**：P1 —— 修复把"能取消"变成了"谁都取消不了"

---

## 1. 现象

用 `demo_lisi` 打开一场**明确还没开始**、且自己**已报名**的活动（公网活动 #2「今晚篮球半场 3v3」，页面显示"3 小时后开始 · 12-11 周五 21:40"）：

- 「我的参与状态」里只有 `已报名` + `去签到`
- **没有「取消报名」** —— 用户无法退掉任何一场还没开始的活动

而修复前（`before` 那组图）同一个活动是有「取消报名」的。也就是说：#39 修掉了"已结束还能取消"，但同时把"没开始也不能取消"一起修了。

## 2. 根因

```js
// activity.js（修复后的写法）
const canLeave =
  (d.status === ACT_STATUS.OPEN || d.status === ACT_STATUS.FULL) &&
  new Date(d.start_time).getTime() > Date.now()   // ← 这里
```

后端的时间是**不带时区后缀的 UTC 串**（`"2026-12-11T13:40:34.604149"`，实际是北京时间 21:40）。按 `shared/format.js` 开头的约定：

> 直接 `new Date(iso)` 会被浏览器当成本地时间，在中国会少显示 8 小时。
> 所以本项目【只允许】通过本文件的 `parseServerTime` / `fmtDateTime` 处理时间。

`new Date("2026-12-11T13:40:34.604149")` 被当成 **13:40 本地时间**（= 05:40 UTC），比当前 19:00 早了 5 个多小时 → 判断为"已开始" → `canLeave = false`。**所有活动都会早 8 小时"开始"**，于是所有未开始的活动都失去取消入口。

同一个函数里第 294 行的 `isLateCancelWindow(d.start_time)` 用的是 `parseServerTime`，是对的；只有这一行写裸 `new Date(...)`。

## 3. 修法（一行，已本地验证）

项目里本来就有现成的判断函数：

```js
// shared/format.js
export function hasStarted(startIso, now = Date.now()) {
  const d = parseServerTime(startIso)
  return d ? d.getTime() <= now : false
}
```

改成：

```diff
       const canLeave =
         (d.status === ACT_STATUS.OPEN || d.status === ACT_STATUS.FULL) &&
-        new Date(d.start_time).getTime() > Date.now()
+        !hasStarted(d.start_time)
```

`hasStarted` 已在 activity.js 第 27 行 import，无需新增依赖。补丁文件：`docs/patches/def10-timezone-regression.patch`。

## 4. 验证

| 状态 | 账号 | 活动 | 期望 | 实测（打完补丁） |
| --- | --- | --- | --- | --- |
| 已结束 `finished` | demo_lisi | #1 上周羽毛球热身局 | 无「取消报名」 | ✅ 无 |
| 未开始 `open` + 已报名 | demo_lisi | #4 明天下午羽毛球双打 | 有「取消报名」 | ✅ 有 |
| 已开始 `ongoing` + 已报名 | linhao（mock） | #109 今晚排球（进行中） | 无「取消报名」 | ✅ 无 |

证据：`def10/def10-check-after.json`（抓图脚本当场断言的输出）。

补丁前后对照还说明一件事：**"已结束"和"未开始"必须两个方向都验**，只验"已结束没有按钮"会把这种过度修复漏过去。建议 #39 的验收清单加一条"未开始 + 已报名 → 仍有入口"，测试用例可落成后端 `test_issue39_def10_leave_guard.py` 之外的前端断言（`tools/leave-visibility.mjs` 第二个用例就是它，但它用 `?mock=0` 连真后端时跑的是本地时间，未覆盖公网场景）。

## 5. 其它两个小问题（P3，未改）

1. **报名成功后弹层不自动关闭**：`activity.js` 的 `join()` 成功分支没有 `state.sheet = null`，而 `leave()` / `cancelActivity()` 都有。脚本抓"报名成功"时必须像用户一样点空白处才拍得到干净页面。
2. **相对时间跨天读数别扭**：`fmtRelative` 用 24 小时整除，23 小时前会显示"1 天后"。
