# Beta 回归报告 · 2026-12-08

> 角色：测试（王少杰）　对应 Issue：B4 = [#29](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/29)
> 一句话：**合并 #36 后的 main 全绿；B4 的证据今天已经拿到手，不用等任何人。**

## 一、结论

1. **main（24189dc）回归全绿**：pytest 129/129、ruff 0 问题、并发探针 exit 0、前端 verify 178/178、真实浏览器 E2E 9/9。
2. **B4 今天可关**：E2E 主链路已覆盖「登录 → 列表 → 详情 → 报名 → 签到 → 考勤 → 评价」，签到与评价两段都有 PASS 行和截图，#11 / #14 的验收证据成立。
3. **B1/B2/B3 仍卡在没合 PR #25**：代码和证据 11/29 就在分支上，和当前 main 只冲突 `WORKLOG.md` 一个文件。我复验只要 10 分钟，但得先有人合。
4. **没测的**：公网环境。当时 B5 只有部署代码，没有实例。（→ 当天稍后已部署并补测，见第八节）

## 二、被测版本与环境

| 项 | 值 |
| --- | --- |
| 仓库 | Falcons-FZU-MU-SE-GROUP12/SportsBuddy |
| commit | `24189dc` Merge pull request #36 from feat/beta-backend-b5-b8 |
| 提交日期 | 2026-12-08 |
| 工作副本 | `D:\EE308\1\repo` |
| OS | Windows |
| Python | 3.14（`py -3.14`）；本机 3.8 装不了 SQLAlchemy 2.1.2 |
| 依赖 | fastapi 0.115.6 / SQLAlchemy 2.1.2 / **pydantic 2.12.5** |
| Node | v22.23.2 |
| 浏览器 | Edge（E2E 走 CDP 无头） |

> `requirements.txt` 钉的是 `pydantic==2.10.4`，它没有 cp314 轮子，3.14 上装会失败。本次用 2.12.5 跑通，功能无差异 —— 这条要写进 README（属 #35 文档同步）。

## 三、执行结果

| 检查项 | 命令 | 结果 | 证据 |
| --- | --- | --- | --- |
| 后端全量 | `py -3.14 -m pytest -q` | **129 passed / 0 failed / 0 error**（约 18–22s） | `pytest.txt`、`junit.xml` |
| 代码规范 | `py -3.14 -m ruff check .` | All checks passed | `ruff.txt` |
| 并发回归 | `py -3.14 tools/race_probe.py` | exit 0，容量守住 | `race_probe.txt` |
| 前端自检 | `node tools/verify.mjs` | 全部通过：178 项 | `verify.txt` |
| 真实 E2E | `node src/frontend/tools/e2e.mjs --out=...` | 9 步全过，11 张截图 | `e2e.txt`、`e2e\` |

E2E 的 9 步：登录 → 找局列表 → 活动详情 → 报名（POST /activities/{id}/join）→ 签到（POST /checkin）→ 发起人考勤 → 出现「评价同场伙伴」→ 评价页 → 提交评价（POST /reviews）。截图 `01-login-form` … `11-review-submitted`。

## 四、这次回归证明了什么、没证明什么

**证明了**

- 后端 129 个用例（含 #36 新加的边界/并发、信用分流水、匹配与搜索、#30–#33 验收）在干净库上全过，没有回归。
- 签到与评价在真实后端 + 真实浏览器下能走通，不是 mock。
- DEF-01 并发超员在本次探针下未复现。

**没证明**

- 并发探针只跑一次，「未复现」不等于「不可能」。要更强结论就连跑 3 次，或在 Render 上压一次。
- `verify.mjs` 的 178 项是 **PR #25 合并前** 的数字；PR #25 承诺的是 183 项（多出的 5 项是 DEF-05 图标的断言）。合了之后必须重跑。
- #12 管理页、#13 我的活动两个页面的真实后端证据在 PR #25 里，本次 main 上没有对应截图。
- 公网环境未测。

## 五、发现的问题（口径类，不是代码缺陷）

| 编号 | 现象 | 影响 | 建议 |
| --- | --- | --- | --- |
| DOC-01 | 后端用例数三个版本：README 写 **76**、11/28 提交消息写 **80**、今天实测 **129** | 助教对照博客会认为数据不实 | 以 129 为准，改 README；博客只引用一次并注明日期 |
| DOC-02 | 信用分口径：SRS 写初始 100 / 临期 −5，实现是 80 / +2 / −10 / −2（PR #25 说明里已指出） | 答辩被追问会失分 | 归到 #35 文档同步，SRS 与 README 一起改 |

两条都建议记进 #35，别在总结博客里出现第二套数字。

## 六、复现命令

```powershell
# 一键（推荐）：结果落盘到 records\<日期>\
pwsh -File D:\EE308\1\run-checks.ps1

# 只要后端四项，不跑浏览器
pwsh -File D:\EE308\1\run-checks.ps1 -SkipE2E

# 手工跑 E2E（两个终端）
cd D:\EE308\1\repo\src\backend
$env:SPORTMATE_DATABASE_URL="sqlite:///./e2e_beta.db"
py -3.14 -m uvicorn main:app --port 8000
cd D:\EE308\1\repo\src\frontend ; node tools/server.mjs
cd D:\EE308\1\repo ; node src/frontend/tools/e2e.mjs --out=D:\EE308\1\records\2026-12-08\e2e
```

## 七、证据清单

```
D:\EE308\1\records\2026-12-08\
├─ summary.md          本次汇总（脚本自动生成）
├─ pytest.txt          129 项原始输出
├─ junit.xml           机器可读结果，可导入 Excel 做用例统计
├─ ruff.txt            规范检查
├─ race_probe.txt      并发探针
├─ verify.txt          前端 178 项
├─ e2e.txt             9 步明细
├─ e2e\                11 张截图 + e2e-summary.json
├─ backend.log/.err    后端运行日志
└─ front.log/.err      静态服务日志
```

## 八、当天晚些时候的更新（main 已推进到 c525fcd）

本节写于 `24189dc` 那份记录之后，用于保持台账与实际一致，不覆盖上面的原始数据。

| 变化 | 结果 |
| --- | --- |
| PR #25 已合入 main（本地合并提交 `1c582f3`，冲突仅 `WORKLOG.md`） | 合入后 pytest **129**、verify **183**、E2E **9/9** 全绿 |
| main 推进到 `c525fcd`（又并入后端 `55a8c23` 部署提交） | 复跑：pytest **129 passed** / ruff 0 / 探针 exit 0 / verify **183**，见 `records\2026-12-08-main\` |
| 后端公网已上线：`https://sportmate-backend.fastapicloud.dev` | 只读冒烟 6/6 通过（health、登录、列表、我的活动、提醒、一句话解析），详见 `公网冒烟记录-2026-12-08.md` |
| 前端仍未公网托管 | `falcons-fzu-mu-se-group12.github.io` 及子路径全部 404，无 `gh-pages` 分支 → DEF-07 |

`a23671f`（我当时测的那棵树）与 `origin/main` 的差异只有：docs/截图/README/`requirements.txt`（`fastapi` → `fastapi[standard]`）和新增 `.python-version`（3.12），**没有任何 `.py` 源码改动**。所以前面那轮的测试结论对当前 main 仍然成立。
