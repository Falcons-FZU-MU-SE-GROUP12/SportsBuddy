# 最终回归报告 · Beta Sprint 收尾（2026-12-12）

被测版本：`95b5fdf`（`docs(product): restore survey v2, pilot record and report draft (#34)`）
执行人：060725（王少杰，测试 #29 / B4）　环境：Windows / Python 3.14.7（pydantic 2.12.5 / SQLAlchemy 2.1.2）/ Node v22.23.2 / Edge（CDP 390×844）

## 一、结论

`main` 最终版本 **全项通过**：后端 `pytest` **181**、`ruff` **0**、并发探针 exit 0、前端 verify **217**、真实 E2E **9/9**、关键链路真机断言 **15/15**。三张 P1 缺陷（DEF-09/10/11）在关闭后做了独立复验，结论成立。

## 二、最终结果

| 检查项 | 结果 | 耗时 / 说明 |
| --- | --- | --- |
| 后端 pytest | **181 passed / 0 failed / 0 error / 0 skipped** | 30.22s |
| 代码规范 ruff | All checks passed | — |
| 并发探针（DEF-01 回归） | exit 0，未复现超员 | 容量守住，但窗口可能只是未撞到（见风险 5） |
| 前端 verify | **217 / 217** | 15 个 section |
| 真实 E2E（真实后端 + Edge） | **9 / 9 步** | 11 张截图；链路：登录→列表→详情→报名→签到→结束→评价 |

用例数口径：团队基线 **178** + 测试组守护用例 **3** = **181**；前端 **217** 含 PR #40 新增 M 段 10 项（DEF-09 自检）。博客引用请以「178 + 3 = 181」「verify 217」为准，并标注日期。

## 三、五天曲线

| 日期 | 版本 | 后端 pytest | 前端 verify | E2E | 备注 |
| --- | --- | --- | --- | --- | --- |
| 12/08 | Day 1 | 142 | 197 | 9/9 | 初始 Beta 基线 |
| 12/09 | Day 2 | 151 | 207 | 9/9 | 13 条负向用例 + `?api=` 修复 |
| 12/10 | Day 3 | 164 → **169** | 207 | 9/9 | 队友 +13；本组 +5 `/match/parse` 契约 |
| 12/11 | Day 4 | 178 → **181** | 207 → **217** | 9/9 | 队友 +9；本组 +3 守护用例；PR #40 +10 项自检 |
| 12/12 | Day 5 | **181** | **217** | 9/9 | 最终回归 |

## 四、缺陷收尾（DEF-01～11，DOC-01～03 全部关闭）

| 编号 | 一句话 | 修复 / 关闭 | 关闭后证据 |
| --- | --- | --- | --- |
| DEF-01 | 并发报名超员 | Alpha 11/26 锁内重读；已关闭 | 12/12 并发探针 exit 0 |
| DEF-02 | 筛选「今天」查不出当天 | 前后端双端修复（前端 `toBackendUtc()` + 后端 `services.py` `date_from`/`date_to` SQL 下推）；已关闭，**无遗留** | #7 验收 + 12/13 实测（`services.py` L377–383：12/01–12/02 → 0 条、12/13–12/14 → 1 条） |
| DEF-03 | 连点筛选旧响应覆盖 | `state.reqId` 令牌；已关闭 | #7 受控时序 |
| DEF-04 | 发起人被自动记到场 | 11/28 `8ce3f13`；已关闭 | 考勤只记参与者 |
| DEF-05 | 运动图标英文键名 | PR #25；已关闭 | verify 217 内含图标断言 |
| DEF-06 | 公网后端无实例 | 12/8–12/11 多次部署；已关闭 | 12/12 `/health` **200**，`database=ok` |
| DEF-07 | 前端未公网托管 | GitHub Pages；已关闭 | 12/12 Pages **200** |
| DEF-08 | `index.html` 默认公网后端 | `e802d35` 工具+文档双护栏；已关闭 | E2E 强制本地 `?api=` |
| DEF-09 | 「全选到场」无效致误记爽约 | PR #40 `233e498`；已关闭 | 12/12 全选 1/1、提交「到场 1、爽约 0」 |
| DEF-10 | 已结束仍可取消报名并扣分 | PR #41 `1e36aa4`；已关闭 | 12/12 已结束 409、信用分 80→80、进行中 409、未开始 200 |
| DEF-11 | 未开始活动丢失「取消报名」（时区） | PR #41 改 `!hasStarted()`；已关闭 | 12/12 未开始详情按钮回归 PASS |
| DOC-01～03 | 用例数 / 信用分口径 / pydantic 钉版本 | #35 同步；已关闭 | README、`srs-credit-rules-sync.md`、`.python-version` |

