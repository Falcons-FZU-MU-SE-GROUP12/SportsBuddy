# 测试记录 · 2026-12-10（Beta Day 2）

被测版本：`27bc0e4`（`docs(ops): deploy Day 3 main (ad99b340), dual-end public smoke & Day 3 worklog [Xu Boyu]`）
执行人：060725（王少杰）　环境：Windows / Python 3.14.7 / pydantic 2.12.5 / Node 22 / Edge（CDP 390×844）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **164 passed / 0 failed / 0 error**（23.46s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0（容量守住，不等于竞态已排除） |
| 前端自检 | `node tools/verify.mjs` | **207/207** |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |

E2E 链路：登录 → 找局列表 → 活动详情 → 报名 → 签到（签到码）→ 活动结束 → 评价（5 分写入）。

## 二、与 12/09 及当日基线的差异

| 项 | 12/09（`a61c46e`） | 12/10 早（`a764052`） | 12/10 终（`27bc0e4`） |
| --- | --- | --- | --- |
| 代码变化 | 合并 `#32` `#33` `#35` | 仅 `#33` 截图，无源码 | 队友 4 个提交：B7/B8 Day 3 回归、状态刷新修复、运维记录 |
| pytest | 151 | 151 | **164**（队友新增 13 条：B7 降级、B8 边界、状态筛选） |
| 前端 verify | 207 | 207 | **207**（前端无改动） |

> `27bc0e4` 里 `src/backend/services.py` 只改了 `list_activities()` 的状态刷新顺序，没有动考勤与取消报名的逻辑，因此本轮补测的两个缺陷在最新 main 上**同样复现**。

## 三、今日新增：`#12` / `#28` 真机补测（在 `27bc0e4` 上复跑）

脚本：`check-1228.ps1` + `check-1228.mjs`（起本地后端与静态服务 → CDP 驱动 Edge → 11 条断言 → 关服务），原始输出见 `../shots/issue12-verify-2026-12-10/check.txt`。

| 断言 | 结果 |
| --- | --- |
| 进行中场次可进入管理页、出现「确认考勤」 | PASS |
| 提交后出现「考勤已提交：到场 1 人，爽约 0 人」 | PASS |
| **`#12` 提示在重新拉取 1.8s 后仍保留** | **PASS** |
| 「全选到场」勾上全部人员 | **FAIL → DEF-09** |
| **`#28` 已结束活动不出现「取消报名」** | **FAIL → DEF-10** |
| 已结束活动点「取消报名」不会真的取消 | **FAIL → DEF-10**（实际取消成功，信用分 82→80） |
| 对照组：未开始且已报名的活动有「取消报名」 | PASS |

合计 11 条：通过 8，失败 3。结论：`#12` 的 flash 保留修复**验收通过**；两个影响信用分的缺陷在最新 main 上稳定复现，详见 `../beta-testing/regression-2026-12-10.md`。

## 四、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#12](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/12) 管理活动 / 考勤 | flash 保留**通过**；同页「全选到场」无效，新开缺陷 Issue（DEF-09） |
| [#28](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28) 我的活动真后端证据 | 已结束活动仍可取消报名并扣分，新开缺陷 Issue（DEF-10） |
| [#34](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/34) 问卷 | 仍 OPEN，测试侧提供 Q3 试用证据 |

## 五、目录

```
test-logs-2026-12-10/
├─ summary.md        汇总（脚本生成）
├─ pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt
└─ e2e/              11 张真机截图 + 控制台日志 + 机器可读汇总

../shots/issue12-verify-2026-12-10/   管理页 3 张 + check.txt
../shots/issue28-verify-2026-12-10/   已结束/未开始详情 3 张 + check.txt
```
