# 公网双端冒烟与文档链接核验记录 · 2026-12-09（Beta Day 2 / Issue #35）

- **执行人**：许博寓 / 黄致远（联动 B7 蔡耀华 / 于承昊 / 张竞天）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev （Deployment `e42f6a16-b0f3-488d-b72f-bf36258f08a5`，含 B7 `score_breakdown` 与时间窗放宽文案）
- **冒烟原则**：全程只读请求（不创建/修改生产演示数据，避免污染演示库）

---

## 一、公网前端静态托管检查（GitHub Pages）

| 资源路径 | HTTP 状态 | 结论 |
| --- | --- | --- |
| `.../src/frontend/frontend/` (`index.html`) | **200** | 正常返回，默认 `useMock: false`、`apiBaseUrl` 指向 FastAPI Cloud |
| `.../assets/css/app.css` | **200** | 样式表加载正常 |
| `.../src/main.js` | **200** | ES Module 启动引导正常 |
| `.../src/api/http.js` | **200** | 支持 `?api=` / `?mock=` 运行时覆写 |

- **真实无头浏览器端到端冒烟**：直接访问公网 GitHub Pages `#/login`，以 `demo_lisi / demo123456` 登录成功并跳转 `#/activities`，成功加载公网后端 4 场未来开放活动，且 DEF-05 图标全部渲染为 emoji（🏀 / 🏃 / 🏸），无英文键名与控制台报错。
- **截图证据**：[`docs/shots/beta-backend/issue35-public-frontend-live-2026-12-09.png`](../shots/beta-backend/issue35-public-frontend-live-2026-12-09.png)

---

## 二、公网后端全链路只读接口冒烟（FastAPI Cloud）

| 接口 | HTTP | 关键实测返回 |
| --- | --- | --- |
| `GET /health` | **200** | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_lisi`） | **200** | 返回 `bearer` access_token |
| `GET /activities` | **200** | 返回 5 场自动播种演示活动（4 开放 + 1 历史完赛） |
| `GET /activities/mine` | **200** | `organized: 0`, `joined: 2` |
| `GET /reminders` | **200** | `count: 1`，首条 `「今晚篮球半场 3v3」还有约 3 小时开始`（历史完赛已排除） |
| `GET /match/parse?q=今晚想在旗山校区打篮球，新手可以吗&use_llm=false` | **200** | 严格命中，`relaxed: false`，`score_breakdown` 各项加和等于总分 |
| `GET /match/parse?q=今晚想在旗山校区打羽毛球&use_llm=false` | **200** | `count: 2`, `score: 80.0`, `relaxed: true`, `score_breakdown={sport:40, time:12.5, skill:7.5, campus:10, reliability:8, slots:2}`, `summary` 含 `（该时段无完全匹配，已放宽时间）` |
| `POST /match/parse`（`周末想找人打网球`, `use_llm: true`） | **200** | `count: 0`, `parse_source: "rule"`, `llm_fallback: true`（无 Key 安全降级）, 返回可编辑草稿 `draft` |

- **B7 公网实测截图**：[`docs/shots/beta-backend/issue32-b7-breakdown-and-relaxed.png`](../shots/beta-backend/issue32-b7-breakdown-and-relaxed.png)

---

## 三、文档口径对齐与链接核验（Issue #35 验收）

1. **DOC-02（SRS 信用分对齐）**：新增 [`docs/srs-credit-rules-sync.md`](../srs-credit-rules-sync.md) 与 [`assignment3/srs/README.md`](../../assignment3/srs/README.md)，统一确立 `80 / +2 / -2 / -10 / [0,100] / <60 禁报` + `credit_logs` 权威口径。
2. **DOC-01（测试数口径统一）**：`README.md`、`src/backend/README.md`、`docs/beta-testing/defect-log.md` 同步更新为实测值（后端 `pytest` 148 passed、`ruff` 0 errors、前端 `verify.mjs` 197 passed、E2E 9/9）。
3. **DOC-03 & DEF-08**：在 `README.md`、`docs/DEMO.md`、`src/backend/README.md` 补全 Python 3.14 需 `pydantic>=2.12.5` 说明，并醒目标注本地开发/本地 E2E 须加 `?api=http://127.0.0.1:8000` 覆写公网默认值。
4. **链接校验**：自动化脚本检查所有核心文档（`README.md`、`docs/DEMO.md`、`docs/deploy-backend-render.md`、`docs/deploy-frontend-pages.md`、`docs/srs-credit-rules-sync.md`、`docs/b7-matching-scoring-and-fallback.md`、`docs/product/*.md`）中的本地相对路径与公网 HTTPS 链接，**0 断链**。
