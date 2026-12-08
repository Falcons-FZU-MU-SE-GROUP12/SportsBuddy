# Beta 冲刺后端组（B5–B8）验证与交付证据（2026-12-08）

- **分支**：`feat/beta-backend-b5-b8`（基于 `origin/main` `a22084f`）
- **覆盖成员与任务**：张竞天（B5 `#30`）、于承昊（B7 `#32` / B2-B3 联调 `#27` `#28`）、张鑫宇（B8 `#33`）、许博寓（B6 `#31`）

---

## 一、成员交付与 Commit 对照

| 成员 | 任务 | 关联 Issue | Commit | 核心改动 |
| --- | --- | --- | --- | --- |
| 许博寓 | B6 CORS/env + 公网种子数据；协助部署 | `#31` | `4d1a023` | `config.py` 新增 `parse_cors_origins`、`parse_bool_env`、`SPORTMATE_CORS_ORIGINS`、`SPORTMATE_AUTO_SEED`、`SPORTMATE_LLM_*`；`main.py` 接入 `CORS_ORIGINS` 与启动 `AUTO_SEED`；`seed_demo.py` 重构幂等 `seed_demo_data()` 并扩展至 4 场未来活动 + 1 场历史完赛记录；更新 `.env.example`；新增 `tests/test_issue31_cors_env_seed.py`（3 项） |
| 张竞天 | B5 后端 Render 公网部署 + 健康检查 + 访问说明 | `#30` | `c799e52` | 根目录新增 `render.yaml` 并与 `src/backend/render.yaml` 同步；`main.py` 增强 `GET /health`（执行 `SELECT 1` + 返回 `sports`/`users`/`activities` 统计 + 异常 503）；更新 `Dockerfile`；新增 `docs/deploy-backend-render.md`；新增 `tests/test_issue30_health_and_deploy.py`（2 项） |
| 于承昊 | B2/B3 接口联调；B7 一句话解析接口初版 | `#32`（联动 `#27` `#28`） | `2ce4526` | `schemas.py` 新增 `MatchDraft`、`MatchParseRequest` 及 `MatchResponse` 扩展字段；`services.py` 新增 `_parse_with_llm`、`parse_sentence_with_fallback`、`build_match_draft`、`build_match_summary`；`routers.py` 重构 `_execute_match_parse`、开放 `GET /match/parse` 可选鉴权并新增 `POST /match/parse`；纳入 Beta 检索/匹配/信用分测试与新增 `tests/test_issue32_nlp_and_b2_b3_integration.py`（6 项） |
| 张鑫宇 | B8 reminders 回归 + 3 条用例 | `#33` | `336dcfc` | `services.py` 修复 `list_reminders` 排除 `ActivityStatus.finished`（与 `cancelled` 一同过滤）；新增 `tests/test_issue33_reminders_beta.py`（3 项）；同步 `tests/test_beta_credit_logs_and_stats.py` 提醒计数预期 |

---

## 二、自动化检查结果

### 1. 代码规范检查（`ruff`）

```powershell
Set-Location C:\Users\15750\SportsBuddy\src\backend
.\.venv\Scripts\python.exe -m ruff check .
```

结果：`All checks passed!`（0 错误）。

### 2. 全量单元与接口集成测试（`pytest`）

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

结果：**`129 passed in 39.76s`**（0 failed，0 skipped）。包含：
- Alpha 回归：`test_flow.py`（26）、`test_startup.py`（8）、`test_issue4`–`test_issue16`（37）
- Beta 新增核心套件：`test_beta_boundary_and_concurrency.py`（12）、`test_beta_credit_logs_and_stats.py`（12）、`test_beta_matching_and_search.py`（11）
- 本次任务验收套件：
  - `tests/test_issue30_health_and_deploy.py`（2）
  - `tests/test_issue31_cors_env_seed.py`（3）
  - `tests/test_issue32_nlp_and_b2_b3_integration.py`（6）
  - `tests/test_issue33_reminders_beta.py`（3）

### 3. DEF-01 并发报名竞态回归探针（`race_probe.py`）

```powershell
.\.venv\Scripts\python.exe tools/race_probe.py
```

实测输出（退出码 `0`）：
```text
容量 capacity       : 2
并发报名线程数      : 12
返回 201 的数量     : 2
接口返回值分布      : [409, 409, 201, 409, 409, 409, 409, 409, 409, 409, 409, 201]
joined_count (实况) : 2
slots_left   (实况) : 0

结果: 本次未复现超员（容量守住了，但窗口可能只是没被撞到）。
```

---

## 三、真实 `uvicorn` + `SPORTMATE_AUTO_SEED=true` 冒烟验证

使用临时 SQLite 数据库文件（`SPORTMATE_AUTO_SEED=true`、`SPORTMATE_CORS_ORIGINS=*`）启动真实 `uvicorn` 后，实测返回如下（验证后已清理临时文件）：

1. `GET /health` → `200 OK`
   ```json
   {"status": "ok", "app": "SportMate 校园运动组局平台", "version": "0.2.0-beta", "database": "ok", "auto_seed": true, "counts": {"sports": 10, "users": 3, "activities": 5}}
   ```
