# 公网双端冒烟记录 · 2026-12-12（Beta Day 5 终版 main 部署验收）

- **执行人**：许博寓（832401320，后端/运维）
- **被部署提交**：`main@95b5fdf`（含 PR `#40` DEF-09、PR `#41` DEF-10/DEF-11 与 181/217 终版基线）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev
- **终版后端部署**：Deployment **`1a7a8b46-9429-48f3-a204-09e8ec0200f8`**（状态 `success`，时间 `2026-12-12T06:45:44Z` / 14:45 CST）
- **冒烟原则**：全程零脏写核验（只读请求 + 预期返回 409 拒绝写入的 DEF-10 校验请求）

---

## 一、公网前端静态资源与 DEF-09 / DEF-10 / DEF-11 线上代码核验（GitHub Pages）

| 资源路径 | HTTP | 耗时 | 体积 | 终版修复生效核验 |
| --- | --- | --- | --- | --- |
| `.../src/frontend/frontend/` | **200** | 1,139.1 ms | 1,562 B | 入口直达正常 |
| `.../index.html` | **200** | 943.2 ms | 1,562 B | `useMock: false`、`apiBaseUrl` 指向 FastAPI Cloud |
| `.../assets/css/app.css` | **200** | 1,167.3 ms | 22,845 B | 样式表加载正常（含 B8 与窄屏护栏） |
| `.../src/main.js` | **200** | 776.7 ms | 3,204 B | ES Module 启动引导正常 |
| `.../src/api/http.js` | **200** | 1,017.7 ms | 4,582 B | 支持 `?api=` / `?mock=` 覆写 |
| `.../src/pages/notifications.js` | **200** | 928.1 ms | 6,010 B | B8 通知中心在线可用 |
| `.../src/shared/ui.js` | **200** | 956.6 ms | 6,980 B | 实测包含 `data-state`（**DEF-09 `#38` 修复已上线**） |
| `.../src/pages/activity.js` | **200** | 1,158.1 ms | 21,309 B | 实测包含 `hasStarted`（**DEF-10 `#39` & DEF-11 `#42` 修复已上线**） |

---

## 二、公网后端终版全链路冒烟（FastAPI Cloud · Deployment `1a7a8b46`）

| 接口 | HTTP | 耗时 | 实测返回摘要 |
| --- | --- | --- | --- |
| `GET /health` | **200** | 788.2 ms | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | 1,862.7 ms | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_org` / `demo_lisi`） | **200** | 1,078.9 / 1,052.1 ms | 双账号登录均返回 `bearer` 令牌 |
| `GET /activities` | **200** | 1,046.3 ms | 返回 5 场（`1 finished + 4 open`） |
| `GET /activities?status=open` | **200** | 2,113.4 ms | 返回 4 场全 `open` |
| `GET /activities?status=finished` | **200** | 738.9 ms | 返回 1 场 `finished` |
| `DELETE /activities/1/join`（`demo_lisi`，DEF-10 复核） | **409** | 1,732.6 ms | `{"detail":"活动已结束，无法取消报名","error":"service_error"}`；信用分 `82→82`、流水 `2→2`、参与人数 `1→1` |
| `GET /reminders`（`demo_org` / `demo_lisi` + 401/422 边界） | **200/401/422** | 698.0–979.6 ms | `demo_org` 4 条、`demo_lisi` 1 条与 `/me/stats` 严格一致；未登录 401、越界 422 全部命中 |
| `GET/POST /match/parse`（10 轮连续降级稳定性） | **200** | avg 1,196.1 ms | 10/10 返回 `parse_source="rule"`、`llm_fallback=True` 与可用草稿 |

---

## 三、终版基线与总结博客 3.3 产出

- 终版冻结测试基线：**后端 `pytest` 181 passed / 0 failed、`ruff` 0 errors、`race_probe.py` exit 0、前端 `verify.mjs` 217 passed / 0 failed**。
- 已产出 12/13 Beta 总结博客可直接粘贴的 **3.3 可运行信息** 成稿：[`docs/beta-summary-3.3-runnable-info.md`](../beta-summary-3.3-runnable-info.md)。
- 配套 Day 5 报告：
  - 张竞天（181/217 终版回归、预热与部署确认）：[`day5-final-regression-and-warmup-2026-12-12.md`](day5-final-regression-and-warmup-2026-12-12.md)
  - 于承昊（DEF-10 复核与 B7 降级复测）：[`day5-def10-and-b7-recheck-2026-12-12.md`](day5-def10-and-b7-recheck-2026-12-12.md)
  - 张鑫宇（B8 通知最终回归）：[`day5-b8-final-regression-2026-12-12.md`](day5-b8-final-regression-2026-12-12.md)
  - Day 5 分人提交与进展表：[`docs/beta-day5-commits-2026-12-12.md`](../beta-day5-commits-2026-12-12.md)
