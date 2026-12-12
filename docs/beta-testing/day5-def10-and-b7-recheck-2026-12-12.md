# Beta Day 5（2026-12-12）DEF-10 后端复核与 B7 降级链路复测记录

- **执行人**：于承昊（832401322，后端组）
- **关联 Issue**：[`#39 DEF-10`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39) · [`#32 B7 一句话匹配与降级`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/32)
- **被测版本与线上部署**：`main@95b5fdf` / FastAPI Cloud Deployment **`1a7a8b46-9429-48f3-a204-09e8ec0200f8`**

---

## 一、DEF-10（`#39`）后端最终复核

### 1. 本地专项回归（9/9 全部通过）
在 `main@95b5fdf` 上联合运行团队两组 DEF-10 后端守护套件：

| 测试文件 | 用例数 | 覆盖要点 | 结果 |
| --- | --- | --- | --- |
| `src/backend/tests/test_issue39_def10_leave_guard.py` | 6 | 已结束、考勤完赛、已取消、进行中、开赛临界点均 409 不扣分；正常提前/临期取消回归 | **6 passed** |
| `src/backend/tests/test_day4_leave_guard_2026_12_11.py` | 3 | 测试组独立补齐的已结束/进行中/未开始 3 条守护用例 | **3 passed** |

- 合计 **9 passed / 0 failed**（3.23s），`ruff check .` **0 errors**。

### 2. 公网 `1a7a8b46` 真库零脏写复核
使用 `demo_lisi` 对公网历史已结束局 `id=1`（`上周羽毛球热身局`，`status="finished"`）发起 `DELETE /activities/1/join`：
- **HTTP 状态与响应**：**409**（1,732.6 ms），`{"detail":"活动已结束，无法取消报名","error":"service_error"}`
- **不变量确认**：信用分 **82 → 82**、信用流水 **2 → 2**、活动参与人数 **1 → 1**，确认后端兜底防线在线上持续生效。

---

## 二、B7（`#32`）降级链路最终复测

### 1. 本地 B7 完整套件（20/20 全部通过）

| 测试文件 | 用例数 | 覆盖要点 | 结果 |
| --- | --- | --- | --- |
| `tests/test_issue32_nlp_and_b2_b3_integration.py` | 6 | GET/POST `/match/parse`、超时降级、LLM 增强合并、访客态与 B2/B3 联调 | **6 passed** |
| `tests/test_issue32_llm_fallback_hardening.py` | 4 | 缺 Key / 超时 / HTTP 500 / 畸形 HTML 4 类故障降级 | **4 passed** |
| `tests/test_day3_b7_fallback_stability.py` | 5 | 非 dict 数组 / 缺 `choices` / 幻觉字段清洗 / `URLError` / 连续 10 次幂等 | **5 passed** |
| `tests/test_day2_match_contract_2026_12_10.py` | 5 | 测试组 `/match/parse` 响应契约回归 | **5 passed** |

- 合计 **20 passed / 0 failed**（2.89s），并包含 `test_beta_negative_2026_12_09.py` 全部 B7 负向用例（全量 181 项全绿）。

### 2. 公网 `1a7a8b46` 连续 10 轮 B7 降级实测（2026-12-12）

| 序号 | 方法 | 语料 / 场景 | HTTP | 耗时 | 实测核心返回 |
| --- | --- | --- | --- | --- | --- |
| #01 | `GET` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=true`) | **200** | 2,415.5 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |
| #02 | `GET` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=false`) | **200** | 935.8 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |
| #03 | `POST` | `明天下午旗山校区打羽毛球新手` (`use_llm=true`) | **200** | 952.9 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="羽毛球"` |
| #04 | `POST` | `周末想找人打网球` (`demo_lisi`, `use_llm=true`) | **200** | 817.5 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="网球"` |
| #05 | `POST` | `铜盘校区打乒乓球一般水平` (`use_llm=true`) | **200** | 988.6 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="乒乓球"` |
| #06 | `GET` | `我想去打保龄球`（未收录运动） | **200** | 1,046.2 ms | `parse_source="rule"`, `llm_fallback=True`, `count=4`, `draft.sport=None` |
| #07 | `GET` | `"  "`（纯空格边界） | **200** | 1,079.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=4`, `draft.sport=None` |
| #08 | `POST` | `明早晨跑五公里旗山` (`demo_lisi`) | **200** | 986.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="跑步"` |
| #09 | `POST` | `后天下午怡山校区撸铁熟练` | **200** | 790.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=0`, `draft.sport="健身"` |
| #10 | `POST` | `今晚想在旗山校区打篮球，新手可以吗` (`use_llm=true`) | **200** | 1,948.4 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |

- **复测结论**：10/10 成功率 **100%**，耗时 min **790.4 ms** / avg **1,196.1 ms** / max **2,415.5 ms**；无 Key 环境下 100% 稳定降级为规则引擎并输出可编辑草稿。
