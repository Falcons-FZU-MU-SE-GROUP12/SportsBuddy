# SportsBuddy · 演示素材包（Beta · 2026-12-11）

> 何景豪 / 前端组 · 对应今日任务：**DEF-10 截图 / GIF；功能演示素材包**
> 分支：`main`（本地 2026-12-11 18:56 快照）· 抓图时间：**2026-12-11 19:03–19:15（GMT+8）**

这套素材的目的只有一个：**让写博客、做 PPT、上台演示的人不用再截图**——图已经按统一口径拍好、标好、压缩好，直接拖进 CSDN / PPT 即可。

---

## 1. 一眼看懂目录

| 目录 / 文件 | 是什么 | 主要用在哪 |
| --- | --- | --- |
| `def10/01-before-finished-has-cancel.png` | **修复前**：已结束活动仍渲染「取消报名」 | Beta 日志 · DEF-10 证据 |
| `def10/02-after-finished-no-cancel.png` | **修复后**：已结束活动没有取消入口 | Beta 日志 · DEF-10 证据 |
| `def10/03-after-upcoming-has-cancel.png` | **对照**：未开始且已报名，仍保留「取消报名」 | 证明"没误伤"，答辩必讲 |
| `def10/04-leave-confirm-sheet.png` | 取消报名确认弹层（临期会提示扣 2 分） | 说明信用分口径 |
| `def10/05-before-after-compare.png` | **三联标注对比图**（带红/绿框） | 博客首图、PPT 一页讲完 |
| `def10/def10-demo.gif` | 修复前 → 修复后 → 对照，3 帧动图 | 博客正文（比静态图更有说服力） |
| `def10/def10-check-*.json` | 抓图时脚本打印的断言结果 | 可贴进日志当"证据出处" |
| `flow/flow-01..12.png` | 完整用户旅程 12 张（统一说明栏） | 博客正文、Beta 总结 3.4 |
| `flow/flow-contact-sheet.png` | **12 宫格总览图** | PM Report「最新项目演示」一张就够 |
| `flow/flow-full-journey.gif` | 12 帧流程 GIF（每帧带字幕，621 KB） | 博客开头、演示视频替代品 |
| `extra-mock/*.png` | 签到、考勤管理、发起活动等（离线示意数据） | 补充功能清单 |
| `ppt/slide-def10.png` | 1600×900 一页讲完 DEF-10 | 答辩 PPT 直接插 |
| `ppt/slide-feature-overview.png` | 1600×900 功能全景 | 答辩 PPT 直接插 |
| `docs/blog-snippets.md` | **可直接粘贴**的博客段落 + 图注 | 12/11 冲刺日志、Beta 总结 |
| `docs/demo-script.md` | 5 分钟 / 3 分钟演示台词 + 问答 + 彩排清单 | 课堂演示与答辩 |
| `docs/def10-regression-report.md` | **抓图时发现的新回归**：时区判断写错 | 给李震浩 / 王少杰过目 |
| `docs/patches/def10-timezone-regression.patch` | 一行补丁（已本地验证） | 提交时一起带上 |
| `tools/` | 抓图器 + 合成器 + 一键脚本 | 下次（12/12、12/13）重拍用 |

---

## 2. 抓图口径（写进日志里会显得很专业）

| 项 | 口径 |
| --- | --- |
| 视口 | 390×844（iPhone 12/13 逻辑像素），`deviceScaleFactor=2` → 输出 780×1688 |
| 浏览器 | Edge 158 Headless（`--headless=new`）+ Chrome DevTools Protocol 逐帧截图 |
| 前端 | 仓库 `main` 分支静态服务 `node tools/server.mjs 5178` |
| 后端 | 公网实例 `https://sportmate-backend.fastapicloud.dev`（不写 mock） |
| 账号 | `demo_lisi` / `demo123456`（演示种子数据） |
| 离线数据 | `?mock=1`，账号 `linhao` / `secret123`（仅用于签到、考勤、评价等公网数据里没有的场景） |
| 修复前 | 本地把 activity.js 的状态判断回退成"无条件渲染"后重拍，拍完立即还原（脚本自带，可复现） |

**为什么"修复前"是本地回退而不是历史截图**：公网后端的活动 1（上周羽毛球热身局）就是我已报名的"已结束"活动，回退后能拍到同一活动、同一账号、同一后端的按钮，前后两张图除代码外没有任何变量——比拿 12/10 的旧图对比更干净。旧的真机证据仍在 `docs/test-logs-2026-12-10/e2e/09-detail-finished.png`。

---

## 3. 一键重拍（12/12、12/13 用得上）

```powershell
# 在仓库根目录
powershell -ExecutionPolicy Bypass -File docs\demo\tools\capture.ps1
```

脚本会：起静态服务 → 起 Edge → 按剧本抓 3 组图 → 调 `build-assets.py` 合成 GIF/对比图/PPT 图 → 关服务。产物落在 `docs/demo/_out/`。

想只拍 DEF-10：

```powershell
node docs\demo\tools\capture-demo.mjs --set=def10 --mock=0 ^
  --user=demo_lisi --pwd=demo123456 --finished=1 --joinable=4 --out=_out\def10
```

> 注意：`--joinable` 那场活动会被真报名一次。重拍前先在「我的局 → 取消报名」把它退掉，否则脚本会打印"该活动已报名，跳过报名步骤"，`05-join-sheet.png` 就拍不到。

---

## 4. 这批图能顶哪些作业要求

| 作业要求 | 本素材包对应 |
| --- | --- |
| ★ PM Report：**最新项目演示**（缺 −2 分） | `flow/flow-contact-sheet.png` + `flow/flow-full-journey.gif` |
| ★ Beta 日志：测试 / 其他成果截图（缺 −2 分） | `def10/01..04` + `def10/def10-check-*.json` |
| ★ Beta 总结 3.4 **功能演示** | `flow/` 12 张 + `extra-mock/` 6 张 |
| ★ 答辩 PPT | `ppt/slide-def10.png`、`ppt/slide-feature-overview.png` |
| 3.2 改进计划落地（DEF-10） | `def10/05-before-after-compare.png` + 回归报告 |

---

## 5. 已知限制（写博客时按需说明，别被问倒）

1. **评价页（⑧）与 `extra-mock/` 是离线示意数据**，页面顶部有"离线演示模式"提示条，已如实保留，没有 P 掉。
2. 公网后端只有 5 场种子活动，**没有"进行中"的活动**，所以"已开始"这一态的截图用的是离线数据（`extra-mock/mock-06`）；"已结束"这一态用的是公网真实活动。
3. 图片时间、按钮文案以抓图时刻为准；后端种子数据每天重置，重拍可能出现不同的活动名。
4. `def10/01` 的"修复前"是**代码回退复现**，报告与图注里都标了，不要当成历史线上事故截图。

---

## 6. 抓图时顺手发现的 3 个问题

| 级别 | 问题 | 状态 |
| --- | --- | --- |
| **P1（阻断）** | DEF-10 修复本身引入时区回归：`new Date(naive UTC)` 按本地时区解析，"未开始"被误判成"已开始"，**所有未开始的活动都看不到「取消报名」** | 补丁已给（`docs/patches/`），本次截图基于打完补丁的代码 |
| P3 | 报名成功后弹层不自动关闭（`join()` 没清 `state.sheet`，`leave()` / `cancelActivity()` 都清了） | 未改，等排期 |
| P3 | 活动详情里"1 天后开始"这种相对时间在刚好跨天时读起来别扭 | 未改 |

详见 `docs/def10-regression-report.md`。
