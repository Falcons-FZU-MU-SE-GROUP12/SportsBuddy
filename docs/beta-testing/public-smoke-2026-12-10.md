# 公网双端冒烟记录 · 2026-12-10（Beta Day 3 最新 main 部署验收）

- **执行人**：许博寓（832401320，后端/运维）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev
- **本次最新后端部署**：Deployment **`ad99b340-ed94-4ec3-a720-fef0f290ae8a`**（状态 `success`，部署时间 `2026-12-10T08:38:04Z` / 16:38 CST，含 Day 3 `GET /activities?status=` 状态刷新修复及全量 164 项测试基线）
- **冒烟原则**：全程只读请求，不修改演示库数据

---

## 一、公网前端静态资源核验（GitHub Pages）

| 资源路径 | HTTP | 耗时 | 体积 | 结论 |
| --- | --- | --- | --- | --- |
| `.../src/frontend/frontend/` | **200** | 1,169.9 ms | 1,562 B | 入口正常，默认指向 `sportmate-backend.fastapicloud.dev` |
| `.../index.html` | **200** | 986.4 ms | 1,562 B | `useMock: false` 配置生效 |
| `.../assets/css/app.css` | **200** | 809.4 ms | 22,845 B | 样式完整（含 B8 通知中心与窄屏护栏） |
| `.../src/main.js` | **200** | 1,044.5 ms | 3,204 B | ES Module 入口加载正常 |
| `.../src/api/http.js` | **200** | 986.9 ms | 4,582 B | 支持 `?api=` / `?mock=` 覆写 |
| `.../src/pages/notifications.js` | **200** | 893.2 ms | 6,010 B | B8 通知中心页面已在线服务 |

---

## 二、公网后端最新部署全链路冒烟（FastAPI Cloud · Deployment `ad99b340`）

| 接口 | HTTP | 耗时 | 实测返回摘要 |
| --- | --- | --- | --- |
| `GET /health` | **200** | 909.4 ms | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | 710.6 ms | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_org`） | **200** | 959.7 ms | 登录成功并返回 `bearer` 令牌 |
| `POST /auth/login`（`demo_lisi`） | **200** | 904.2 ms | 登录成功并返回 `bearer` 令牌 |
| `GET /activities` | **200** | 1,160.8 ms | 返回 5 场演示活动（`1 finished + 4 open`） |
| `GET /activities?status=open` | **200** | 867.5 ms | 返回 4 场且全部 `status="open"`（验证 Day 3 状态筛选修复生效） |
| `GET /activities?status=finished` | **200** | 1,073.3 ms | 精准返回 1 场 `status="finished"` 历史局 |
| `GET /activities?status=open&only_available=true` | **200** | 1,009.8 ms | 返回 4 场可报活动 |
| `GET /activities/mine`（`demo_lisi`） | **200** | 1,931.2 ms | `organized: 0`, `joined: 2` |
| `GET /reminders`（`demo_org` / `demo_lisi`） | **200** | 717.1 / 712.9 ms | `demo_org` 4 条（`organizer`）、`demo_lisi` 1 条（`participant`），均与 `/me/stats` 一致 |
| `GET/POST /match/parse`（10 轮连续稳定性） | **200** | avg 847.6 ms | 10/10 返回 `parse_source="rule"`、`llm_fallback=True` 与可用草稿 |

---

## 三、Day 3 本地与公网总基线汇总

- **后端自动化**：`pytest` **164 passed / 0 failed**（Day 2 基线 151 + Day 3 新增 13）、`ruff check .` **0 errors**、`race_probe.py` **exit 0**
- **前端自动化**：`node src/frontend/tools/verify.mjs` **207 passed / 0 failed**
- **配套 Day 3 报告索引**：
  - 张竞天（回归 151、接口修复与公网预热）：[`day3-regression-and-warmup-2026-12-10.md`](day3-regression-and-warmup-2026-12-10.md)
  - 于承昊（B7 降级稳定性复测）：[`b7-fallback-stability-2026-12-10.md`](b7-fallback-stability-2026-12-10.md)
  - 张鑫宇（B8 通知最终用例与边界回归）：[`b8-notification-boundary-2026-12-10.md`](b8-notification-boundary-2026-12-10.md)
  - Day 3 分人提交与进展表：[`docs/beta-day3-commits-2026-12-10.md`](../beta-day3-commits-2026-12-10.md)
