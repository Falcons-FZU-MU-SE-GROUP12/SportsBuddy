# SportsBuddy 答辩演示启动说明（换电脑版）

演示的是 **真实前后端**，不是墨刀原型。
- **零安装公网直接体验（推荐，GitHub Pages + FastAPI Cloud）**：**https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/**
- **公网后端健康检查 / Swagger**：https://sportmate-backend.fastapicloud.dev/health · https://sportmate-backend.fastapicloud.dev/docs
- **本地全套隔离演示地址（接本地 `:8000` 后端，必带 `?api=`，避免写脏公网库）**：**http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8000**
- **离线兜底模式（断网时使用）**：在任意入口 URL 后追加 `?mock=1`
- 相关文档：[`docs/deploy-frontend-pages.md`](deploy-frontend-pages.md) · [`docs/deploy-backend-render.md`](deploy-backend-render.md) · [`docs/srs-credit-rules-sync.md`](srs-credit-rules-sync.md)

---

## 0. 准备（只需一次）

安装：
- Git
- Python 3.11 / 3.12（推荐，与 `src/backend/.python-version` 一致；若本机为 **Python 3.14** 安装 `pydantic==2.10.4` 无 wheel，可先执行 `pip install "pydantic>=2.12.5"` 再装其余依赖）
- Node.js 18+（`node --version` 能显示版本）

然后克隆仓库：

```bash
git clone https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy.git
cd SportsBuddy
```

---

## 1. 启动后端（终端 A）

### Windows PowerShell

```powershell
cd SportsBuddy\src\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
python seed_demo.py
python -m uvicorn main:app --port 8000
```

### macOS / Linux

```bash
cd SportsBuddy/src/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
python seed_demo.py
python -m uvicorn main:app --port 8000
```

看到 `Uvicorn running on http://127.0.0.1:8000` 即成功。

> 如果 Windows 没有 `python` 命令，把上面的 `python` 换成 `py`。

---

## 2. 启动前端（终端 B，保持终端 A 不要关）

```bash
cd SportsBuddy/src/frontend
node tools/server.mjs
```

看到 `http://127.0.0.1:5178` 即成功。

---

## 3. 打开演示地址

- **公网直连（免启动本地后端与前端）**：
  ```
  https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
  ```
- **本地全套演示（务必显式加 `?api=http://127.0.0.1:8000` 覆盖默认公网配置，避免误写公网演示库）**：
  ```
  http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8000
  ```

> 说明：`index.html` 默认配置为 `useMock: false` 且指向公网后端；本地开发或运行本地 E2E 时必须显式加 `?api=http://127.0.0.1:8000`；断网演示时可加 `?mock=1` 切回内置示意数据。

---

## 4. 演示账号（密码都是 demo123456）

| 账号 | 身份 | 用途 |
| --- | --- | --- |
| `demo_org` | 张三（发起者） | 展示发起活动、签到码、考勤 |
| `demo_lisi` | 李四（已报名） | 展示报名、签到、评价 |
| `demo_wangwu` | 王五（已报名） | 展示另一个参与者 |

演示路径：
登录 → 找局首页（一句话找局 / 🔔 通知中心）→ 活动列表（筛选）→ 活动详情 → 报名 / 取消 → 签到 → 考勤 → 评价

---

## 5. 常见问题

**Q1：127.0.0.1 打不开？**
- 确认终端 A、B 都还开着，没有报错
- 后端先启动，再启动前端
- 端口被占用时：后端改用 `--port 8001`，前端地址改为
  `http://127.0.0.1:5178/frontend/?mock=0&api=http://127.0.0.1:8001`

**Q2：页面能开但登录报错？**
- 后端没启动或数据库路径不一致
- 在 `src/backend` 目录先跑 `python seed_demo.py`，再在**同一目录**启动 uvicorn

**Q3：没有活动数据？**
- 重新执行 `python seed_demo.py`（脚本可重复执行，不会重复造数据）

**Q4：换了一台电脑/没有环境？**
- 按本文从第 0 步重新来；或直接使用 PPT + `docs/e2e/` 的 11 张逐步截图做兜底展示

**Q5：想让另一台设备访问？**
- 默认只监听 127.0.0.1，只能本机访问
- 答辩建议用本机 + 投影/投屏；不要依赖局域网访问

---

## 6. 兜底方案（现场跑不起来时）

1. 打开 PPT 第 8 页（What runs today）与第 11 页（Test results）
2. 打开仓库 `docs/e2e/` 的 11 张逐步截图（登录→评价全链路）
3. 打开 `docs/e2e/e2e-report-2026-11-28.md` 说明 9/9 断言通过
4. 墨刀原型链接仅作补充，不作为 Alpha 产品演示