合计 **11 条缺陷 + 3 条口径问题全部关闭**（DEF-02 后端 `date_from`/`date_to` 经 12/13 代码复核确认已下推至 SQL `WHERE`）。

## 五、关闭后复验（15 条真机断言，全部 PASS）

| 分组 | 断言 | 结果 |
| --- | --- | --- |
| 状态 | 已结束场次状态确认为 finished | PASS |
| DEF-10 后端 | 已结束取消 → 409；取消后信用分不变（80→80）；进行中取消 → 409；未开始取消 → 200（对照） | 4 PASS |
| DEF-09 | 「全选到场」勾上全部人员（200/600/1200ms 三档均 1/1） | PASS |
| 考勤 | 提交提示「到场 1 人、爽约 0 人」，结果一致 | 2 PASS |
| #12 | 提示在重新拉取 1.8s 后仍保留 | PASS |
| DEF-10 前端 | 已结束详情无「取消报名」，参与状态区块正常 | PASS |
| DEF-11 | 未开始且已报名详情有「取消报名」 | PASS |

合计 **15 条：通过 15，失败 0**。原始输出：`docs/shots/issue38-42-verify-2026-12-12/check.txt`。

## 六、公网状态

| 项 | 结果 |
| --- | --- |
| 后端 `/health` | **200**，`version=0.2.0-beta`、`database=ok`、`auto_seed=true`、`counts={sports:10, users:3, activities:5}`、`checked_at=2026-12-12T06:30:47Z` |
| 前端 Pages | **200** |

注意：公网已于 2026-12-12 14:49 部署终版 `main@95b5fdf`（Deployment `1a7a8b46`，`status=success`）：GitHub Pages 8/8 资源 200，`ui.js`（DEF-09）、`activity.js`（DEF-11）、`notifications.js`（B8）均已上线；线上后端 `/health` 200、`DELETE /activities/1/join` 实测 409。本节验收基于 `main` 源码 + 本地全栈，线上可用性由 `docs/beta-testing/public-smoke-2026-12-12.md` 佐证。

## 七、遗留与风险

1. **DEF-02 口径更正 / 无遗留**：经 2026-12-13 代码与线上复核，`routers.py` 与 `services.py` 已将 `date_from`/`date_to` 下推至 SQL `WHERE`（`services.py` L377–383），实测 12/01–12/02 → 0 条、12/13–12/14 → 1 条，与前端筛选一致；DEF-02 属前后端双端已闭环，非遗留缺陷，此前「后端未下推」的表述已更正。
2. **#34 问卷**：29/29 的最后一单，非测试侧任务；不关会影响"计划完成度"评分。
3. **公网版本**：见第六节，已于 2026-12-12/13 完成终版双端部署与线上冒烟。
4. **站会照片**：全队仍为 0 张，属每日硬扣分项。
5. **并发探针**：exit 0 只证明本轮未撞到超员窗口，不等于竞态已排除（DEF-01 的锁机制仍在）。
6. **口径**：`verify` 从 207 涨到 217 是 PR #40 新增自检，不是缩水；博客若沿用 207 需改。

## 八、可运行信息

- 仓库：`https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy`
- 前端（Pages）：`https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/`
- 后端（公网）：`https://sportmate-backend.fastapicloud.dev`（`/health` 200）
- 演示账号：`demo_lisi / demo123456`
- 本地起服务：`src/backend` 下 `py -3.14 -m uvicorn main:app --port 8000`；`src/frontend` 下 `node tools/server.mjs`，访问 `http://127.0.0.1:5178/frontend/?api=http://127.0.0.1:8000`

## 九、证据与复现

```
docs/test-logs-2026-12-12/            pytest/junit/ruff/race/verify/e2e + 11 张 E2E 截图
docs/shots/issue38-42-verify-2026-12-12/   check.txt + 5 张真机截图
records/2026-12-12-final/（本地）     全量原始输出
```

```powershell
pwsh -File D:\EE308\1\run-checks.ps1 -Date 2026-12-12-final -RepoPath D:\EE308\1\repo -OutRoot D:\EE308\1\records
pwsh -File D:\EE308\1\check-1228.ps1 -Date 2026-12-12-final-check -OutRoot D:\EE308\1\records
```
