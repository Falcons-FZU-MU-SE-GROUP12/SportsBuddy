# Falcons（第 12 组）· Beta 冲刺日志 Day 5（2026-12-10）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 2：冲刺日志（Day 5 / 5 · 收官日） |
| **团队名称** | Falcons（Group 12）— SportsBuddy (`v0.2.0-beta`) |
| **冲刺日期** | 2026-12-10（Beta Sprint 第 5 个记录日） |
| **当日核心目标** | 完成校园用户使用调查流水线（B11），交付一键启动脚本 `start-beta.cmd`、14 页答辩 PPT、全套 CSDN 博文与最终发布打包（B12），实现 **52/52 pts（100%）** 冲刺收官 |

---

## 2.1 Scrum Report（每日站立会报告）

### 2.1.1 团队 13 名成员进展表

| 学号 | 姓名 | 已完成任务 | 已投入工时 | 预计剩余工时 | 遇到的问题 | 下一步计划任务 |
|---|---|---|---:|---:|---|---|
| 832401112 | 黄志远 | 完成 14 页答辩 PPT 终审、11 篇博文汇编清单与 13 人贡献度核定（B12） | 2.0h | 0.0h | 发布前需提醒全员补齐 5 日真实站会照与真实问卷回收回填 | 12-13 前完成 CSDN 置顶发布与答辩 |
| 832401325 | 张子乐 | 完成《用户使用调查报告》结构与问卷投放方案定稿（B11） | 1.0h | 0.0h | 严格遵守学术诚信，未回收真实样本前不预填虚假数据 | 12-11 回收真实问卷并运行 `analyze_survey.py` 回填报告 |
| 832401321 | 叶一凡 | 完成答辩 PPT 文字校对与 3 分钟现场演示话术串讲（B12） | 1.5h | 0.0h | 无 | 配合队长完成现场答辩演练 |
| 832401311 | 林子均 | 复核个人主页真实截图引用，提交个人 Beta 阶段冲刺总结 | 1.0h | 0.0h | 无 | 确认最终 CSDN 汇总排版 |
| 832401310 | 李震浩 | 复核站内提醒与离线 mock 兜底演示路径，提交个人冲刺总结 | 0.5h | 0.0h | 无 | 配合现场演示兜底检查 |
| 832401309 | 李昊泽 | 最终复跑 `verify.mjs`（234/234 全绿），确认 9 张 Beta 截图均已嵌入答辩 PPT | 1.0h | 0.0h | 无 | 配合演示环节前端交互展示 |
| 832401307 | 何景浩 | 走查答辩 PPT 14 页图文排版与截图清晰度，确认无文字重叠 | 1.0h | 0.0h | 无 | 确认个人冲刺总结 |
| 832401323 | 张景天 | 复核 `start-beta.cmd` 与 Docker/Render 部署指引，提交个人冲刺总结 | 1.0h | 0.0h | 无 | 配合答辩后端技术问答 |
| 832401322 | 余成浩 | 复核 Swagger 23 个接口清单与统计逻辑说明，提交个人冲刺总结 | 0.5h | 0.0h | 无 | 配合答辩问答准备 |
| 832401324 | 张新宇 | 核对 `docs/DEMO.md` 与根 `README.md` 测试命令准确性，提交个人冲刺总结 | 1.0h | 0.0h | 无 | 配合演示环境预检查 |
| 832401320 | 许博寓 | 完成 `generate_burnup.py`、`analyze_survey.py` 自动化验证及全套 Beta 交付核验（B11/B12） | 1.5h | 0.0h | 需确保所有 Markdown 内部相对路径无断链 | 协助团队完成最终提交前复检 |
| 832401302 | 蔡耀华 | 定稿答辩 PPT 智能匹配算法页内容，提交个人冲刺总结 | 0.5h | 0.0h | 无 | 配合答辩算法部分讲解 |
| 832401219 | 王少杰 | 执行封板后最终快速回归（`ruff` + `pytest` + `verify.mjs`）与 `git status` 洁净检查，签收发布 | 1.0h | 0.0h | 确认仓库无 `.venv/`、`*.db`、`__pycache__/` 等临时残留 | 配合答辩质量保证部分展示 |

### 2.1.2 代码提交与 Issue 记录

- **核心交付文件**：
  - `assignment6/survey/questionnaire.md`、`sample_responses_template.csv`、`analyze_survey.py`（完成 **B11**）；
  - `start-beta.cmd`、`docs/DEMO.md`、`README.md`、`WORKLOG.md`、`assignment6/slides/Falcons-Beta-Sprint-Defense.pptx`、`assignment6/charts/*.png`、`assignment6/blogs/00..10*.md`、`assignment6/README.md`（完成 **B12**）。
- **关联任务状态**：B1–B12 全部 **12/12 完成（52/52 pts，100%）**！

### 2.1.3 测试与其他工作成果

- 自动化图表脚本 `generate_burnup.py` 稳定输出 Day 1–Day 5 五张渐进式燃起图与 Alpha vs Beta 工程质量对比图（全部 180 DPI 高清中文渲染）。
- 问卷统计脚本 `analyze_survey.py` 在 `--include-demo` 模式下跑通模板 CSV 自检，输出 SUS-Lite 分数、Markdown 统计表与双面板可视化图 `survey_results.png`；正式模式默认过滤演示行，保障真实数据分析零污染。
- 14 页答辩 PPT 内嵌全部真后端截图与工程对比图表，排版整洁无重叠。

### 2.1.4 站立会议照片

> **[待团队补拍]** 请在此处插入 **2026-12-10** 当日真实、非摆拍的站立会议照片（可打码保护隐私，严禁复用其他日期照片，否则当日博客记 0 分）。

---

## 2.2 PM Report（项目经理每日报告）

### 2.2.1 项目总体进度

| 进度指标 | 数值 | 说明 |
|---|---:|---|
| **总计划故事点（Total Scope）** | **52 pts** | 初始 48 pts + Day 3 范围变更 B7 (+4 pts) |
| **当日累计已完成（Completed）** | **52 pts** | B1–B12 全部完成，完成率 **100.0%** |
| **当前剩余待办（Remaining）** | **0 pts** | 完美闭环，按期达成 Beta v0.2.0-beta 交付目标 |

### 2.2.2 燃起图（Burn-up Chart · Day 5 终版）

![Beta Sprint Burn-up Chart Day 5](../charts/burnup-day5.png)

### 2.2.3 项目范围变更

- **无变更（0 pts）**。整个 Beta 冲刺仅有 Day 3 一次受控范围扩充（B7，+4 pts），团队在保证既有质量红线不降级的前提下全部消化并按期清零。

### 2.2.4 最新项目演示截图（全链路闭环概览）

- 首页站内提醒与一句话 NLP 找局：[01-beta-discover-reminders.png](../evidence/shots/01-beta-discover-reminders.png) ｜ [02-beta-nlp-match.png](../evidence/shots/02-beta-nlp-match.png)
- 活动关键词搜索与“我的”统计/信用分流水：[03-beta-activities-search.png](../evidence/shots/03-beta-activities-search.png) ｜ [05-beta-me-stats-credit.png](../evidence/shots/05-beta-me-stats-credit.png)
- 完整总结与答辩演示指引详见 [10-Beta冲刺总结.md](./10-Beta冲刺总结.md)。
