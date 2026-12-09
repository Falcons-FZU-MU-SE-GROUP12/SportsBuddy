# B8 通知中心后端接口与联调说明（Issue #33）

> 归属：后端组（张鑫宇） · 关联 Issue：[#33 `[Beta][FE/BE] Notification centre polish`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/33)  
> 涉及源码：`src/backend/routers.py`、`src/backend/services.py`、`src/backend/converters.py`、`src/backend/schemas.py`

---

## 一、接口定义：`GET /reminders`

需要登录鉴权（`Authorization: Bearer <token>`；未登录返回 `401`）。

### 查询参数（全部可选，向后兼容）

| 参数 | 类型 | 默认值 | 校验范围 | 说明 |
| --- | --- | --- | --- | --- |
| `within_hours` | `int \| null` | `null`（不限） | `1–720` | 仅返回未来 N 小时内开始的活动，超界返回 `422` |
| `limit` | `int` | `50` | `1–100` | 返回条数上限，超界返回 `422` |

### 响应元素（`ReminderOut`）

```json
{
  "activity": { "...": "ActivityOut" },
  "starts_in_minutes": 95,
  "message": "「今晚篮球半场 3v3」还有约 1 小时开始",
  "urgency": "imminent",
  "role": "participant"
}
```

| 字段 | 取值与含义 | 前端通知中心用途 |
| --- | --- | --- |
| `urgency` | `imminent`（≤120 分钟）/ `today`（≤24 小时）/ `upcoming`（>24 小时） | 红点加急高亮 / 临近取消窗口提醒 |
| `role` | `organizer`（我发起的）/ `participant`（我报名的） | 区分跳转「管理活动」或「去签到」 |
| `starts_in_minutes` | 非负整数，距离开始的剩余分钟数 | 排序与倒计时展示 |
| `message` | 中文可读倒计时文案 | 直接渲染列表主文案 |

---

## 二、业务过滤与边界规则

1. **自动排除**：过去活动（`start_time <= now`）、已取消活动（`cancelled`）、已完赛活动（`finished`）、用户已取消报名的活动均不返回；
2. **排序与去重**：按 `start_time` 升序排列（最近一场置顶），发起人/报名人同一活动只出现 1 次；
3. **空态返回**：新用户或无未来活动时返回 `200 []`（前端渲染友好空态，不挂红点）；
4. **统计口径一致**：`GET /me/stats` 中的 `upcoming_reminders_count` 与 `len(GET /reminders)` 严格一致。

---

## 三、测试覆盖

- Alpha 回归：`src/backend/tests/test_issue16_reminders_acceptance.py`（3 项）
- Beta Day 1 回归：`src/backend/tests/test_issue33_reminders_beta.py`（3 项）
- Beta Day 1 负向：`src/backend/tests/test_beta_negative_2026_12_09.py`（2 项）
- Beta Day 2 通知中心强化：`src/backend/tests/test_issue33_b8_notification_centre_polish.py`（5 项：时间窗过滤与 limit、422 入参边界、urgency/role 分类、签到后完赛前保留/完赛后移除、与 `/me/stats` 一致性）
