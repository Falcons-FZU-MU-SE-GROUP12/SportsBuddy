# SportsBuddy 答辩演示启动说明（Beta v0.2.0 / 换电脑版）

演示的是 **真实前后端（v0.2.0-beta）**，不是墨刀原型。
演示地址固定为：**http://127.0.0.1:5178/frontend/?mock=0**
后端交互式接口文档（Swagger UI）：**http://127.0.0.1:8000/docs**

---

## 快速通道：Windows 一键启动（Beta v0.2.0 推荐）

如果已在仓库根目录准备好 Python 3.11+（或 `src\backend\.venv`）与 Node.js 18+，直接双击或命令行运行：

```cmd
start-beta.cmd
```

脚本会自动完成：
1. 自动探测 `src\backend\.venv\Scripts\python.exe`（回退 `py -3.11` / `python`）与 Node.js；
2. 幂等运行 `src\backend\seed_demo.py`（初始化演示账号、历史完赛记录、信用分变动日志与即将开始活动）；
3. 在独立窗口启动 FastAPI 后端（`127.0.0.1:8000`）与零依赖前端静态服务（`127.0.0.1:5178`）；
4. 等待 2 秒后自动打开浏览器 `http://127.0.0.1:5178/frontend/?mock=0`，并打印演示账号与 Beta 演示路径。

> 首次在新电脑运行前，如尚未安装后端依赖，请先按下方第 0、1 步完成一次 `pip install -r requirements.txt`。

---

## 0. 准备（只需一次）

安装：
- Git
- Python 3.11+（`python --version` 能显示版本）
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

浏览器打开：

```
http://127.0.0.1:5178/frontend/?mock=0
```

> `?mock=0` 表示使用真实后端；`?mock=1` 是离线假数据，答辩不要用。

---

## 4. 演示账号（密码都是 demo123456）

| 账号 | 身份 | 用途 |
| --- | --- | --- |
| `demo_org` | 张三（发起者） | 展示发起活动、管理页提醒、签到码、考勤记录 |
| `demo_lisi` | 李四（已报名 / 有完赛记录） | 展示站内提醒横幅、NLP 一句话找局、运动统计与信用分日志、报名/签到/评价 |
| `demo_wangwu` | 王五（已报名） | 展示另一个参与者与跨校区活动 |

### Beta v0.2.0 推荐演示路径（约 3–5 分钟）

1. **站内提醒横幅**：用 `demo_lisi / demo123456` 登录 → 找局首页顶部展示「⏰ 即将开始 · 站内提醒」卡片，支持一键查看详情或前往签到；
2. **一句话 NLP 时间匹配**：在找局搜索框输入中文需求（如 `这周末羽毛球，水平一般`）→ 展示时间词解析（`时间「周末」`）、靠谱度加权与中文匹配理由标签（高信用发起人 / 常玩项目 / 解释文案）；
3. **活动列表关键词搜索与图标修复**：进入「找局列表」→ 输入关键词搜索（如 `羽毛球` 或 `风雨操场`）并叠加筛选，验证 Emoji 图标正常渲染（DEF-05 已关闭）；
4. **个人运动统计与信用分审计日志**：进入「我的」页面 → 展示「📊 我的运动统计」（到场率、完赛场次、项目分布）与「📜 信用分变动记录」（初始 80 / 签到 +2 / 爽约 -10 / 临期取消 -2 完整流水）；
5. **防鸽子全链路闭环**：报名 / 取消 → 输入签到码签到（信用分实时记录）→ 切 `demo_org` 在「管理」页查看提醒并记录考勤 → 参与者提交评价；
6. **工程证据速览**：打开 `http://127.0.0.1:8000/docs` 展示 v0.2.0-beta 新增的 `/reminders`、`/me/stats`、`/me/credit-logs` 等接口。

> Alpha 基础路径保留：登录 → 找局首页 → 活动列表（筛选）→ 活动详情 → 报名 / 取消 → 签到 → 考勤 → 评价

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

### Beta 阶段兜底（v0.2.0-beta）
1. 打开 Beta 答辩 PPT `assignment6/slides/Falcons-Beta-Sprint-Defense.pptx`（第 8–11 页含真实截图与工程质量/燃尽图）
2. 打开 `assignment6/evidence/shots/` 的 9 张 Beta 真实后端截图（提醒横幅 / NLP 时间匹配 / 关键词搜索 / 运动统计与信用日志 / 管理页 / Swagger 文档）
3. 展示 `assignment6/evidence/` 下的 Beta 回归与全链路验证报告

### Alpha 阶段兜底（保留）
1. 打开 Alpha PPT 第 8 页（What runs today）与第 11 页（Test results）
2. 打开仓库 `docs/e2e/` 的 11 张逐步截图（登录→评价全链路）
3. 打开 `docs/e2e/e2e-report-2026-11-28.md` 说明 9/9 断言通过
4. 墨刀原型链接仅作补充，不作为产品演示
