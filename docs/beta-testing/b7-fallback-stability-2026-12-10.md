# B7 一句话匹配 LLM 降级稳定性复测记录 · 2026-12-10（Beta Day 3）

- **执行人**：于承昊（832401322，后端组）
- **关联 Issue**：[`#32 [Beta][ALG] One-line creation with matching / LLM explanation`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/32)
- **被测公网后端**：https://sportmate-backend.fastapicloud.dev（Deployment `ad99b340-ed94-4ec3-a720-fef0f290ae8a`）

---

## 一、本地深度降级稳定性回归用例（新增 5 项）

在 Day 2 四类故障回归（缺 Key / 超时 / HTTP 500 / 畸形 HTML）的基础上，Day 3 新增 [`src/backend/tests/test_day3_b7_fallback_stability.py`](../../src/backend/tests/test_day3_b7_fallback_stability.py) 覆盖 5 类进阶异常与连续稳定性场景：

| 用例名 | 模拟异常 / 场景 | 预期与实测结果 |
| --- | --- | --- |
| `test_b7_fallback_when_llm_returns_non_dict_json_array` | LLM 返回合法 JSON 但根节点为数组 `["篮球","旗山校区"]` | **PASS** — HTTP 200，`parse_source="rule"`，`llm_fallback=True`，草稿保留规则解析结果 |
| `test_b7_fallback_when_llm_response_missing_choices_key` | LLM 网关返回 200 错误体 `{"error": ...}` 缺失 `choices` | **PASS** — HTTP 200，安全回落规则引擎，草稿含 `羽毛球`/`铜盘校区`/`beginner` |
| `test_b7_llm_hallucinated_values_are_sanitized_without_crashing` | LLM 幻觉输出白名单外字段（`冰球`/`火星校区`/`god_mode`/`下个世纪`） | **PASS** — HTTP 200，非法值全部被白名单清洗过滤，保留规则抽取结果且不崩溃 |
| `test_b7_fallback_when_llm_connection_refused_urlerror` | 上游网关连接被拒（`URLError("connection refused")`） | **PASS** — HTTP 200，回落规则引擎并正确识别同义词 `撸铁→健身`、`熟练→advanced` |
| `test_b7_repeated_fallback_calls_are_deterministic_and_stable` | 连续 10 次交替 `GET`/`POST /match/parse`（`use_llm=true/false` 混排） | **PASS** — 10/10 返回 200，10 次抽取结果与草稿标题完全一致（确定性 100%） |

- 与原有 B7 测试（`test_issue32_nlp_and_b2_b3_integration.py`、`test_issue32_llm_fallback_hardening.py`、`test_beta_negative_2026_12_09.py`）合并运行，全量 `pytest` **164 passed / 0 failed**，`ruff` **0 errors**。

---

## 二、公网连续 10 次 B7 降级稳定性实测（2026-12-10）

在公网无 LLM API Key 环境下，对 `https://sportmate-backend.fastapicloud.dev` 连续发起 10 次只读请求（覆盖 `GET`/`POST`、`use_llm=true/false`、访客态/登录态、未收录运动与纯空格输入）：

| 序号 | 方法 | 测试语料 / 参数 | HTTP | 耗时 | 实测返回关键字段 |
| --- | --- | --- | --- | --- | --- |
| #01 | `GET` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=true`) | **200** | 735.9 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |
| #02 | `GET` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=false`) | **200** | 737.6 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |
| #03 | `POST` | `明天下午旗山校区打羽毛球新手` (`use_llm=true`) | **200** | 703.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=2`, `draft.sport="羽毛球"` |
| #04 | `POST` | `周末想找人打网球` (`demo_lisi`, `use_llm=true`) | **200** | 753.2 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="网球"` |
| #05 | `POST` | `铜盘校区打乒乓球一般水平` (`use_llm=true`) | **200** | 895.9 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="乒乓球"` |
| #06 | `GET` | `我想去打保龄球`（未收录运动，`use_llm=true`） | **200** | 977.8 ms | `parse_source="rule"`, `llm_fallback=True`, `count=4`, `draft.sport=None` |
| #07 | `GET` | `"  "`（纯空格边界，`use_llm=true`） | **200** | 770.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=4`, `draft.sport=None` |
| #08 | `POST` | `明早晨跑五公里旗山` (`demo_lisi`, `use_llm=true`) | **200** | 948.8 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="跑步"` |
| #09 | `POST` | `后天下午怡山校区撸铁熟练` (`use_llm=true`) | **200** | 1,103.8 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="健身"` |
| #10 | `POST` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=true`) | **200** | 849.7 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |

- **稳定性结论**：10/10 成功率 **100%**（0 次 5xx/超时），响应耗时 min **703.4 ms** / avg **847.6 ms** / max **1,103.8 ms**；所有降级分支均返回可渲染 `summary` 与可编辑 `draft`。
