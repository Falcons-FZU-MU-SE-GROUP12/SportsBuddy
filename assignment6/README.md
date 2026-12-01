# Assignment 6 — Falcons（第 12 组）SportsBuddy Beta Sprint 交付总览

- **课程**：EE308FZ Software Engineering（FZU-MU，社区 `2601_FZU-MU_SE`）
- **作业要求**：[Teamwork-Beta Sprint（第六次作业官方公告）](https://bbs.csdn.net/topics/620628430)
- **截止时间**：**2026-12-13 23:59**
- **团队仓库**：[https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy)
- **CSDN 团队账号**：[https://blog.csdn.net/2601_97187573](https://blog.csdn.net/2601_97187573)
- **发布版本**：`v0.2.0-beta`（任务 B1–B12，52/52 pts 全部完成）

---

## 一、目录结构与交付物清单

```text
assignment6/
├── README.md                              # 本文件：总览与提交前核对清单
├── blogs/                                 # 11 篇可直接粘贴至 CSDN 的 Markdown 博文
│   ├── 00-Beta阶段博文汇总.md               # 置顶博文汇总导航帖
│   ├── 01-Alpha阶段问题总结.md              # 20 分：DEF-01~05 复盘与 7 条改进项
│   ├── 02-事事预则立.md                    # 14 分：假设/目标/计划/设计/实现/测试/发布
│   ├── 03-团队代码规范.md                  # 后端 Ruff、前端 ES Module、Git/WORKLOG 与 CI 门禁
│   ├── 04-Beta冲刺日志-Day1.md             # 28 分 (1/5)：2026-12-01（B1/B2，9/48 pts）
│   ├── 05-Beta冲刺日志-Day2.md             # 28 分 (2/5)：2026-12-03（B3/B4，18/48 pts）
│   ├── 06-Beta冲刺日志-Day3.md             # 28 分 (3/5)：2026-12-05（B5/B6/B8 + B7 变更，32/52 pts）
│   ├── 07-Beta冲刺日志-Day4.md             # 28 分 (4/5)：2026-12-08（B7/B9/B10，44/52 pts）
│   ├── 08-Beta冲刺日志-Day5.md             # 28 分 (5/5)：2026-12-10（B11/B12，52/52 pts）
│   ├── 09-用户使用调查报告.md               # 10 分：12 题校园问卷设计、SUS 框架与自动分析槽位
│   └── 10-Beta冲刺总结.md                  # 28 分：任务完成、改进闭环、运行指引、13 人反思与贡献表
├── charts/                                # 燃起图与工程对比图源码及 180 DPI 高清 PNG
│   ├── burnup_data.csv                    # 5 节点故事点与范围变更源数据
│   ├── generate_burnup.py                 # 一键重绘全部 6 张图表（支持命令行传入最新测试数）
│   ├── burnup-day1.png ~ burnup-day5.png  # Day 1 ~ Day 5 渐进式燃起图
│   └── alpha_vs_beta_metrics.png          # Alpha vs Beta 工程质量指标对比图
├── survey/                                # 校园用户使用调查全套资产
│   ├── questionnaire.md                   # 12 题问卷原文（直接复制到问卷星/腾讯问卷）
│   ├── sample_responses_template.csv      # 标准 CSV 表头 + 3 行明确标注的 DEMO 验证行
│   ├── analyze_survey.py                  # 自动过滤 DEMO 行、计算 SUS-Lite 并绘图的统计脚本
│   └── survey_results.png                 # 统计可视化图表（真实回收后一键自动覆盖）
├── slides/                                # Beta 阶段答辩演示文稿
│   ├── build_defense_ppt.py               # Python-pptx 自动化生成脚本
│   └── Falcons-Beta-Sprint-Defense.pptx   # 14 页 16:9 高清答辩 PPT（内嵌真实截图与图表）
└── evidence/                              # 真实后端测试日志与运行截图证据
    ├── ruff-beta.txt / pytest-beta.txt / race-probe-beta.txt / verify-beta.txt / e2e-beta.log
    ├── e2e/                               # 真后端登录→评价 9 步 E2E 证据
    └── shots/                             # 9 张真后端 Beta 核心页面高清截图（01 ~ 09）
```

> 配套仓库根目录与文档更新：[docs/SRS-信用分口径对齐说明.md](../docs/SRS-信用分口径对齐说明.md)、[docs/DEMO.md](../docs/DEMO.md)、[README.md](../README.md)、[WORKLOG.md](../WORKLOG.md)、[.github/workflows/ci.yml](../.github/workflows/ci.yml)、[start-beta.cmd](../start-beta.cmd)。

---

## 二、快速复现命令

```powershell
# 1. 一键启动 Beta v0.2.0-beta（自动灌库 + 启动前后端 + 打开浏览器）
.\start-beta.cmd

# 2. 重新生成 5 张燃起图 + Alpha/Beta 质量对比图
.\src\backend\.venv\Scripts\python.exe assignment6\charts\generate_burnup.py

# 3. 验证问卷统计脚本（模板 DEMO 模式；真实回收数据去掉 --include-demo 即可）
.\src\backend\.venv\Scripts\python.exe assignment6\survey\analyze_survey.py assignment6\survey\sample_responses_template.csv --include-demo

# 4. 后端与前端自动化门禁复跑
cd src\backend
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tools\race_probe.py
cd ..\frontend
node tools\verify.mjs
```

---

## 三、截止前（2026-12-13 23:59）必须由团队人工完成的 3 项关键动作

> 本仓库严格遵循**学术诚信原则**，以下 3 项涉及线下真实场景与人工确认的内容均保留清晰占位符，严禁编造或复用历史素材，请队长在截止前组织完成：

1. **补拍并插入 5 日真实站立会议照片（`04` ~ `08` 冲刺日志）**
   - 在 `2026-12-01`、`12-03`、`12-05`、`12-08`、`12-10` 分别拍摄当日真实、非摆拍的站立会议照片（可打码保护隐私）；
   - **严禁复用同一张照片或 Alpha 阶段旧照**，否则按评分细则当日冲刺日志记 0 分；
   - 替换各日志 `2.1.4` 处的 `> **[待团队补拍]**` 占位块后发布至 CSDN。
2. **回收真实校园使用调查问卷并运行 `analyze_survey.py` 回填（`09-用户使用调查报告.md`）**
   - 将 `assignment6/survey/questionnaire.md` 导入问卷星/腾讯问卷并面向在校同学投放（目标有效样本 ≥ 30 份）；
   - 导出真实 CSV（`is_demo_row = false`）并运行 `python assignment6/survey/analyze_survey.py real_responses.csv`；
   - 用自动生成的统计数据与覆盖后的真实 `survey_results.png` 替换 `09-用户使用调查报告.md` 中的 `[待真实回收问卷后运行 analyze_survey.py 自动填入]` 占位项。
3. **13 人确认反思/贡献度并在 CSDN 发布全部博文与置顶汇总（`00` & `10`）**
   - 请 `10-Beta冲刺总结.md` 中其余 12 位队友确认或修改个人反思初稿，并由队长按匿名互评最终确认 13 人贡献占比表（合计 100.0%）；
   - 使用团队 CSDN 账号（`2601_97187573`）发布全部博文，将每篇真实 URL 回填至 `00-Beta阶段博文汇总.md` 并置顶；
   - 按作业要求第 7 节（Final Submission Checklist），将置顶汇总帖链接提交至课程社区作业贴（`https://bbs.csdn.net/topics/620628430`），并在 GitHub 合并分支、保留完整可运行代码与 `assignment6/slides/Falcons-Beta-Sprint-Defense.pptx` 供现场答辩。

---

## 四、最终提交核对清单（对应作业要求第 7 节）

- [x] 代码仓库 `v0.2.0-beta` 功能完整、一键可运行（`start-beta.cmd` + `docs/DEMO.md`）
- [x] 后端 `ruff check .` 0 错误、`pytest -q` **115/115** 全过、`race_probe.py` 退出码 0、GitHub Actions CI 就绪
- [x] 前端 `verify.mjs` **234/234** 全过、DEF-05 彻底清零、真后端 `e2e.mjs` 9/9 PASS + 9 张高清截图
- [x] `docs/SRS-信用分口径对齐说明.md` 完成三方口径统一
- [x] 5 张渐进式燃起图 + Alpha/Beta 质量对比图 + 14 页答辩 PPT 生成完毕
- [x] 11 篇 CSDN 博文源文件全部落盘且内部相对路径无断链
- [ ] **【人工待办 1】** 补拍 5 个不同日期真实站会照并插入日志 04–08
- [ ] **【人工待办 2】** 回收真实校园问卷并运行 `analyze_survey.py` 回填报告 09
- [ ] **【人工待办 3】** 全员确认反思与贡献度，CSDN 发布全部 11 篇博文并将置顶汇总帖提交至社区作业贴
