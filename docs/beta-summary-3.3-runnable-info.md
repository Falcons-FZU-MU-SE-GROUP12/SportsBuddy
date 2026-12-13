# Beta 冲刺总结博客 · 3.3 可运行信息（成稿，可直接粘贴至 12/13 总结博客）

> **维护人**：许博寓（832401320，后端/运维） · **实测核验时间**：2026-12-13（FastAPI Cloud Deployment `ceaa429f`）

---

## 3.3 可运行信息（SportsBuddy v0.2.0-beta）

### 1. 公网直连体验（零安装，推荐评审直接使用）

本项目 Beta 版本已完成**前端静态托管 + 后端云端部署**全链路公网发布，无需本地安装环境，浏览器打开即可体验完整闭环（已包含 DEF-09 考勤全选、DEF-10/DEF-11 取消报名双向防护、B7 一句话匹配与 B8 通知中心）：

| 服务入口 | 公网地址 | 托管平台 | 2026-12-12 实测状态 |
| --- | --- | --- | --- |
| **Web 应用前端（直连公网后端）** | https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/ | GitHub Pages | **HTTP 200**（8/8 核心资源就绪，含 `ui.js` DEF-09、`activity.js` DEF-11、`notifications.js` B8） |
| **后端 API 服务根路径** | https://sportmate-backend.fastapicloud.dev | FastAPI Cloud | **HTTP 200**（Deployment `ceaa429f-c501-4217-a90d-8137c4ac69b2`，`status=success`，含 12/13 B7 晚间草稿修复） |
| **后端健康检查** | https://sportmate-backend.fastapicloud.dev/health | FastAPI Cloud | **HTTP 200**（`database="ok"`、`auto_seed=true`、`counts={sports:10,users:3,activities:5}`） |
| **交互式 OpenAPI / Swagger 文档** | https://sportmate-backend.fastapicloud.dev/docs | FastAPI Cloud | **HTTP 200**（支持在线调试全部接口） |
| **源代码仓库** | https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy | GitHub | `main` 分支，附完整部署、测试与验收文档 |

> **公网预热提示**：云端免费实例长时间闲置后可能存在首包冷启动（约 1–2 秒），答辩/评审前可执行 `python src/backend/tools/warmup_public.py --rounds 2`（2026-12-12 实测 8/8 端点全部 HTTP 200，热态响应 791–1,046 ms）。

---

### 2. 演示账号与 60 秒体验路径

系统启动时已通过 `SPORTMATE_AUTO_SEED=true` 自动幂等播种 **3 个演示账号 + 10 个运动项目 + 4 场未来开放局 + 1 场历史完赛局**（全部演示账号密码均为 **`demo123456`**）：

| 账号 | 角色 / 昵称 | 所属校区 | 建议体验功能 |
| --- | --- | --- | --- |
| `demo_org` | 张三（发起人） | 旗山校区 | 发起活动、查看 4 位签到码、「管理活动」全选考勤（DEF-09）、查看发起人视角通知中心（4 条） |
| `demo_lisi` | 李四（参与者） | 旗山校区 | 一句话找局（B7）、筛选活动、未开始活动报名/取消（DEF-11）、已结束活动仅展示评价（DEF-10）、顶栏 🔔 通知中心（B8，1 条） |
| `demo_wangwu` | 王五（参与者） | 铜盘校区 | 跨校区活动浏览、多参与者报名与信用分变更验证 |

**推荐 60 秒体验路径**：
1. 打开公网前端链接 → 用 `demo_lisi / demo123456` 登录；
2. 在「找局」页输入 `今晚想在旗山校区打篮球，新手可以吗` 体验 **B7 一句话匹配 + 推荐理由 + 无 Key 降级草稿**；
3. 点击顶栏 **🔔 铃铛红点** 进入 **B8 通知中心**，确认即将开始活动倒计时与角色跳转；
4. 进入「活动」列表筛选并打开详情：验证**未开始已报名**保留「取消报名」，**已结束活动**仅显示「评价同场伙伴」（后端对非法取消直接返回 **HTTP 409 不扣分**）；
5. 切换 `demo_org` 进入「我的局 → 管理活动」，验证签到码与「全选到场」状态联动（DEF-09）。

---

### 3. 本地隔离运行与离线兜底方式

> **重要（DEF-08 护栏）**：前端 `index.html` 默认指向公网后端以实现“点开即用”；本地开发、验收或跑 E2E 时**必须显式追加 `?mock=0&api=http://127.0.0.1:8000`** 避免写入公网演示库；断网/现场应急可追加 **`?mock=1`** 切换至内置模拟数据。

**方式 A：本地源码启动（推荐 Python 3.11 / 3.12，Node.js 18+）**

```bash
# 1. 克隆仓库
git clone https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy.git
cd SportsBuddy

# 2. 终端 A：启动本地后端（Python 3.14 若遇 pydantic==2.10.4 无 wheel，先安装 pydantic>=2.12.5）
cd src/backend
python -m pip install -r requirements.txt
python seed_demo.py
python -m uvicorn main:app --port 8000

# 3. 终端 B：启动本地静态前端
cd ../frontend
node tools/server.mjs

# 4. 浏览器访问本地全栈地址（带 ?api= 隔离公网库）
# http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8000
```

**方式 B：Docker 一键启动后端 / Render 镜像备份**
- **Docker Compose**：仓库根目录执行 `docker compose up -d`（持久化卷 `sportmate-data`，自动暴露 `:8000`）。
- **Render Blueprint 备份**：仓库已同步提供根目录 `render.yaml` 与 `src/backend/render.yaml`（说明见 [`docs/deploy-backend-render.md`](deploy-backend-render.md)），前端托管说明见 [`docs/deploy-frontend-pages.md`](deploy-frontend-pages.md)，答辩换机操作清单见 [`docs/DEMO.md`](DEMO.md)。

---

### 4. 终版自动化质量基线（2026-12-12 实测）

| 验证维度 | 命令 | 终版实测结果 |
| --- | --- | --- |
| 后端全量测试 | `cd src/backend && python -m pytest -q` | **183 passed / 0 failed**（12/12 终版基线 181 + 12/13 B7 晚间草稿与文案修复 2 项） |
| 后端代码规范 | `cd src/backend && python -m ruff check .` | **0 errors** |
| DEF-01 并发防超员探针 | `cd src/backend && python tools/race_probe.py` | **exit 0**（12 并发抢容量 2 → 2×201、10×409） |
| 前端静态与契约自检 | `cd src/frontend && node tools/verify.mjs` | **222 passed / 0 failed**（12/12 终版基线 217 + 12/13 N 段 B7 草稿带入与跨平台 E2E 守卫 5 项） |
| 浏览器全链路 E2E | `node src/frontend/tools/e2e.mjs` | **9/9 steps passed**（详见测试组最终回归报告） |
| 2026-12-12 公网双端冒烟 | [`docs/beta-testing/public-smoke-2026-12-12.md`](beta-testing/public-smoke-2026-12-12.md) | 前端 8/8 资源 200、后端全链路 200、DEF-10 线上 409 不扣分 |