2. `OPTIONS /auth/login`（`Origin: https://falcons-fzu-mu-se-group12.github.io`）→ `200 OK`，`Access-Control-Allow-Origin: *`
3. `POST /auth/login`（`demo_lisi / demo123456`）→ `200 OK`，`token_type: bearer`
4. `GET /activities/mine` → `organized: 0`, `joined: 2`
5. `GET /reminders` → `count: 1`，首条消息：`「今晚篮球半场 3v3」还有约 3 小时开始`
6. `GET /match/parse?q=明天下午想在旗山打羽球` → `count: 1`, `parse_source: rule`, `summary: 已识别：项目「羽毛球」、校区「旗山校区」、时间「明天下午」（规则引擎解析），为你推荐 1 场活动，首选理由：项目匹配(羽毛球) · 时间契合 · 同校区 · 高信用发起人(80分) · 余4位。`
7. `POST /match/parse` → `count: 1`, `draft.title: 明天下午旗山校区羽毛球局`

---

## 四、公网后端上线实测与运行截图证据（FastAPI Cloud）

- **已合入主干 PR**：[#36](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/pull/36)（merge commit `24189dc`）
- **公网地址**：https://sportmate-backend.fastapicloud.dev （Deployment `5432185c-f6e6-490f-9a0d-3b867774bd6d`，状态 `success`）
- **后端编码规范文档**：[`docs/coding-standard-backend.md`](coding-standard-backend.md)

### 公网 9 项接口全链路实测（2026-12-08）

1. `GET https://sportmate-backend.fastapicloud.dev/health` → `200 OK`，`database: "ok"`，`auto_seed: true`，`counts: {"sports": 10, "users": 3, "activities": 5}`
2. `OPTIONS /auth/login`（`Origin: https://falcons-fzu-mu-se-group12.github.io`）→ `200 OK`，`Access-Control-Allow-Origin: *`
3. `POST /auth/login`（`demo_lisi / demo123456`）→ `200 OK`，返回 `bearer` Token
4. `GET /activities` → `200 OK`，返回 5 场自动播种演示活动（4 场未来开放 + 1 场历史完赛）
5. `GET /activities/mine`（`demo_lisi`）→ `200 OK`，`organized: 0, joined: 2`
6. `GET /reminders`（`demo_lisi`）→ `200 OK`，仅返回 1 条未完赛提醒 `「今晚篮球半场 3v3」还有约 3 小时开始`（历史完赛活动已排除）
7. `GET /match/parse?q=明天下午想在旗山打羽球`（访客态无 Token）→ `200 OK`，`count: 1`，`parse_source: "rule"`，返回中文摘要与推荐理由
8. `POST /match/parse`（`demo_lisi`）→ `200 OK`，返回 `draft: {"title": "明天下午旗山校区羽毛球局", "sport": "羽毛球", "campus": "旗山校区", ...}`
9. `POST /auth/login`（`demo_org`）+ `/activities/mine`（`organized: 5`）及 `demo_lisi` `/me/stats`（`reliability_score: 82`, `attendance_rate: 100.0`, `upcoming_reminders_count: 1`）均 `200 OK`

### 运行截图清单（对应各 Issue 验收）

| Issue | 对应成员与任务 | 截图文件 | 验证内容 |
| --- | --- | --- | --- |
| `#30` | 张竞天（B5 公网部署与健康检查） | [`issue30-public-health.png`](shots/beta-backend/issue30-public-health.png) | 公网 `/health` 返回 200 JSON 与种子计数 |
| `#30` | 张竞天（B5 公网访问与接口文档） | [`issue30-public-swagger.png`](shots/beta-backend/issue30-public-swagger.png) | 公网 `/docs` Swagger UI（`0.2.0-beta`） |
| `#31` | 许博寓（B6 CORS/env 与公网种子数据） | [`issue31-public-cors-login-activities.png`](shots/beta-backend/issue31-public-cors-login-activities.png) | 静态前端 `?mock=0&api=https://sportmate-backend.fastapicloud.dev` 跨域登录并加载 4 场公网种子活动 |
| `#32` | 于承昊（B7 一句话解析接口初版） | [`issue32-public-match-parse.png`](shots/beta-backend/issue32-public-match-parse.png) | 前端「一句话找局」直连公网 `/match/parse` 返回匹配卡片与 92.5 分推荐理由 |
| `#32` / `#28` | 于承昊（B3 我的活动接口联调） | [`issue32-b3-public-my-activities.png`](shots/beta-backend/issue32-b3-public-my-activities.png) | `demo_lisi`「我的局」接公网 `/activities/mine` 正常展示我报名 2 场活动 |
| `#32` / `#27` | 于承昊（B2 管理与考勤接口联调） | [`issue32-b2-public-manage-attendance.png`](shots/beta-backend/issue32-b2-public-manage-attendance.png) | `demo_org`「管理活动」接公网后端展示签到码与报名人列表（无 DEF-04 虚增） |
| `#33` | 张鑫宇（B8 reminders 回归 + 接口实测） | [`issue33-public-reminders-and-api.png`](shots/beta-backend/issue33-public-reminders-and-api.png) | 公网 `GET /reminders`、`POST /match/parse` 与 `GET /me/stats` 实时 HTTP 200 响应 |

