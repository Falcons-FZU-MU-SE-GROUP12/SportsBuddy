# SRS V3.1 与 Alpha/Beta 实现信用分口径对齐说明（Issue #35 / B10）

> **文档目的**：消除 `assignment3/srs/需求规格说明书V3.1.docx`（及 `.pdf`）与 Alpha/Beta 实际代码之间的信用分历史口径偏差（`defect-log.md` 中的 **DOC-02**），确立 **SportsBuddy Beta v0.2.0-beta** 唯一权威规则。  
> **维护人**：项目管理与后端组（黄致远、许博寓） · 关联 Issue：Alpha `#9` `#15`、Beta `#35`（B10）

---

## 一、SRS V3.1 与当前实现口径对照表

| 规则项 | SRS V3.1 早期草案 | Alpha / Beta 权威实现口径 | 后端常量（`src/backend/config.py`） | 前端常量（`src/frontend/frontend/src/shared/domain.js`） |
| --- | --- | --- | --- | --- |
| **新用户初始分** | 100 分 | **80 分** | `RELIABILITY_INITIAL = 80` | `RULES.DEFAULT_CREDIT = 80` |
| **分数区间** | [0, 100] | **[0, 100]**（自动截断） | `RELIABILITY_MIN = 0` / `RELIABILITY_MAX = 100` | `[0, 100]` |
| **按时签到加分** | 完成后 +2 | **签到成功 +2**（考勤确认不重复加分） | `RELIABILITY_COMPLETED_DELTA = 2` | `+2` |
| **临期取消窗口** | 开始前 2 小时内 | **开始前 120 分钟内** | `LATE_CANCEL_WINDOW_MINUTES = 120` | `RULES.LATE_CANCEL_HOURS = 2` |
| **临期取消扣分** | −5 分 | **−2 分** | `RELIABILITY_LATE_CANCEL_DELTA = -2` | `RULES.LATE_CANCEL_PENALTY = 2` |
| **爽约扣分** | −15 分 | **−10 分** | `RELIABILITY_NO_SHOW_DELTA = -10` | `RULES.NO_SHOW_PENALTY = 10` |
| **低分禁报红线** | < 60 分限制 | **< 60 分禁止报名（HTTP 403）；= 60 分允许报名** | `RELIABILITY_JOIN_THRESHOLD = 60` | `RULES.MIN_CREDIT_TO_JOIN = 60` |
| **发起人考勤归属** | 未显式约束 | **发起人不自动记为参与者（DEF-04 修复）** | `record_attendance()` 仅结算报名参与者 | 管理页仅列出真实报名参与者 |
| **变动流水审计** | 规划可追溯 | **Beta 新增 `credit_logs` 表与 `GET /me/credit-logs`** | `models.CreditLog` + `list_credit_logs()` | 支持按需查询历史变动明细 |

---

## 二、权威重算公式与防漂移约束

后端以 `src/backend/services.py` 中 `recalculate_reliability(db, user)` 为唯一计算入口：

```text
reliability_score = clamp(
    80
    + 2  * count(status in {checked_in, attended})
    - 2  * count(status == cancelled and is_late_cancel == True)
    - 10 * count(status == no_show),
    0,
    100,
)
```

### 自动化防漂移校验
1. **后端信用分矩阵测试**：`src/backend/tests/test_issue15_credit_matrix.py`（12 项边界用例）+ `src/backend/tests/test_beta_credit_logs_and_stats.py`（12 项流水与统计用例）；
2. **前端静态常量锁**：`src/frontend/tools/verify.mjs` H0 段断言强制校对 `DEFAULT_CREDIT=80`、`LATE_CANCEL_PENALTY=2`、`NO_SHOW_PENALTY=10`、`MIN_CREDIT_TO_JOIN=60`；
3. **归档声明**：`assignment3/srs/需求规格说明书V3.1.docx` / `.pdf` 作为作业三历史基线原件保留，自 Alpha Issue `#15` 与 Beta Issue `#35` 起所有信用分相关需求、测试、博客与答辩陈述均以本文档及 `src/backend/config.py` 为准。
