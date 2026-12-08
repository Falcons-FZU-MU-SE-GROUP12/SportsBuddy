# 测试记录 · 2026-12-08（Beta · 测试组）

被测版本：`c525fcd`（含 PR #25 合并 + 后端 `55a8c23` 部署提交）
首轮基线：`24189dc`　执行人：060725（王少杰）　环境：Windows / Python 3.14 / pydantic 2.12.5 / Node 22 / Edge（CDP）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **129 passed / 0 failed / 0 error**（约 23s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0（DEF-01 未复现超员） |
| 前端自检 | `node tools/verify.mjs` | **183/183**（含 DEF-05 的 J 段 5 项） |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |
| 公网只读冒烟 | 见 `../beta-testing/public-smoke-2026-12-08.md` | **6/6 通过**（health / 登录 / 列表 / 我的活动 / 提醒 / 一句话解析） |

E2E 链路：登录 → 找局列表 → 活动详情 → 报名 → **签到**（`POST /checkin`）→ 发起人考勤 → **评价**（`POST /reviews`）。

## 二、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#29](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/29) B4 测试 | E2E 覆盖签到与评价，可关；连带关闭 [#11](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/11)、[#14](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/14) |
| [#26](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/26) B1 DEF-05 | 已随 PR #25 合入，verify **183/183**（`pr25-merge/`） |
| [#27](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/27) B2 #12 | 截图 `docs/shots/issue12-manage-390.png`，公网同页可用（`docs/shots/beta-backend/issue32-b2-public-manage-attendance.png`） |
| [#28](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28) B3 #13 | 截图 `docs/shots/issue13-mine-390.png`、`issue13-organized-390.png`，公网同页可用 |
| [#30](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/30) B5 部署 | 后端公网 `https://sportmate-backend.fastapicloud.dev` 实测 200 |
| [#31](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/31) B6 前端托管 | **未落地**：GitHub Pages 全部 404 → DEF-07 |

## 三、目录

```
test-logs-2026-12-08/
├─ summary.md        汇总（脚本生成）
├─ pytest.txt        含 SUMMARY 行；junit.xml 为机器可读结果
├─ ruff.txt / race_probe.txt / verify.txt / e2e.txt
├─ e2e/              11 张截图（01-login-form … 11-review-submitted）
└─ pr25-merge/       PR #25 合入 main 后的复验（verify 183 项）
```

## 四、复现

```powershell
git clone https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy.git
cd SportsBuddy/src/backend
py -3.12 -m pip install -r requirements.txt -r requirements-dev.txt
py -3.12 -m pytest -q ; py -3.12 -m ruff check . ; py -3.12 tools/race_probe.py
cd ../frontend ; node tools/verify.mjs

# E2E（需两个服务 + Edge）
cd ../backend ; $env:SPORTMATE_DATABASE_URL="sqlite:///./e2e_beta.db" ; py -3.12 -m uvicorn main:app --port 8000
cd ../frontend ; node tools/server.mjs
node src/frontend/tools/e2e.mjs --out=docs/e2e
```

> 仓库用 `.python-version` 钉 3.12。若本机只有 Python 3.14，`pydantic==2.10.4` 无 cp314 轮子，需改用 2.12.5。
