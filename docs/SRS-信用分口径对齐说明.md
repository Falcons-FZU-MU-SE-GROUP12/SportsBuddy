# SRS V3.1 与 Alpha/Beta 实现信用分口径对齐说明

> **文档目的**：消除需求规格说明书（`assignment3/srs/需求规格说明书V3.1.pdf`）与后端/前端实际实现之间的历史口径偏差，确立 **SportsBuddy Beta v0.2.0-beta** 唯一权威信用分规则与审计口径。  
> **生效日期**：2026-12-01（Beta Sprint Day 1）  
> **关联 Issue**：Alpha Issue #9（报名/取消）、#15（信用分规则）、Beta 任务 B2（信用分口径对齐与 `CreditLog` 审计日志）  
> **维护人**：产品组（张子乐、叶一凡）& 后端组（许博寓、张景天）& 算法组（蔡耀华）

---

## 一、背景与差异来源

在 Assignment 3 编写《需求规格说明书 V3.1》及早期原型前端（`src/frontend` 初始 mock 版本）时，信用分默认采用「初始 100 分、临期取消 −5 分、爽约 −15 分」的构想。

在 Alpha Sprint（2026-11-22，Issue #15）后端落地时，算法与后端组评估了校园运动高频组局的实际体验，发现「初始 100 分」会导致新用户缺乏正向激励成长空间（满分开局，签到无法再加分），且临期 −5 / 爽约 −15 的单次惩罚偏重。因此在后端 `src/backend/config.py` 中将规则调整为 **初始 80、签到 +2、临期取消 −2、爽约 −10、区间 [0, 100]、阈值 < 60 禁止报名**。

这一调整在 Alpha 阶段曾导致两处短暂漂移：
1. 前端 `domain.js` / `mock.js` 仍保留旧常量（100 / −5 / −15），出现「界面提示扣 5 分、后端实扣 2 分」的问题（已在 2026-11-26 Issue #9 修复，并在 `verify.mjs` H0 段加入静态常量锁）。
2. SRS V3.1 文档尚未同步修订，且 Alpha 阶段仅重算总分，用户无法查看历次信用分加减明细。

**Beta Sprint（B2）正式以本文档完成 SRS 与代码双向口径对齐，并新增 `CreditLog` 持久化审计流水表与 `GET /me/credit-logs` 接口。**

---

## 二、SRS V3.1 与 Alpha/Beta 代码口径对照表

| 规则维度 | SRS V3.1 早期草案 | Alpha / Beta 正式口径（权威标准） | 后端配置常量（`src/backend/config.py`） | 前端锁定常量（`shared/domain.js`） | 调整原因说明 |
|---|---|---|---|---|---|
| **新用户初始分** | 100 分 | **80 分** | `RELIABILITY_INITIAL = 80` | `RULES.DEFAULT_CREDIT = 80` | 为新用户留出 +20 分的正向履约成长空间，同时距 60 分禁报红线保有 2 次爽约容错缓冲 |
| **信用分区间** | [0, 100] | **[0, 100]**（闭区间截断） | `RELIABILITY_MIN = 0`, `RELIABILITY_MAX = 100` | `[0, 100]` | 上限封顶防刷分，下限归零不出现负分 |
| **按时签到加分** | 活动完成 +2 分 | **签到成功 +2 分**（考勤确认不再重复计分） | `RELIABILITY_COMPLETED_DELTA = 2` | `+2` | 及时正向反馈；`recalculate_reliability()` 合并 `checked_in` 与 `attended` 状态，保证同一场活动最多计一次 +2 |
| **临期取消窗口** | 开始前 2 小时内 | **开始前 120 分钟内** | `LATE_CANCEL_WINDOW_MINUTES = 120` | `RULES.LATE_CANCEL_HOURS = 2` | 保持一致，提前 ≥ 120 分钟取消不扣分，释放名额供他人报名 |
| **临期取消扣分** | −5 分 | **−2 分** | `RELIABILITY_LATE_CANCEL_DELTA = -2` | `RULES.LATE_CANCEL_PENALTY = 2` | 区分「提前告知但临期取消」与「无故放鸽子」，鼓励有事尽量点击取消而非直接爽约 |
| **活动爽约扣分** | −15 分 | **−10 分** | `RELIABILITY_NO_SHOW_DELTA = -10` | `RULES.NO_SHOW_PENALTY = 10` | 两次爽约即从 80 分降至 60 分警戒线，第三次跌破 60 分触发拦截，惩戒力度与可恢复性平衡 |
| **低分拦截阈值** | < 60 分限制报名 | **< 60 分禁止报名新活动（HTTP 403）** | `RELIABILITY_JOIN_THRESHOLD = 60` | `RULES.MIN_CREDIT_TO_JOIN = 60` | 恰好 60 分仍允许报名（已由 `test_issue15_credit_matrix.py` R7/R8 边界验证） |
| **发起人考勤归属** | 未明确 | **发起人不自动记为参与者（DEF-04 修复）** | `record_attendance()` 仅结算报名参与者 | 活动管理页仅展示真实报名参与者 | 防止活动人数虚增（如 3/2）与发起人信用分无条件虚增 |
| **变动审计记录** | SRS 规划“可追溯” | **Beta 新增 `credit_logs` 表 + `GET /me/credit-logs`** | ORM `CreditLog` + `_record_credit_log()` | “我的”页面「📜 信用分变动记录」卡片 | 让每一次 +2 / −2 / −10 都透明可查，提升用户对信用体系的信任度 |

