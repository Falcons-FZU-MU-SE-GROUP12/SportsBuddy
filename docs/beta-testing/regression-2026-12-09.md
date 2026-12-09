# 回归报告 · 2026-12-09（Beta Day 1）

- 被测版本：`d18c73e`（`fix(manage): keep flash message after attendance submit (#12)`），分支 `test/2026-12-09`
- 运行环境：Windows + Python 3.14.7（pydantic 2.12.5 / SQLAlchemy 2.1.2）+ Node v22.23.2 + Edge
- 执行人：王少杰（测试）
- 原始记录：`docs/test-logs-2026-12-09/`

## 一、结果

| 检查项 | 结果 | 关键数字 |
| --- | --- | --- |
| 后端 pytest | PASS | **142** 项 / 失败 0 / 错误 0 / 跳过 0（22.55s） |
| 代码规范 ruff | PASS | All checks passed |
| 并发探针 DEF-01 | PASS | 本次未复现超员（不能据此判定竞态已消除） |
| 前端 verify | PASS | **197** 项全部通过 |
| 真实浏览器 E2E | PASS | 9 步全通（登录→找局→详情→报名→签到→结束→评价→提交） |

E2E 提交链路实测结论：`demo` 账号体系外新注册账号可完成"报名 → 签到（签到码）→ 活动结束 → 评价同场伙伴 → 分数写入"，共 11 张过程截图。

## 二、与 12/8 的差异（写日志时必须注意）

| 项 | 12/8 | 12/9 | 原因 |
| --- | --- | --- | --- |
| pytest | 129 | **142** | 今日新增 13 条 B7/B8 负向用例 |
| 前端 verify | 183 | **197** | main 新增 K 段覆盖 `#13` 我的活动 |
| 被测 commit | `f6c6504` | `d18c73e` | 17 个提交，含前端托管与 `#12` `#28` 修复 |

## 三、新增负向用例（13 条，全部通过）

新增文件：`src/backend/tests/test_beta_negative_2026_12_09.py`

**B7 `GET/POST /match/parse`**
- 缺 `q`、`q` 过短（1 字）、过长（121/130 字）→ 422，不返回 500
- `limit=0`、`limit=51` → 422
- 无法识别的运动（"打保龄球"）→ 200，`count>=0`，仍返回可编辑草稿，前端不会白屏
- 纯空格查询 → 200，不崩
- `use_llm=false` → `parse_source=rule`
- 草稿字段完整性：`title` / `sport` / `campus` / `skill_level` / `time_hint`

**B8 `GET /reminders`**
- 未登录 → 401
- 返回结构包含 `activity` / `starts_in_minutes` / `message`，且 `starts_in_minutes >= 0`

结论：现有实现对上述异常输入**全部按预期处理，未发现新缺陷**。`#32` 的"健壮性"这一项可以据此写验收意见；`#32` 的描述仍建议改为"规则引擎 + LLM 可选降级"（`parse_source=rule`，未配 `SPORTMATE_LLM_API_KEY`）。

## 四、今天发现并修掉的问题

### DEF-08（新登记，产品侧默认值风险）

`src/frontend/frontend/index.html` 第 36–37 行把 `useMock` 设为 `false`、`apiBaseUrl` 设为 `https://sportmate-backend.fastapicloud.dev`。后果：

1. **本地开发/本地 E2E 默认打到公网生产库**，本地新建的账号在生产库不存在 → 登录 401，E2E 第一步即断；
2. 断网环境下打开页面会白屏（没有本地后端兜底）；
3. 任何人本地压测都可能写脏生产数据。

建议：保留答辩用默认值可以，但必须在 README 明确"本地验证需加 `?api=http://127.0.0.1:8000`"，且测试脚本不得依赖默认值。

### 测试工具修复（非产品代码）

- `src/frontend/tools/e2e.mjs`：新增 `webUrl(hash, extra)`，修掉 `${WEB}?mock=0#/x` 在 `WEB` 自带 `?api=` 时把参数拼坏的问题（表现为 405），两处跳转已改用该函数；
- `run-checks.ps1`（本地工作台）：E2E 前自动注入 `E2E_WEB=...?api=http://127.0.0.1:8000`；修掉汇总行为空时的空值崩溃。

## 五、今天未覆盖（明日补）

- `#12` 考勤提交后 flash 提示保留：需要用组织者账号走一次"考勤提交"，E2E 当前只覆盖参与者视角；
- `#28` 已结束活动隐藏"取消报名"按钮：`09-detail-finished.png` 可目视确认，但尚无自动断言。

## 六、复跑方式

```powershell
cd D:\EE308\1\repo
git checkout test/2026-12-09
pwsh -File D:\EE308\1\run-checks.ps1 -Date 2026-12-09
```

约 5–6 分钟，含 E2E。仅跑接口与静态检查加 `-SkipE2E`，约 1 分钟。
