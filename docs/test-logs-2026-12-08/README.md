# 测试记录 · 2026-12-08（Beta · 测试组）

被测版本：`24189dc` — Merge pull request #36 from feat/beta-backend-b5-b8（2026-12-08）
执行人：060725（王少杰）　环境：Windows / Python 3.14 / pydantic 2.12.5 / Node 22 / Edge（CDP）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **129 passed / 0 failed / 0 error**（22.6s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0（DEF-01 未复现超员） |
| 前端自检 | `node tools/verify.mjs` | 178/178 |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |

E2E 链路：登录 → 找局列表 → 活动详情 → 报名 → **签到**（`POST /checkin`）→ 发起人考勤 → **评价**（`POST /reviews`）。

## 二、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#29](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/29) B4 测试 | E2E 覆盖签到与评价，可关；连带关闭 [#11](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/11)、[#14](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/14) |
| [#26](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/26) B1 DEF-05 | 见 `pr25-merge/`：合入 PR #25 后 verify **183/183** |
| [#27](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/27) #28 B2/B3 | 截图见 `docs/shots/issue12-manage-390.png`、`issue13-*.png` |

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
cd SportsBuddy
py -3.14 -m pip install fastapi==0.115.6 "uvicorn[standard]==0.34.0" SQLAlchemy==2.1.2 pydantic==2.12.5 pytest==8.3.4 httpx==0.28.1 ruff==0.17.6 -i https://mirrors.aliyun.com/pypi/simple/

cd src/backend ; py -3.14 -m pytest -q ; py -3.14 -m ruff check . ; py -3.14 tools/race_probe.py
cd ../frontend ; node tools/verify.mjs

# E2E（需两个服务 + Edge）
cd ../backend ; $env:SPORTMATE_DATABASE_URL="sqlite:///./e2e_beta.db" ; py -3.14 -m uvicorn main:app --port 8000
cd ../frontend ; node tools/server.mjs
node src/frontend/tools/e2e.mjs --out=docs/e2e
```

> `requirements.txt` 钉 `pydantic==2.10.4`，在 Python 3.14 上没有 cp314 轮子装不上，需覆盖为 2.12.5。属 #35 文档同步。