---

## 三、权威计算公式与重算一致性保障

后端以 `src/backend/services.py` 中的 `recalculate_reliability(db, user)` 为唯一权威计算入口，基于用户在数据库中的全量有效历史记录重新计算：

$$
\text{reliability\_score} = \text{clamp}\Big(80 + 2 \times N_{\text{positive}} - 2 \times N_{\text{late\_cancel}} - 10 \times N_{\text{no\_show}},\; 0,\; 100\Big)
$$

其中：
- $N_{\text{positive}}$：该用户所有状态为 `checked_in` 或 `attended` 的报名记录数（同场活动签到后再由发起人确认到场，状态由 `checked_in` 转为 `attended`，**不会重复加分**）。
- $N_{\text{late\_cancel}}$：状态为 `cancelled` 且 `is_late_cancel = True`（在开场前 120 分钟内取消）的记录数。
- $N_{\text{no\_show}}$：状态为 `no_show`（发起人记录考勤时标记未到场）的记录数。
- `completed_count` 语义说明：仅统计考勤已确认到场（`attended`）的场次，未确认考勤的纯签到场次不计入 `completed_count`，但已计入信用分正向激励。

---

## 四、Beta 新增：`CreditLog` 审计流水规范

为解决 Alpha 阶段「用户只看到总分、不知道何时为何加减分」的透明度问题，Beta v0.2.0-beta 新增数据库表 `credit_logs`（ORM 模型 `CreditLog`）与只读查询接口 `GET /me/credit-logs?limit=50`（范围 `1..200`）。

| `event_type` | 触发动作 | `delta` 典型值 | `reason` 文案格式 |
|---|---|---|---|
| `initial` | 用户注册（`register_user`） | `0` | `新用户初始信用分` |
| `checkin` | 签到码或定位围栏签到成功（`check_in`） | `+2`（受上限 100 截断影响可能为 `0` 或 `+1`） | `按时签到「{activity.title}」` |
| `late_cancel` | 开场前 120 分钟内取消报名（`leave_activity`） | `-2`（受下限 0 截断影响） | `临期取消「{activity.title}」` |
| `revoke_checkin` | 已签到后在开场前取消报名（`leave_activity`） | `-2` 或 `-4`（视是否同时触发临期取消） | `取消已签到活动「{activity.title}」` |
| `no_show` | 发起人提交考勤标记缺席（`record_attendance`） | `-10`（受下限 0 截断影响） | `活动爽约「{activity.title}」` |

> **关键设计**：`delta` 记录实际生效分值差 `score_after - score_before`，严格与 `recalculate_reliability()` 的截断结果一致，避免在 0 分或 100 分边界处出现账目与余额不符。

---

## 五、防止口径再次漂移的工程护栏

1. **后端规则矩阵测试**：`src/backend/tests/test_issue15_credit_matrix.py`（12 条用例）与 Beta 新增 `src/backend/tests/test_beta_credit_logs_and_stats.py` 锁定全部加减分、边界截断与审计日志写入。
2. **前端静态常量断言**：`src/frontend/tools/verify.mjs` H0 段直接校验 `RULES.DEFAULT_CREDIT === 80`、`RULES.LATE_CANCEL_PENALTY === 2`、`RULES.NO_SHOW_PENALTY === 10`、`RULES.MIN_CREDIT_TO_JOIN === 60`。
3. **CI 自动门禁**：`.github/workflows/ci.yml` 在每次 `push` 与 `pull_request` 时自动运行后端 `pytest` 与前端 `verify.mjs`，任何单侧改动未同步都将立即红灯阻断合入。
