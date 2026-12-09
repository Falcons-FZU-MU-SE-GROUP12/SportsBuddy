# 公网双端冒烟记录 · 2026-12-09（Beta Day 2 / Issue #35）

- **执行人**：许博寓（后端/运维侧，配合黄致远完成 B10 `#35` 公网可用性复核与文档口径对齐）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev（最新部署 Deployment `f9ad59d2`，含 B8 通知中心增强）
- **冒烟原则**：全程只读请求（不创建或修改生产演示数据，避免污染演示库）

---

## 一、公网前端静态托管核验（GitHub Pages）

| 资源路径 | HTTP 状态 | 结论 |
| --- | --- | --- |
| `.../src/frontend/frontend/` (`index.html`) | **200** | 正常返回，默认 `useMock: false`、`apiBaseUrl` 指向 FastAPI Cloud |
| `.../assets/css/app.css` | **200** | 样式表加载正常（含 B8 通知中心与铃铛红点样式） |
| `.../src/main.js` | **200** | ES Module 启动引导正常 |
| `.../src/api/http.js` | **200** | 支持 `?api=` / `?mock=` 运行时覆写 |
| `.../src/pages/notifications.js` | **200** | B8（`#33`）通知中心页面已随 `main` 上线 GitHub Pages（6,010 B，含 `within_hours` 与 `urgency` 渲染逻辑） |

- **真实无头浏览器端到端冒烟**：直接访问公网 GitHub Pages `#/login`，以 `demo_lisi / demo123456` 登录成功并跳转 `#/activities`，成功加载公网后端 4 场未来开放活动，且 DEF-05 图标全部渲染为 emoji（🏀 / 🏃 / 🏸），无英文键名与控制台报错。
- **截图证据**：
  - 公网前端登录与活动列表：[`docs/shots/beta-backend/issue35-public-frontend-live-2026-12-09.png`](../shots/beta-backend/issue35-public-frontend-live-2026-12-09.png)
  - 公网通知中心联调截图：[`docs/shots/beta-backend/issue33-discover-bell-390.png`](../shots/beta-backend/issue33-discover-bell-390.png) · [`docs/shots/beta-backend/issue33-notifications-list-390.png`](../shots/beta-backend/issue33-notifications-list-390.png)

---

## 二、公网后端只读接口全链路冒烟（FastAPI Cloud · Deployment `f9ad59d2`）

| 接口 | HTTP | 关键实测返回 |
| --- | --- | --- |
| `GET /health` | **200** | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_lisi`） | **200** | 返回 `bearer` access_token |
| `GET /activities` | **200** | 返回 5 场自动播种演示活动（4 `open` + 1 `finished`） |
| `GET /activities/mine` | **200** | `organized: 0`, `joined: 2` |
| `GET /reminders?within_hours=24&limit=10` | **200** | `count: 1`，`starts_in_minutes: 239`，`urgency: "today"`，`role: "participant"`，`message: "「今晚篮球半场 3v3」还有约 3 小时开始"`（B8 新字段生效，历史完赛已排除） |
| `GET /reminders?within_hours=168&limit=10` | **200** | `count: 1`，返回结构一致，支持自定义时间窗与条数上限 |
| `GET /match/parse?q=今晚想在旗山校区打篮球，新手可以吗&use_llm=false`（访客态） | **200** | `count: 1`, `score: 100.0`, `parse_source: "rule"` |
| `POST /match/parse`（`周末想找人打网球`, `use_llm: true`） | **200** | `count: 0`, `parse_source: "rule"`, `llm_fallback: true`（无 Key 优雅降级）, 返回可编辑草稿 `draft` |

> 注：公网接口前置网关会拦截无自定义 `User-Agent` 的裸 `Python-urllib` 请求（返回 403），浏览器与带正常 `User-Agent` 的客户端（如 `curl` / `fetch`）访问均稳定返回 200。

---

## 三、B10（`#35`）双侧文档与环境口径同步结论

- **许博寓（后端/运维侧）**：
  - 完成 2026-12-09 公网双端（GitHub Pages + FastAPI Cloud `f9ad59d2`，含 B8 通知中心上下游）全链路只读复核并归档截图；
  - 同步 [`src/backend/README.md`](../../src/backend/README.md) 后端最新测试基线（`pytest` **151 passed**、`ruff` **0 errors**）、Python 3.11/3.12 推荐版本与 Python 3.14 使用 `pydantic>=2.12.5` 的提示（DOC-01 / DOC-03），并索引 B7/B8 契约与信用分对齐文档。
- **黄致远（PM 文档对齐侧）**：
  - 新增权威信用分对齐说明 [`docs/srs-credit-rules-sync.md`](../srs-credit-rules-sync.md) 与 [`assignment3/srs/README.md`](../../assignment3/srs/README.md) 勘误（DOC-02）；
  - 同步顶层 [`README.md`](../../README.md)、[`docs/DEMO.md`](../DEMO.md)（含 DEF-08 本地 `?api=` 覆写与 `?mock=1` 兜底）及 [`docs/beta-testing/defect-log.md`](defect-log.md)（DEF-05–08、DOC-01–03 全部闭环），仓库核心 Markdown 相对链接全量核验 0 断链。
