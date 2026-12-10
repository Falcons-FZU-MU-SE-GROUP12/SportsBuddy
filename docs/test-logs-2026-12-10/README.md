# 测试记录 · 2026-12-10（Beta Day 2）

被测版本：`b17000a`（`test(beta): day-2 regression 164/207/E2E 9-9, verify #12 flash, log DEF-09/DEF-10`），基于 `27bc0e4`
执行人：060725（王少杰）　环境：Windows / Python 3.14.7 / pydantic 2.12.5 / Node 22 / Edge（CDP 390×844）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **169 passed / 0 failed / 0 error**（20.97s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0（容量守住，不等于竞态已排除） |
| 前端自检 | `node tools/verify.mjs` | **207/207** |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |

E2E 链路：登录 → 找局列表 → 活动详情 → 报名 → 签到（签到码）→ 活动结束 → 评价（5 分写入）。

## 二、与 12/09 及当日基线的差异

| 项 | 12/09（`a61c46e`） | 12/10 早（`a764052`） | 12/10 终（`27bc0e4`） |
| --- | --- | --- | --- |
| 代码变化 | 合并 `#32` `#33` `#35` | 仅 `#33` 截图，无源码 | 队友 4 个提交：B7/B8 Day 3 回归、状态刷新修复、运维记录 |
| pytest | 151 | 151 | **169**（队友 13 条：B7 降级、B8 边界、状态筛选；本组 5 条：`/match/parse` 契约） |
| 前端 verify | 207 | 207 | **207**（前端无改动） |

> `27bc0e4` 里 `src/backend/services.py` 只改了 `list_activities()` 的状态刷新顺序，没有动考勤与取消报名的逻辑，因此本轮补测的两个缺陷在最新 main 上**同样复现**。

## 三、新增用例：`/match/parse` 响应契约（5 条）

`tests/test_day2_match_contract_2026_12_10.py` 补的是 12/09 负向套件没覆盖的**输出契约**：

- 每条 `item` 必须带 `reason` 对象（9 个键齐全）、`score` 在 0–130 权重上限内且按降序排列
- `limit` 与 `count` 必须与实际返回条数一致
- POST 版本必须返回 `draft`，且 `use_llm=false` 时 `parse_source == "rule"`
- `q` 的 2 字符下界放行、1 字符与 121 字符均为 422
- 库里没有的运动（冰壶）返回 `count=0` 空列表，不报错

## 四、`#12` / `#28` 真机补测（在 `27bc0e4` 上复跑，`b17000a` 合并）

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

## 五、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#12](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/12) 管理活动 / 考勤 | flash 保留**通过**；同页「全选到场」无效，新开缺陷 Issue [#38](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/38)（DEF-09） |
| [#28](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28) 我的活动真后端证据 | 已结束活动仍可取消报名并扣分，新开缺陷 Issue [#39](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39)（DEF-10） |
| [#34](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/34) 问卷 | 仍 OPEN，测试侧提供 Q3 试用证据 |

## 六、目录

```
test-logs-2026-12-10/
├─ summary.md        汇总（脚本生成）
├─ pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt
└─ e2e/              11 张真机截图 + 控制台日志 + 机器可读汇总

../shots/issue12-verify-2026-12-10/   管理页 3 张 + check.txt
../shots/issue28-verify-2026-12-10/   已结束/未开始详情 3 张 + check.txt
```


