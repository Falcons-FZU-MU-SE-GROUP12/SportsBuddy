# Falcons（第 12 组）· Beta 冲刺日志 Day 4（2026-12-08）

| 项目 | 内容 |
|---|---|
| **所属课程** | EE308FZ Software Engineering（FZU-MU） |
| **作业要求** | [Teamwork-Beta Sprint（第六次作业）](https://bbs.csdn.net/topics/620628430) — 模块 2：冲刺日志（Day 4 / 5） |
| **团队名称** | Falcons（Group 12）— SportsBuddy (`v0.2.0-beta`) |
| **冲刺日期** | 2026-12-08（Beta Sprint 第 4 个记录日） |
| **当日核心目标** | 完成范围新增任务 B7（活动关键词搜索与分页修复），落地后端 110+ `pytest`（B9）与前端 200+ `verify.mjs` + 真实后端 E2E & 9 张截图留证（B10） |

---

## 2.1 Scrum Report（每日站立会报告）

### 2.1.1 团队 13 名成员进展表

| 学号 | 姓名 | 已完成任务 | 已投入工时 | 预计剩余工时 | 遇到的问题 | 下一步计划任务 |
|---|---|---|---:|---:|---|---|
| 832401112 | 黄志远 | 统筹 B7/B9/B10 质量收口，审核 9 张真实后端截图与缺陷清零结论 | 2.0h | 2.0h | 需核对所有证据文件与答辩 PPT 的引用路径一致 | Day 5 统筹答辩 PPT、问卷发布与冲刺总结定稿 |
| 832401325 | 张子乐 | 完成校园问卷试测走查并确认 12 题无歧义，整理问卷分析维度说明 | 1.5h | 0.5h | 需提醒受访者体验 `?mock=0` 真后端完整链路再填写 | Day 5 协助定稿《用户使用调查报告》并推动真实问卷投放 |
| 832401321 | 叶一凡 | 完成 Beta 演示主线脚本（提醒 → NLP 找局 → 关键词搜索 → 统计/流水 → 签到考勤） | 2.0h | 1.5h | 现场答辩限时紧凑，需把演示动线控制在 3 分钟内 | Day 5 参与答辩 PPT 排练与文字校对 |
| 832401311 | 林子均 | 协助补充 `verify.mjs` K 段（个人统计与信用分流水卡片断言），复核 `me.js` 截图 | 1.5h | 1.0h | `05-beta-me-stats-credit.png` 首屏需一图呈现统计与最近流水 | Day 5 撰写个人冲刺反思并复核文档 |
| 832401310 | 李震浩 | 在 `mock.js` 补齐 `GET /activities?q=` 关键词匹配（标题/地点/描述/项目）并配合验收 | 1.5h | 0.5h | 大小写不敏感匹配需同时兼容中英文关键词 | Day 5 撰写个人冲刺反思并参与收尾检查 |
| 832401309 | 李昊泽 | 完成 `activities.js` 搜索栏（B7）、扩展 `verify.mjs` J/K 段至 200+ 断言、编写 `shot_beta.mjs`（B10） | 3.0h | 0.5h | 搜索清空按钮需同步重置分页游标并触发防竞态刷新 | Day 5 协助答辩演示预演与个人总结 |
| 832401307 | 何景浩 | 完成全站 9 个真后端页面在 390px 视口下的视觉走查，确认无横向溢出与错位 | 1.5h | 1.0h | 长标题活动卡片在窄屏下需保持按钮齐平 | Day 5 协助检查 PPT 内嵌截图清晰度 |
| 832401323 | 张景天 | 在 `services.py` 完成 `list_activities(q=...)` 关键词检索与 `only_available=True` 先过滤后分页修复（B7） | 2.5h | 1.0h | 空字符串或纯空格 `q` 参数需视为未筛选处理 | Day 5 协同复核并发与边界测试日志 |
| 832401322 | 余成浩 | 编写 `test_beta_credit_logs_and_stats.py` 核心用例（覆盖初始/签到/临期取消/爽约流水与统计聚合）（B9） | 2.0h | 0.5h | 需验证 0/100 截断边界下 `delta` 等于真实分差 | Day 5 整理个人总结并核查 API 清单 |
| 832401324 | 张新宇 | 挂载 `GET /activities?q=` 参数并校验 OpenAPI 文档，协助复测 `seed_demo.py` 幂等性 | 2.0h | 1.0h | 确认 Swagger UI 可直接交互测试新参数 | Day 5 协助核对 `docs/DEMO.md` 与 `README.md` |
| 832401320 | 许博寓 | 编写 `test_beta_matching_and_search.py` 与 `test_beta_boundary_and_concurrency.py`（B9），联调 `start-beta.cmd` | 2.5h | 0.5h | Windows 下 `.cmd` 需注意 GBK/UTF-8 编码兼容与虚拟环境回退 | Day 5 完成燃起图/统计脚本最终验证与总结归档 |
| 832401302 | 蔡耀华 | 验证 NLP 解析与可靠性加权在 10+ 组中文句式下的稳定性与排序断言（B9） | 1.5h | 0.5h | 含未知地名时不能阻塞匹配，应优雅保留项目与时间筛选 | Day 5 协助完善答辩 PPT 算法亮点页 |
| 832401219 | 王少杰 | 执行全量后端 pytest（110+）、`ruff`、`race_probe.py`、前端 `verify.mjs`（200+）、真后端 `e2e.mjs`（9/9）与 `shot_beta.mjs` 9 张截图（B9/B10） | 3.0h | 0.5h | 临时数据库 `beta_shot.db` 与 `beta_e2e.db` 跑完必须彻底清理 | Day 5 执行最终回归签收与交付清单核验 |

### 2.1.2 代码提交与 Issue 记录

- **核心交付文件**：
  - `src/backend/services.py` & `routers.py`：实现 `GET /activities?q=` 全文关键词搜索并修复 `only_available=True` 分页缺陷（完成 **B7**）；
  - `src/frontend/frontend/src/pages/activities.js` & `api/mock.js`：上线活动列表关键词搜索栏与清空联动；
  - `src/backend/tests/test_beta_credit_logs_and_stats.py`、`test_beta_matching_and_search.py`、`test_beta_boundary_and_concurrency.py`（完成 **B9**）；
  - `src/frontend/tools/verify.mjs`（新增 J/K 段）与 `src/frontend/tools/shot_beta.mjs`（完成 **B10**）；
  - `assignment6/evidence/`：归档全套测试日志（`ruff-beta.txt`、`pytest-beta.txt`、`race-probe-beta.txt`、`verify-beta.txt`、`e2e-beta.log`）与 9 张真后端 Beta 截图。
- **关联任务状态**：B7（4 pts）✅ 完成，B9（4 pts）✅ 完成，B10（4 pts）✅ 完成；仅余 B11/B12（8 pts）待 Day 5 收官。

### 2.1.3 测试与其他工作成果

- **后端质量门禁**：`ruff check .` 0 错误；`pytest -q` 达成 **115 passed / 0 failed**（含 Alpha 80 条全量零回归 + Beta 新增 3 份专项测试共 35 条）；`race_probe.py` 12 并发防超员退出码 `0`。
- **前端质量门禁**：`node tools/verify.mjs` 达成 **234 项全通过**（含 J 段 DEF-05 图标锁与 K 段 Beta 新功能契约）。
- **真后端 UI 端到端与截图**：`e2e.mjs` 跑通登录→报名→签到→考勤→评价 **9/9 PASS**；`shot_beta.mjs` 在 `?mock=0` 真后端下产出 9 张高清运行截图。

### 2.1.4 站立会议照片

> **[待团队补拍]** 请在此处插入 **2026-12-08** 当日真实、非摆拍的站立会议照片（可打码保护隐私，严禁复用其他日期照片，否则当日博客记 0 分）。

---

## 2.2 PM Report（项目经理每日报告）

### 2.2.1 项目总体进度

| 进度指标 | 数值 | 说明 |
|---|---:|---|
| **总计划故事点（Total Scope）** | **52 pts** | 含 Day 3 纳入的 B7（+4 pts） |
| **当日累计已完成（Completed）** | **44 pts** | 当日完成 B7 (4) + B9 (4) + B10 (4) = +12 pts，完成率 **84.6%** |
| **当前剩余待办（Remaining）** | **8 pts** | 高于理想线（41.6 pts），全部功能与测试已封板，Day 5 专注问卷与发布交付 |

### 2.2.2 燃起图（Burn-up Chart · Day 4）

![Beta Sprint Burn-up Chart Day 4](../charts/burnup-day4.png)

### 2.2.3 项目范围变更

- **无新增范围变更（0 pts）**。代码与测试正式进入 Freeze（封板）状态，不再引入新功能，确保版本稳定。

### 2.2.4 最新项目演示截图

- 活动列表关键词搜索栏与无英文键名卡片真后端截图：[03-beta-activities-search.png](../evidence/shots/03-beta-activities-search.png)
- Alpha vs Beta 工程质量指标对比图：[alpha_vs_beta_metrics.png](../charts/alpha_vs_beta_metrics.png)
