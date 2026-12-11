# 测试记录 · 2026-12-11（Beta Day 4 · 修复后验收）

被测版本：`2c8eed5`（`test(activity): #39 取消报名可见性走查脚本（李震浩）`），FF 自 `a50cb46`，含 DEF-10 前后端修复
执行人：060725（王少杰）　环境：Windows / Python 3.14.7 / pydantic 2.12.5 / Node 22 / Edge（CDP 390×844）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **181 passed / 0 failed / 0 error**（25.3s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0 |
| 前端自检 | `node tools/verify.mjs` | **207/207** |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |

用例数口径：团队基线 **178**（DOC-01 同步值）+ 本次新增守护用例 **3** 条（`test_day4_leave_guard_2026_12_11.py`）= **181**。Day 3 记录里的 169 与 178 的差异至此闭环：队友在 12/11 上午补了 9 条（`test_issue39_def10_leave_guard.py` 6 条、`test_day4_b8_reminders_def10_regression.py` 3 条）。

## 二、相对 `a50cb46` 的代码变化（7 个提交，本组只读复核）

| 提交 | 内容 | 对测试的影响 |
| --- | --- | --- |
| `71eee4e` | `services.py leave_activity()`：先 `refresh_activity_status()`，cancelled/finished/ongoing 与 `now >= start_time` 一律 409；`考勤已记录` 补 409；`within_window` 限死 `now < start` | DEF-10 后端修复落地 |
| `45af0c5` `e74babe` | 运维记录、部署 `b848f88e`、双端冒烟、README 同步 178 | 需用当日实测值复核 178 |
| `9a5ffc4` | B8 提醒边界 + DEF-10 交互回归（91 行） | 新增用例 |
| `468fdea` `99778aa` `2c8eed5` | #39 截图、`activity.js` 按状态隐藏「取消报名」、可见性走查脚本 | DEF-10 前端修复落地 |

## 三、`#12` / `#28` / `#39` 真机验收（15 条断言）

脚本：`check-1228.ps1` + `check-1228.mjs`（起本地后端与静态服务 → CDP 驱动 Edge → 关服务），原始输出见 `../shots/issue39-verify-2026-12-11/check.txt`。

| 断言 | 结果 |
| --- | --- |
| 已结束场次状态确认为 finished | PASS |
| **#39 已结束活动取消报名返回 409** | **PASS**（活动已结束，无法取消报名） |
| **#39 已结束活动取消后信用分不变** | **PASS**（80 → 80） |
| **#39 进行中活动取消报名返回 409** | **PASS**（活动已开始，无法取消报名） |
| 对照组：未开始活动可正常取消（API 200） | PASS |
| 进行中场次可进入管理页、出现「确认考勤」 | PASS |
| 提交后出现「考勤已提交：到场 1 人，爽约 0 人」 | PASS |
| 提交结果确为「到场 1 人、爽约 0 人」 | PASS |
| `#12` 提示在重新拉取 1.8s 后仍保留 | PASS |
| **`#28` 已结束活动不出现「取消报名」** | **PASS**（取消报名=false；参与状态区块=true） |
| **「全选到场」勾上全部人员** | **FAIL → DEF-09（#38）**，main 上 `ui.js` 无任何改动 |
| **对照组：未开始且已报名的活动有「取消报名」** | **FAIL → DEF-11（新）**，见下节 |

合计 15 条：通过 13，失败 2。

## 四、DEF-11：前端用 `new Date()` 解析后端 naive UTC 串，把"未开始"判成"已开始"

- 现场：`可取消补测局`（id 3，`status=open`，`start_time=2026-12-11 19:58:34` naive UTC，即 +5h）详情页**没有**「取消报名」按钮。
- 机制：后端所有时间是**不带偏移的 UTC 串**，`shared/format.js` 顶部已明确"只允许通过 `parseServerTime` 处理"。`activity.js` 新增的 `canLeave` 用了 `new Date(d.start_time).getTime() > Date.now()`，在 UTC+8 下把 `19:58` 当成**本地**时间 → 折算成 `11:58Z`，比当前 `14:58Z` 早 3 小时 → 判定"已开始"。
- 量化：**任何距开始不足 8 小时的活动，在 +8 时区都看不到「取消报名」**；本地实测 `new Date('2026-12-11T19:58:35') → 11:58:35Z`（过去），补 `Z` 后 `19:58:35Z`（未来）。
- 影响：报名的活动通常在数小时内开始，「取消报名」对绝大多数场次失效——比原 DEF-10 更伤可用性，标 P1。
- 一行修法：`import { parseServerTime }` → `parseServerTime(d.start_time).getTime() > Date.now()`（或直接用已有 `hasStarted(d.start_time)` 取反）。

## 五、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#39](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39) DEF-10 | 后端 4 条断言全绿、`#28` 已结束入口已隐藏；**前端时间判断引入 DEF-11**，暂不关闭 |
| [#38](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/38) DEF-09 | `2c8eed5` 上 `ui.js` 无改动，全选仍 FAIL，**保持 OPEN** |
| 新 Issue（DEF-11） | 由本轮验收新开，指向 `activity.js:298` 的 `new Date` |

## 六、目录

```
test-logs-2026-12-11/
├─ summary.md        汇总（脚本生成）
├─ pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt
└─ e2e/              11 张真机截图 + 控制台日志 + 机器可读汇总

../shots/issue39-verify-2026-12-11/  已结束详情 1 张 + 未开始对照 1 张 + check.txt
../shots/issue38-verify-2026-12-11/  管理页 3 张 + check.txt
```
