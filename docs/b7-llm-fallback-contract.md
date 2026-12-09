# B7 一句话匹配后端接口与 LLM 优雅降级说明（Issue #32 后端侧）

> 归属：后端组（于承昊） · 关联 Issue：[#32 (B7)](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/32)  
> 对应源码：`src/backend/routers.py`（`_execute_match_parse`）、`src/backend/services.py`（`parse_sentence_with_fallback` / `_parse_with_llm` / `build_match_draft`）

---

## 一、接口契约

| 接口 | 鉴权 | 关键入参 | 关键出参 |
| --- | --- | --- | --- |
| `GET /match/parse` | 可选（访客态可用） | `q`（2–120 字）、`limit`（1–50）、`use_llm`（默认 `true`） | `query`、`count`、`items`、`parse_source`、`llm_fallback`、`summary`、`draft` |
| `POST /match/parse` | 可选（访客态可用） | JSON `{"q": "...", "limit": 10, "use_llm": true}` | 同上（推荐中文长句调用，避免 URL 编码问题） |

## 二、LLM 可选增强与四类异常降级保障

后端通过环境变量控制可选 OpenAI 兼容 LLM 接入（见 `src/backend/.env.example`）：
- `SPORTMATE_LLM_API_KEY`（未配置时直接走本地规则引擎）
- `SPORTMATE_LLM_BASE_URL`、`SPORTMATE_LLM_MODEL`、`SPORTMATE_LLM_TIMEOUT_SECONDS`（默认 4s）

以下 4 种异常均已由 `src/backend/tests/test_issue32_llm_fallback_hardening.py` 自动化回归验证，确保接口始终返回 `HTTP 200`、`parse_source="rule"`、`llm_fallback=true` 与可编辑 `draft`：
1. 未配置 `SPORTMATE_LLM_API_KEY`；
2. 上游接口超时（`TimeoutError`）；
3. 上游返回非 200（如 `HTTP 500`）；
4. 上游返回非合法 JSON（如网关 HTML 报错页）。

> **统一对外口径**：公网实例默认未配置第三方付费密钥，对外统一表述为「**规则引擎解析 + LLM 可选优雅降级**」。
