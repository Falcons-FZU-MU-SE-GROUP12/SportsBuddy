# Falcons（第 12 组）· 第六次作业：SportsBuddy Beta 冲刺博文汇总（置顶帖）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（福州大学—梅努斯 FZU-MU，社区 `2601_FZU-MU_SE`） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业官方公告）](https://bbs.csdn.net/topics/620628430) |
| **团队名称** | Falcons（Group 12）— 约得到、约得好、约得准 |
| **项目名称** | SportsBuddy（校园运动组局平台 · `v0.2.0-beta`） |
| **团队 CSDN 主页** | [https://blog.csdn.net/2601_97187573](https://blog.csdn.net/2601_97187573) |
| **GitHub 代码仓库** | [https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy) |
| **Beta 冲刺周期** | 2026-11-30 ~ 2026-12-13 23:59（核心开发与冲刺日志周期：2026-12-01 ~ 2026-12-10） |
| **作业目标** | 复盘 Alpha 阶段缺陷与工程短板，完成 Beta v0.2.0-beta 核心迭代、自动化测试与 CI 门禁、真实校园用户调查、5 篇站立冲刺日志与答辩交付 |

---

## 一、Beta 阶段全套博文导航目录

> **发布提示**：请团队按下方计划时间在 CSDN 团队账号（`2601_97187573`）逐篇发布后，将每篇的真实 CSDN URL 填入下表，并将本帖设为置顶帖提交至社区作业贴评论区。

| 序号 | 博文模块 | 对应评分占比 | 仓库源文件 | 计划发布日期 | CSDN 博文链接 | 状态 |
|---|---|---|---|---|---|---|
| 0 | **Beta 阶段博文汇总（本帖）** | 汇总入口 | `assignment6/blogs/00-Beta阶段博文汇总.md` | 2026-12-01（持续更新） | `[发布后填入本帖链接]` | 📝 已定稿 |
| 1 | **Alpha 阶段问题总结** | 20 分 | [01-Alpha阶段问题总结.md](./01-Alpha阶段问题总结.md) | 2026-12-01 | `[发布后填入 CSDN 链接]` | 📝 已定稿 |
| 2 | **事事预则立（Beta 冲刺计划）** | 14 分 | [02-事事预则立.md](./02-事事预则立.md) | 2026-12-01 | `[发布后填入 CSDN 链接]` | 📝 已定稿 |
| 3 | **团队代码规范与 CI 门禁** | 规范保障 | [03-团队代码规范.md](./03-团队代码规范.md) | 2026-12-01 | `[发布后填入 CSDN 链接]` | 📝 已定稿 |
| 4 | **Beta 冲刺日志 Day 1** | 28 分（1/5） | [04-Beta冲刺日志-Day1.md](./04-Beta冲刺日志-Day1.md) | 2026-12-01 | `[发布后填入 CSDN 链接]` | 📷 待补当日站会照 |
| 5 | **Beta 冲刺日志 Day 2** | 28 分（2/5） | [05-Beta冲刺日志-Day2.md](./05-Beta冲刺日志-Day2.md) | 2026-12-03 | `[发布后填入 CSDN 链接]` | 📷 待补当日站会照 |
| 6 | **Beta 冲刺日志 Day 3** | 28 分（3/5） | [06-Beta冲刺日志-Day3.md](./06-Beta冲刺日志-Day3.md) | 2026-12-05 | `[发布后填入 CSDN 链接]` | 📷 待补当日站会照 |
| 7 | **Beta 冲刺日志 Day 4** | 28 分（4/5） | [07-Beta冲刺日志-Day4.md](./07-Beta冲刺日志-Day4.md) | 2026-12-08 | `[发布后填入 CSDN 链接]` | 📷 待补当日站会照 |
| 8 | **Beta 冲刺日志 Day 5** | 28 分（5/5） | [08-Beta冲刺日志-Day5.md](./08-Beta冲刺日志-Day5.md) | 2026-12-10 | `[发布后填入 CSDN 链接]` | 📷 待补当日站会照 |
| 9 | **用户使用调查报告** | 10 分 | [09-用户使用调查报告.md](./09-用户使用调查报告.md) | 2026-12-11 | `[发布后填入 CSDN 链接]` | 📊 待回收问卷回填 |
| 10 | **Beta 冲刺总结** | 28 分 | [10-Beta冲刺总结.md](./10-Beta冲刺总结.md) | 2026-12-12 | `[发布后填入 CSDN 链接]` | 📝 已定稿（待全员确认感想） |

---

## 二、Beta 版本（v0.2.0-beta）核心升级速览

1. **缺陷全面清零**：修复 Alpha 遗留 DEF-05（前端项目图标渲染英文键名 `badminton`/`basketball`，统一为 `sportEmoji()` 映射），复验 DEF-01~DEF-04 零回归。
2. **SRS 信用分口径对齐与透明审计**：出具 [SRS-信用分口径对齐说明.md](../../docs/SRS-信用分口径对齐说明.md)，新增 `CreditLog` 表与 `GET /me/credit-logs`，每笔 +2/−2/−10 变动全程可追溯。
3. **一句话找局升级（中文时间解析 + 信用加权匹配）**：`GET /match/parse` 支持解析“今晚/明天/周末/上午/下午/晚上”及福州大学四校区同义词，匹配引擎引入高信用发起人加权、常玩项目加权及中文推荐理由（`explanation`）。
4. **站内提醒与个人运动统计闭环**：首页与管理页接入 `GET /reminders` 倒计时提醒卡；“我的”页面接入 `GET /me/stats` 出勤率与运动项目分布统计 + 信用分变动记录。
5. **活动关键词搜索与分页修复**：新增 `GET /activities?q=` 全文关键词过滤，修复 `only_available=True` 先分页后过滤导致的列表缺条问题。
6. **自动化质量与一键运行交付**：新增 GitHub Actions CI（`ruff` + `pytest` + `race_probe` + `verify.mjs`），提供 `start-beta.cmd` 一键启动脚本，后端自动化测试由 80 条增至 **115 条**、前端 `verify.mjs` 由 178 项增至 **234 项**。

---

## 三、团队 13 名成员一览

| 组别 | 成员（学号） | GitHub 账号 | CSDN 主页 |
|---|---|---|---|
| 项目管理 | 黄志远（832401112，队长） | `JorgeHUANG7` | [CSDN](https://blog.csdn.net/weixin_61182186) |
| 产品需求 | 张子乐（832401325）、叶一凡（832401321） | 产品组 | [张子乐](https://blog.csdn.net/m0_61183889) / [叶一凡](https://blog.csdn.net/2401_88098790?type=blog) |
| 前端开发 | 林子均（832401311）、李震浩（832401310）、李昊泽（832401309）、何景浩（832401307） | `L1n2iJVn` / `Haoze Li` 等 | [林子均](https://blog.csdn.net/2401_88072365?spm=1010.2135.3001.5343) / [李震浩](https://blog.csdn.net/outs_tand_ing?type=blog) / [李昊泽](https://blog.csdn.net/2603_97088533?type=blog) / [何景浩](https://blog.csdn.net/2603_97055950) |
| 后端开发 | 张景天（832401323）、余成浩（832401322）、张新宇（832401324）、许博寓（832401320） | `zhangjt123` / `3054664804` / `Lip666-dev` / `snowball6657` | [张景天](https://blog.csdn.net/2603_97140630?type=bbs) / [余成浩](https://blog.csdn.net/2601_97148386?type=blogCommunity) / [张新宇](https://blog.csdn.net/HEBEI_Story?spm=1035.2248.3001.5343) / [许博寓](https://blog.csdn.net/2401_87119205?type=blog) |
| 算法 | 蔡耀华（832401302） | `Betty-bear86` | [CSDN](https://blog.csdn.net/2401_88085295?type=blog) |
| 测试 | 王少杰（832401219） | `060725` | [CSDN](https://blog.csdn.net/2601_97073737) |
