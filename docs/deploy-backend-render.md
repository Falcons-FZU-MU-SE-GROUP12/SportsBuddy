# SportsBuddy 后端公网部署与访问说明（Issue #30 / B5）

本文档提供 **已上线的公网 FastAPI 后端访问地址**（FastAPI Cloud 生产可用），同时保留 **Render Blueprint** 一键镜像部署配置，并附健康检查、自动种子数据与前端联调接入指南。

---

## 0. 已上线公网后端地址（可直接使用）

- **公网服务根地址**：https://sportmate-backend.fastapicloud.dev
- **公网健康检查（200 OK）**：https://sportmate-backend.fastapicloud.dev/health
- **在线 Swagger API 文档**：https://sportmate-backend.fastapicloud.dev/docs
- **前端托管直连参数**：`?mock=0&api=https://sportmate-backend.fastapicloud.dev`
- **托管平台与配置**：FastAPI Cloud（Hobby 免费套餐，Deployment `5432185c-f6e6-490f-9a0d-3b867774bd6d`，Python 3.12，`SPORTMATE_CORS_ORIGINS=*`，`SPORTMATE_AUTO_SEED=true`，`SPORTMATE_DATABASE_URL=sqlite:////tmp/sportmate.db`，`SPORTMATE_TOKEN_TTL_DAYS=30`）
- **实测截图证据**：
  - [`docs/shots/beta-backend/issue30-public-health.png`](shots/beta-backend/issue30-public-health.png)
  - [`docs/shots/beta-backend/issue30-public-swagger.png`](shots/beta-backend/issue30-public-swagger.png)
  - [`docs/shots/beta-backend/issue31-public-cors-login-activities.png`](shots/beta-backend/issue31-public-cors-login-activities.png)

> **关于 Render 镜像说明**：Render 新账号 Free 套餐部署前要求 Stripe 外币卡预授权验卡（国内单标/部分双币卡会被拒），因此已优先部署至免绑卡的 FastAPI 官方云平台 **FastAPI Cloud** 确保公网地址立即可用；仓库根目录与 `src/backend/` 的 [`render.yaml`](../render.yaml) 均已完整对齐，持有已验卡 Render 账号的成员仍可按下方第 1–2 节一键镜像部署。

---

## 1. Render 一键 Blueprint 部署（镜像备用）

仓库根目录与 `src/backend/` 均已配置一致的 [`render.yaml`](../render.yaml)：

- 一键部署链接（登录后打开）：
  https://render.com/deploy?repo=https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy
- 关键配置项：
  - `rootDir`: `src/backend`
  - `runtime`: `python`（`PYTHON_VERSION=3.12.5`）
  - `region`: `singapore`
  - `branch`: `main`
  - `buildCommand`: `pip install -r requirements.txt`
  - `startCommand`: `uvicorn main:app --host 0.0.0.0 --port $PORT`
  - `healthCheckPath`: `/health`

---

## 2. Render Dashboard 手动部署步骤

如果不用 Blueprint 一键导入，可在 Render 控制台按以下步骤新建 **Web Service**：

1. **Connect Repository**：选择 `Falcons-FZU-MU-SE-GROUP12/SportsBuddy`，分支选 `main`。
2. **Root Directory**：填写 `src/backend`。
3. **Build Command**：`pip install -r requirements.txt`
4. **Start Command**：`uvicorn main:app --host 0.0.0.0 --port $PORT`
5. **Health Check Path**：`/health`
6. **Environment Variables（5 项核心配置）**：

| 变量名 | 推荐值 | 说明 |
| --- | --- | --- |
| `PYTHON_VERSION` | `3.12.5` | 指定 Python 3.12 运行时 |
| `SPORTMATE_DATABASE_URL` | `sqlite:///./data/sportmate.db` | SQLite 本地存储（付费盘可改为 `sqlite:////var/data/sportmate.db`） |
| `SPORTMATE_TOKEN_TTL_DAYS` | `30` | 登录态 Token 有效期（天） |
| `SPORTMATE_CORS_ORIGINS` | `*` | 允许托管前端跨源访问（可按逗号指定白名单域名） |
| `SPORTMATE_AUTO_SEED` | `true` | 服务启动时幂等写入演示账号、历史完赛记录与 4 场未来活动 |

