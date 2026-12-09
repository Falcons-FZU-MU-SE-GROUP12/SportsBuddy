# 测试记录 · 2026-12-09（Beta Day 1）

被测版本：`d18c73e`（`fix(manage): keep flash message after attendance submit (#12)`）
证据提交：`e802d35`　执行人：060725（王少杰）　环境：Windows / Python 3.14.7 / pydantic 2.12.5 / Node 22 / Edge（CDP）

## 一、结果

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **142 passed / 0 failed / 0 error**（22.55s） |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0（DEF-01 未复现超员，不等于竞态已排除） |
| 前端自检 | `node tools/verify.mjs` | **197/197**（新增 K 段覆盖 #13 我的活动） |
| 真实 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 步**，11 张截图 |

E2E 链路：登录 → 找局列表 → 活动详情 → 报名 → **签到**（签到码）→ 活动结束 → **评价**（5 分写入）。

## 二、与 12/08 的差异

| 项 | 12/08 | 12/09 |
| --- | --- | --- |
| 被测 commit | `f6c6504` | `d18c73e`（+17 提交，含前端托管与 `#12` `#28` 修复） |
| pytest | 129 | **142**（新增 13 条 B7/B8 负向用例） |
| 前端 verify | 183 | **197** |

## 三、今日新增

- `src/backend/tests/test_beta_negative_2026_12_09.py`：13 条负向用例（`/match/parse` 入参边界、草稿字段、`/reminders` 鉴权与结构），全部通过，未发现新缺陷。
- `src/frontend/tools/e2e.mjs`：新增 `webUrl()`，修掉 `${WEB}?mock=0` 在 `WEB` 自带 `?api=` 时的参数拼接错误（表现为 405）。
- 新登记 **DEF-08**：`index.html` 默认连公网生产库，本地验证不显式加 `?api=` 会 401。详见 `../beta-testing/regression-2026-12-09.md`。

## 四、对应 Issue

| Issue | 结论 |
| --- | --- |
| [#32](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/32) B7 一句话匹配 | 负向健壮性通过（见上）；**未关闭**，待描述改为"规则引擎 + LLM 可选降级"后由 PM 决定 |
| [#33](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/33) B8 通知中心 | 后端 6 项回归已有覆盖，前端页面联调未复测；**未关闭** |
| [#12](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/12) / [#28](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/28) | 修复已在 main，flash 保留与"取消按钮隐藏"两条尚未自动化，列为 12/10 补测 |

## 五、目录

```
test-logs-2026-12-09/
├─ summary.md        汇总（脚本生成）
├─ pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt
└─ e2e/              11 张截图（01-login-form … 11-review-submitted）
```

## 六、复现

```powershell
git clone https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy.git
cd SportsBuddy
git checkout d18c73e
pwsh -File D:\EE308\1\run-checks.ps1 -Date 2026-12-09
```

约 5–6 分钟（含 E2E）；只跑接口与静态检查加 `-SkipE2E`，约 1 分钟。
