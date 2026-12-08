# PR #25 验收单（B1 / B2 / B3）

> 结论：**可以合。** 我已在本机把 PR #25 合进当前 main 并跑完全量，四项全绿，没有回归。
> 合完之后 #26 / #27 / #28 三个 Issue 即可关闭，B1+B2+B3 共 8 点到手。

## 一、为什么它一直没关

- PR #25「fix(icons): DEF-05 emoji mapping + #11–#14 frontend evidence」，11/29 开，15 个提交，到今天还 open。
- 分支基于 11/28 的 main；今天 main 已经被 PR #36（B5–B8 后端）推进了 6 个提交。
- 我本地做过 `merge-tree`：**只冲突 `WORKLOG.md` 一个文件**，其余 14 个文件自动合并。

## 二、合并冲突怎么解（给操作的人）

冲突只有 WORKLOG.md，且是"两边各自加了一行"：

- main 侧新增：`2026-12-08 | snowball6657 | ... Beta 后端 B5–B8 ...`
- PR 侧新增：`2026-11-28 | <GitHub 用户名> | ... activity.js ...` —— **和表里已有的 2026-11-28 Haoze Li 那行内容重复**

**解法：保留 main 侧那一行，删掉 PR 侧的重复占位行。** 不要整份取一边，会把 12-08 的后端记录丢掉。

## 三、验收矩阵（实测，非推测）

测试版本：`a23671f`（origin/main 24189dc + PR #25 合并）
环境：Windows / Python 3.14 / pydantic 2.12.5 / Node 22 / Edge 无头

| 卡 | 验收点 | 怎么验 | 实测 | 证据 |
| --- | --- | --- | --- | --- |
| **B1** #26 | 运动图标显示 emoji，不再是英文键名 | `node tools/verify.mjs` 的 J 段 5 项 | **183/183 通过**（合并前 178） | `records\2026-12-08-pr25\verify.txt` |
| **B1** #26 | 图上真的没有 `basketball 篮球` 这种串 | 抽检 `docs/shots/issue12-manage-390.png` | 芯片显示「篮球」，无英文键名 | 截图本身 |
| **B2** #27 | #12 管理活动页真实后端 UI | 看 `docs/shots/issue12-manage-390.png`（`?mock=0`） | 签到码 8-7-6-9、到场情况（成员A/B 已到场、成员C 爽约、发起人已到场）、全选/重新提交考勤齐全 | `docs/shots/` |
| **B3** #28 | #13 我的活动页真实后端 UI | `issue13-mine-390.png` + `issue13-organized-390.png` | 「我报名的」「我发起的」两个 tab 都有真实状态与操作入口 | `docs/shots/` |
| 回归 | 后端没被前端改动带崩 | `py -3.14 -m pytest -q` | **129 passed / 0 failed** | `pytest.txt`、`junit.xml` |
| 回归 | 规矩没破 | `py -3.14 -m ruff check .` | All checks passed | `ruff.txt` |
| 回归 | 并发没退化 | `py -3.14 tools/race_probe.py` | exit 0 | `race_probe.txt` |
| 回归 | UI 主链路没坏 | `node src/frontend/tools/e2e.mjs` | **9/9 步通过，11 张截图** | `records\2026-12-08-pr25-e2e\e2e\` |

## 四、这次没验的（别在博客里写成"全验过"）

- 真机移动端（只在 390×844 视口模拟过）。
- #12 页面的"重新提交考勤"真实点击流程：截图是状态证据，E2E 里考勤是走 API 触发的（脚本注释里写明这是有意为之）。
- 公网环境（Render）下的同一套页面。

要在答辩上扛住追问，建议合并后自己再点一遍「记录考勤 → 重新提交 → 看信用分变化」这条，5 分钟。

## 五、复现命令

```powershell
cd D:\EE308\1\repo
git fetch origin pull/25/head:pr25-review
git switch -c merge/pr25 origin/main
git merge --no-ff pr25-review      # 只冲突 WORKLOG.md，按第二节解
pwsh -File D:\EE308\1\run-checks.ps1 -Date "2026-12-09-pr25"
```

合完想回到干净 main：

```powershell
git switch --detach origin/main
git branch -D merge/pr25
```

## 六、合并后必做的三件事

1. 重跑一次 `run-checks.ps1`，把 `summary.md` 存成 `docs/test-logs-<日期>/` 提交（Issue #26–#28 要求"commit 引用 Issue"）。
2. 关 #26 / #27 / #28，评论模板见 `Issue评论-可复制.md`。
3. 顺手把 README 里的 `76 tests` 改成实测数（属 #35）。
