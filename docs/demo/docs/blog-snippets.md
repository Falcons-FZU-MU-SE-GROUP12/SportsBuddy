# 博客可用段落（12/11 冲刺日志 + 12/13 Beta 总结）

> 复制到 CSDN 后把图片换成上传后的直链即可。图注已经写好，别再自己编，口径要对得上素材包。

---

## 一、12/11 冲刺日志 · 何景豪的个人进展表

| 学号/姓名 | 完成任务 | 花费时间 | 预计剩余时间 | 问题/困难 | 下一步任务 |
| --- | --- | --- | --- | --- | --- |
| 何景豪 | DEF-10（#39）证据链：修复前/后对照截图 4 张 + 对比图 + 演示 GIF；功能演示素材包（12 张流程截图、12 宫格总览、流程 GIF、2 张 16:9 PPT 图）；抓图脚本 `capture-demo.mjs` + 合成脚本 `build-assets.py` | 4.5h | 1h（12/12 补拍签到/考勤，12/13 出 PPT 定稿） | ① 公网数据里没有"进行中"的活动，这一态只能用离线数据；② 抓到一半发现 #39 的前端改动把"未开始"也判成"已开始"，见下 | 12/12 用同一套脚本补拍调研截图；12/13 按答辩 PPT 重新裁图 |

> 说明：素材全部落在 `docs/demo/`，脚本可一键重拍，后面两天不用再手工截图。

---

## 二、DEF-10（#39）证据段（可直接贴到日志的"测试/其他成果"）

> 对应扣分项：测试/其他成果截图（缺 −2 分）。

这次 DEF-10 的证据不再给几张"看起来没问题"的截图，而是**同一账号、同一后端、同一场活动的前后对拍**。

**修复前**（把前端状态判断回退成"无条件渲染"后重拍）：活动已经结束，`我的参与状态` 里仍然给着「取消报名」——点下去就是"取消成功 + 扣 2 分"，等于允许事后抹掉报名记录。

![图 1 修复前：已结束活动仍可取消报名](def10/01-before-finished-has-cancel.png)

**修复后**：`finished` 且已开始的活动不再渲染入口，整块只剩「评价同场伙伴」。

![图 2 修复后：已结束活动没有取消入口](def10/02-after-finished-no-cancel.png)

**对照（防止过度修复）**：还没开始、且我已经报名的活动，必须**保留**「取消报名」——这是这次抓图才暴露出来的问题，见第三节。

![图 3 对照：未开始且已报名仍保留取消入口](def10/03-after-upcoming-has-cancel.png)

三张图并排看：

![图 4 三联对比](def10/05-before-after-compare.png)

抓图脚本当场打印断言（`def10/def10-check-after.json`）：

```json
{
  "backend": "https://sportmate-backend.fastapicloud.dev",
  "mode": "current(修复后)",
  "hasLeaveButton": { "upcomingJoined": true, "finished": false, "ongoing": null }
}
```

GIF 版本（博客里比静态图直观）：

![图 5 DEF-10 前后对照动图](def10/def10-demo.gif)

---

## 三、顺手抓出来的回归（写进日志，答辩会被夸）

抓"对照"那张图时，我按预期去点未开始活动的「取消报名」，结果**按钮不在**。查下来是 #39 的前端改动用了 `new Date(d.start_time) > Date.now()`：后端时间是不带时区的 UTC 串，`new Date` 会按本地时区解析，**整整早 8 小时**，于是所有"未开始"的活动都被判成"已开始"。

一句话总结：**修"已结束还能取消"的时候，把"还没开始也不能取消"一起修了。**

项目里本来就有 `hasStarted()`（走 `parseServerTime`），改成 `!hasStarted(d.start_time)` 即可。补丁与复现步骤：`docs/demo/docs/def10-regression-report.md`。

> 这条比截图本身更值钱：说明我们的缺陷验收是**双向**的——既要证明"该藏的藏了"，也要证明"该留的还在"。

---

## 四、PM Report · 「最新项目演示」（可直接贴）

> 对应扣分项：最新项目演示截图/GIF/视频（缺 −2 分）。

本轮演示在**公网实例**上跑完整个闭环：找局 → 一句话匹配 → 活动列表 → 详情 → 报名 → 已结束活动 → 评价 → 我的局 → 通知中心 → 我的。

- 前端：`https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/`
- 后端：`https://sportmate-backend.fastapicloud.dev`（`/health`、`/docs`）
- 演示账号：`demo_lisi / demo123456`

![图 6 功能演示总览（12 个关键界面）](flow/flow-contact-sheet.png)

流程 GIF（每帧带字幕，可直接插在博客开头）：

![图 7 完整用户旅程](flow/flow-full-journey.gif)

---

## 五、Beta 冲刺总结 3.4「功能演示」用段（12/13）

按功能逐条给证据，每条一句"能做什么"：

| 功能 | 证据 | 说明 |
| --- | --- | --- |
| 一句话找局 | `flow/flow-02.png` | 自然语言解析出项目/校区/水平，返回带"理由"的排序结果 |
| 活动列表 | `flow/flow-03.png` | 项目、校区、水平、时间四组筛选 + 只显示可报名 |
| 活动详情 | `flow/flow-04.png` | 时间地点人数费用一屏看完，状态标签区分可报名/进行中/已结束 |
| 报名 | `flow/flow-05.png` `flow/flow-06.png` | 报名可留言；成功后参与状态与余位实时更新 |
| DEF-10 修复 | `def10/05-before-after-compare.png` | 已结束不再有取消入口；未开始仍可取消 |
| 评价 | `flow/flow-08.png` | 结束后给同场伙伴打星级 + 标签 |
| 我的局 | `flow/flow-09.png` | 我发起的 / 我报名的 两个视角 |
| 通知中心 | `flow/flow-10.png` | 开场提醒聚合，顶栏红点计数 |
| 签到 / 考勤 | `extra-mock/mock-01-checkin.png` `mock-04-manage-attendance.png` | 签到码 / 定位两种方式；发起人可记录考勤 |

---

## 六、图注清单（照抄即可，别改数字）

| 图 | 文件 | 图注 |
| --- | --- | --- |
| 1 | `def10/01-before-finished-has-cancel.png` | 图 1 修复前：已结束活动仍渲染「取消报名」，点下去扣 2 分 |
| 2 | `def10/02-after-finished-no-cancel.png` | 图 2 修复后：已结束活动不再提供取消入口 |
| 3 | `def10/03-after-upcoming-has-cancel.png` | 图 3 对照：未开始且已报名，仍保留「取消报名」 |
| 4 | `def10/05-before-after-compare.png` | 图 4 DEF-10 修复前后三联对比（同一账号、同一公网后端） |
| 5 | `def10/def10-demo.gif` | 图 5 修复前 → 修复后 → 对照 |
| 6 | `flow/flow-contact-sheet.png` | 图 6 功能演示总览：12 个关键界面 |
| 7 | `flow/flow-full-journey.gif` | 图 7 完整用户旅程：从一句话找局到评价 |
| 8 | `ppt/slide-def10.png` | 图 8 答辩用一页讲完 DEF-10 |

---

## 七、发博客前的 30 秒自查

- [ ] 图注和正文的说法一致（"修复后没有入口" ≠ "修复后不能取消"）
- [ ] DEF-10 的"修复前"写清是**代码回退复现**，不是历史线上事故
- [ ] 离线数据的两张图（评价、签到/考勤）标了"离线示意数据"
- [ ] commit / Issue 链接：#39 `https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39`
- [ ] 合集索引贴里的本篇链接已更新