> 可选环境变量：`SPORTMATE_LLM_API_KEY`、`SPORTMATE_LLM_BASE_URL`、`SPORTMATE_LLM_MODEL`、`SPORTMATE_LLM_TIMEOUT_SECONDS`。未配置时 `/match/parse` 自动使用本地规则引擎，不影响正常运行。

---

## 3. 公网健康检查与全链路接口验证

默认以当前已上线的公网地址 `https://sportmate-backend.fastapicloud.dev` 为例（如切换 Render 镜像可替换为对应 `.onrender.com` 域名）：

### Bash / curl

```bash
BASE="https://sportmate-backend.fastapicloud.dev"

# 1. 健康检查（需返回 200 且 database="ok", counts.sports=10, counts.users>=3）
curl -sS "$BASE/health"

# 2. 运动项目列表
curl -sS "$BASE/sports"

# 3. 演示账号登录（demo_lisi / demo123456）
TOKEN=$(curl -sS -X POST "$BASE/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"demo_lisi","password":"demo123456"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 4. 活动列表、站内提醒、一句话找局
curl -sS "$BASE/activities"
curl -sS -H "Authorization: Bearer $TOKEN" "$BASE/reminders"
curl -sS -G -H "Authorization: Bearer $TOKEN" --data-urlencode "q=明天下午想在旗山打羽球" "$BASE/match/parse"
```

### Windows PowerShell

```powershell
$Base = "https://sportmate-backend.fastapicloud.dev"
Invoke-RestMethod "$Base/health"
Invoke-RestMethod "$Base/sports"

$login = Invoke-RestMethod -Method Post -Uri "$Base/auth/login" `
  -ContentType "application/json" `
  -Body '{"username":"demo_lisi","password":"demo123456"}'
$Headers = @{ Authorization = "Bearer $($login.access_token)" }

Invoke-RestMethod -Uri "$Base/reminders" -Headers $Headers
Invoke-RestMethod -Uri "$Base/activities/mine" -Headers $Headers
```

---

## 4. 前端托管接入方式（联动 Issue #31）

静态前端（GitHub Pages / Vercel / 本地静态服务）无需修改源码即可通过 URL 参数直连公网后端：

```text
https://<your-frontend-host>/?mock=0&api=https://sportmate-backend.fastapicloud.dev
```

也可打开 Swagger UI 在线查看并调试全部接口：

```text
https://sportmate-backend.fastapicloud.dev/docs
```

---

## 5. Render Free 实例冷启动与演示账号说明

- **冷启动说明**：Render Free 实例在无请求约 15 分钟后会进入休眠，休眠后的首次请求需等待 **30–60 秒** 唤醒。建议课堂答辩或老师验收前 2 分钟先访问一次 `/health` 完成预热。
- **数据自愈**：Free 套餐无持久化磁盘，实例重启后 SQLite 会重置；因配置了 `SPORTMATE_AUTO_SEED=true`，服务在启动 `lifespan` 中会自动幂等执行 `seed_demo_data()`，确保演示账号与活动立即可用。

| 账号 | 密码 | 昵称 | 校区 | 默认数据 |
| --- | --- | --- | --- | --- |
| `demo_org` | `demo123456` | 张三 | 旗山校区 | 发起 4 场未来活动 + 1 场历史完赛活动 |
| `demo_lisi` | `demo123456` | 李四 | 旗山校区 | 已报名「今晚篮球半场 3v3」，含历史签到/评价/信用分日志 |
| `demo_wangwu` | `demo123456` | 王五 | 铜盘校区 | 已报名「周末羽毛球双打」 |
