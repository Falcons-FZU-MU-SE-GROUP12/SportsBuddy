# 公网双端冒烟记录 · 2026-12-11（Beta Day 4 修复版 main 部署验收）

- **执行人**：许博寓（832401320，后端/运维）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev
- **本次最新后端部署**：Deployment **`b848f88e-79c8-4dde-b77c-fcf639ac4baf`**（状态 `success`，部署时间 `2026-12-11T07:04:51Z` / 15:04 CST，包含 DEF-10 `#39` 后端 `leave_activity` 状态校验修复与 178 项后端测试基线）
- **冒烟原则**：全程零脏写验证（只读请求 + 预期返回 409 拒绝写入的 DEF-10 校验请求）

---

## 一、公网前端静态资源核验（GitHub Pages）

| 资源路径 | HTTP | 耗时 | 体积 | 结论 |
| --- | --- | --- | --- | --- |
| `.../src/frontend/frontend/` | **200** | 1,320.9 ms | 1,562 B | 入口正常，默认指向 `sportmate-backend.fastapicloud.dev` |
| `.../index.html` | **200** | 684.1 ms | 1,562 B | `useMock: false` 生效 |
| `.../assets/css/app.css` | **200** | 1,174.8 ms | 22,845 B | 样式完整 |
| `.../src/main.js` | **200** | 984.6 ms | 3,204 B | ES Module 入口正常 |
| `.../src/api/http.js` | **200** | 964.1 ms | 4,582 B | 支持 `?api=` / `?mock=` 覆写 |
| `.../src/pages/notifications.js` | **200** | 1,436.1 ms | 6,010 B | B8 通知中心在线可用 |

---

## 二、公网后端修复版全链路冒烟（FastAPI Cloud · Deployment `b848f88e`）

| 接口 | HTTP | 耗时 | 实测返回摘要 |
| --- | --- | --- | --- |
| `GET /health` | **200** | 918.8 ms | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | 1,379.4 ms | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_org` / `demo_lisi`） | **200** | 916.4 / 1,190.2 ms | 双账号登录均返回 `bearer` 令牌 |
| `GET /activities` | **200** | 765.4 ms | 返回 5 场（`1 finished + 4 open`） |
| `GET /activities?status=open` | **200** | 777.6 ms | 返回 4 场全 `open` |
| `GET /activities?status=finished` | **200** | 1,923.1 ms | 返回 1 场 `finished` |
| `DELETE /activities/1/join`（`demo_lisi`，DEF-10 线上校验） | **409** | 1,065.5 ms | `{"detail":"活动已结束，无法取消报名","error":"service_error"}`；`demo_lisi` 信用分保持 `82→82`、流水 `2→2`、参与人数 `1→1` |
| `GET /reminders`（`demo_org` / `demo_lisi`） | **200** | 773.7 / 1,968.0 ms | `demo_org` 4 条 / `demo_lisi` 1 条，与 `/me/stats` 严格一致；401/422 边界全过 |
| `POST /match/parse`（`use_llm=true`） | **200** | 1,161.9 ms | `parse_source="rule"`, `llm_fallback=True`, `count=1`, `draft.sport="篮球"` |

---

## 三、Day 4 文档计数同步与配套报告

- 已同步 [`README.md`](../../README.md)、[`src/backend/README.md`](../../src/backend/README.md) 与 [`docs/beta-testing/defect-log.md`](defect-log.md)（DOC-01 / DEF-06）至最新基线：**后端 `pytest` 178 passed、`ruff` 0 errors、`race_probe.py` exit 0、前端 `verify.mjs` 207 passed**（`DEF-09` / `DEF-10` 台账状态与 `#38`/`#39` 关单留由测试组王少杰复验后统一更新）。
- 配套 Day 4 报告：
  - 张竞天（178 回归、预热与部署确认）：[`day4-regression-and-warmup-2026-12-11.md`](day4-regression-and-warmup-2026-12-11.md)
  - 张鑫宇（B8 提醒边界回归）：[`b8-reminders-regression-2026-12-11.md`](b8-reminders-regression-2026-12-11.md)
  - Day 4 分人提交与进展表：[`docs/beta-day4-commits-2026-12-11.md`](../beta-day4-commits-2026-12-11.md)
