# 公网双端冒烟记录 · 2026-12-09（Beta Day 2 / Issue #35 后端侧）

- **执行人**：许博寓（后端组，配合 B10 `#35` 公网可用性核验）
- **公网前端（GitHub Pages）**：https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
- **公网后端（FastAPI Cloud）**：https://sportmate-backend.fastapicloud.dev
- **冒烟原则**：全程只读请求（不创建或修改生产演示数据，避免污染演示库）

---

## 一、公网前端静态托管核验（GitHub Pages）

| 资源路径 | HTTP 状态 | 结论 |
| --- | --- | --- |
| `.../src/frontend/frontend/` (`index.html`) | **200** | 正常返回，默认 `useMock: false`、`apiBaseUrl` 指向 FastAPI Cloud |
| `.../assets/css/app.css` | **200** | 样式表加载正常 |
| `.../src/main.js` | **200** | ES Module 启动引导正常 |
| `.../src/api/http.js` | **200** | 支持 `?api=` / `?mock=` 运行时覆写 |

- **真实无头浏览器端到端冒烟**：直接访问公网 GitHub Pages `#/login`，以 `demo_lisi / demo123456` 登录成功并跳转 `#/activities`，成功加载公网后端 4 场未来开放活动，且 DEF-05 图标全部渲染为 emoji（🏀 / 🏃 / 🏸），无英文键名与控制台报错。
- **截图证据**：[`docs/shots/beta-backend/issue35-public-frontend-live-2026-12-09.png`](../shots/beta-backend/issue35-public-frontend-live-2026-12-09.png)

---

## 二、公网后端只读接口全链路冒烟（FastAPI Cloud）

| 接口 | HTTP | 关键实测返回 |
| --- | --- | --- |
| `GET /health` | **200** | `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` |
| `OPTIONS /auth/login`（带 GitHub Pages Origin） | **200** | `Access-Control-Allow-Origin: *` |
| `POST /auth/login`（`demo_lisi`） | **200** | 返回 `bearer` access_token |
| `GET /activities` | **200** | 返回 5 场自动播种演示活动（4 开放 + 1 历史完赛） |
| `GET /activities/mine` | **200** | `organized: 0`, `joined: 2` |
| `GET /reminders` | **200** | `count: 1`，首条 `「今晚篮球半场 3v3」还有约 3 小时开始`（历史完赛已排除） |
| `GET /match/parse?q=今晚想在旗山校区打篮球，新手可以吗&use_llm=false` | **200** | `count: 1`, `score: 100.0`, `parse_source: "rule"` |
| `POST /match/parse`（`周末想找人打网球`, `use_llm: true`） | **200** | `count: 0`, `parse_source: "rule"`, `llm_fallback: true`（无 Key 优雅降级）, 返回可编辑草稿 `draft` |

---

## 三、后端侧文档与环境口径同步（交接 PM 关闭 `#35`）

- 已同步 `src/backend/README.md` 中的后端测试总数（`142 passed`，含 B7/B8 负向用例）、Python 3.11/3.12 推荐版本与 Python 3.14 使用 `pydantic>=2.12.5` 的安装提示（DOC-01 / DOC-03 后端侧）；
- 顶层 `README.md`、`docs/DEMO.md`、SRS V3.1 信用分口径对齐与缺陷台账交由 PM（黄致远）统一更新并关闭 `#35`。
