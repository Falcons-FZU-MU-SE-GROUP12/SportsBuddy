# B7 一句话找局：匹配打分、时间窗放宽与 LLM 优雅降级说明（Issue #32）

> 归属：算法组 + 后端组（张竞天、于承昊、蔡耀华）  
> 关联 Issue：[#32 `[Beta][ALG] One-line creation with matching / LLM explanation`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/32)  
> 涉及源码：`src/backend/schemas.py`、`src/backend/services.py`、`src/backend/routers.py`

---

## 1. 架构与接口契约（规则引擎 + LLM 可选增强降级）

`GET /match/parse`（支持访客态可选鉴权）与 `POST /match/parse`（推荐中文长句使用）执行三段式链路：

1. **意图解析层（`parse_sentence_with_fallback`）**
   - 先运行本地可解释规则引擎 `parse_natural_language()`，提取 `sport`、`campus`、`skill_level`、`time_hint` 及对应 `available_from`/`available_to`（东八区转 UTC）。
   - 当 `use_llm=true` 且服务端配置了 `SPORTMATE_LLM_API_KEY` 时，调用 OpenAI 兼容 Chat Completions 接口补充缺省字段与自然语言说明；**未配置密钥、超时或返回非合法 JSON 时无感降级至规则引擎**，返回 `parse_source="rule"`、`llm_fallback=true`，绝不报错或白屏。
   - 对外口径统一为：**规则引擎解析 + LLM 可选降级**（公网默认未注入第三方付费 Key，因此默认走 `rule` 稳定路径）。
2. **加权匹配与时间窗放宽层（`match_activities` + `_execute_match_parse`）**
   - 严格按 `MatchQuery` 过滤并打分；当自然语言携带严格时间窗但返回 0 场时，自动放宽时间窗重查，并把每条命中结果的 `reason.relaxed` 置为 `true`，同时在 `summary` 中显式追加 `（该时段无完全匹配，已放宽时间）`，避免误导用户以为推荐的就是原时段。
   - 当无匹配或登录用户条件宽泛时，按用户画像（`favorite_sports` / `campus` / `skill_level`）兜底并标记 `relaxed=true`，同时始终生成可编辑的 `draft`（`title` / `sport` / `campus` / `skill_level` / `start_time` / `end_time` / `time_hint`）支持一键发起新局。
3. **可解释输出层（`MatchReason`）**
   - `reason.score_breakdown`：逐维分值明细（8 个键之和精确等于 `item.score`）。
   - `reason.relaxed`：布尔标记，前端可据此高亮“已放宽时间/条件”。
   - `reason.explanation`：按固定顺序用 ` · ` 拼接的可读推荐理由。

---

## 2. 打分权重表与 `score_breakdown` 字段契约

| `score_breakdown` 键 | 维度 | 权重/分值规则 | 说明 |
| --- | --- | --- | --- |
| `sport` | 运动项目 | 指定项目匹配 `+40.0`（不匹配硬过滤排除）；未指定 `+20.0` | 硬过滤维度 |
| `time` | 时间窗 | 严格时间窗有交集 `+25.0`（无交集排除）；未指定或放宽时间 `+12.5` | 支持自动放宽并标记 `relaxed=true` |
| `skill` | 水平要求 | 指定水平匹配或活动为 `any` 时 `+15.0`，不符 `+0.0`；未指定 `+7.5` | 软匹配维度 |
| `campus` | 校区 | 同校区 `+10.0`，跨校区或未指定 `+0.0` | 软加成，不硬排除 |
| `distance` | 地理距离 | 双方均有经纬度时 `round(20 / (1 + km), 2)`；超 `max_distance_km` 排除；缺定位 `+0.0` | 非线性衰减 |
| `reliability` | 发起人信用 | 发起人信用分 ≥ 80 时 `round(10 × score / 100, 2)`，否则 `+0.0` | 联动防爽约体系 |
| `favorite` | 常玩项目 | 仅当请求未指定 `sport` 且命中用户 `favorite_sports` 时 `+8.0` | 画像个性化加权 |
| `slots` | 余位状态 | `slots_left > 0` 加 `+2.0`，满员（`0`）扣 `-5.0` | 优先推荐尚可报名的局 |

> 对账示例（`明天下午想在旗山打羽球` → 命中「明天下午羽毛球双打」）：
> `sport(40.0) + time(25.0) + skill(7.5) + campus(10.0) + distance(0.0) + reliability(8.0) + favorite(0.0) + slots(2.0) = 92.5`。

---

## 3. 权重敏感性对比实验（自动化测试覆盖）

对应 `src/backend/tests/test_issue32_b7_scoring_and_relaxation.py` 中的 3 组对照用例：

| 对照场景 | 对比组 A | 对比组 B | 实测分差与排序结论 |
| --- | --- | --- | --- |
| **1. 同校区 vs 跨校区** | 旗山校区同项目（`campus=10.0`） | 铜盘校区同项目（`campus=0.0`） | 精确差 **`+10.0`**，同校区稳居第 1，跨校区不被硬过滤仍保留为备选 |
| **2. 有余位 vs 已满员** | 可报名 `slots_left=4`（`slots=+2.0`） | 满员 `slots_left=0`（`slots=-5.0`） | 精确差 **`+7.0`**，有空位活动稳定排在满员活动之前 |
| **3. 距离衰减 vs 无定位** | 同点 `0 km`（`distance=20.0`） vs 远场（`0 < d < 20`） | 未标经纬度（`distance=0.0`） | 排序严格满足 `近场 > 远场 > 无定位`，缺定位不崩溃 |

---

## 4. 验证记录

- 自动化测试：
  - `src/backend/tests/test_issue32_nlp_and_b2_b3_integration.py`（6 项）
  - `src/backend/tests/test_issue32_b7_scoring_and_relaxation.py`（6 项：breakdown 对账、时间窗放宽标记与文案、3 组敏感性对比、LLM 缺 Key/非法 JSON 优雅降级）
  - `src/backend/tests/test_beta_negative_2026_12_09.py`（B7 负向入参校验 11 项）
  - 全量后端 `pytest` 全部通过、`ruff check .` 0 错误
- 公网实测截图：[`docs/shots/beta-backend/issue32-b7-breakdown-and-relaxed.png`](shots/beta-backend/issue32-b7-breakdown-and-relaxed.png)
