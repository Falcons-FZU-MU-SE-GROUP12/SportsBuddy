# SportsBuddy 前端公网托管与访问说明（Issue #31 / B6）

本文档说明静态前端如何公网托管、如何指向已上线的公网后端，以及验收时的访问方式与参数用法。后端侧的 CORS、自动种子数据、公网联调已由 B5/B6 后端任务完成（见 [`deploy-backend-render.md`](deploy-backend-render.md)），本文只覆盖前端托管这一半。

---

## 0. 上线信息（可直接使用）

- **公网后端**：https://sportmate-backend.fastapicloud.dev
  - 健康检查：https://sportmate-backend.fastapicloud.dev/health
  - 在线 Swagger：https://sportmate-backend.fastapicloud.dev/docs
- **前端托管方式**：GitHub Pages（public 仓库，零成本、无需绑卡）
- **前端应用公网地址**（托管开启后）：
  ```
  https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
  ```
- **默认演示账号**（密码均为 `demo123456`，后端启动时自动种子写入）：

  | 账号 | 昵称 | 身份 | 用途 |
  | --- | --- | --- | --- |
  | `demo_org` | 张三 | 发起人（旗山校区） | 发起活动、签到码、考勤 |
  | `demo_lisi` | 李四 | 已报名参与者（旗山校区） | 报名、签到、评价，含历史信用分 |
  | `demo_wangwu` | 王五 | 已报名参与者（铜盘校区） | 另一名参与者对照 |

---

## 1. 为什么前端不需要改请求层

前端请求层 `src/frontend/frontend/src/api/http.js` 的后端地址解析顺序已经支持运行时配置：

1. 地址栏 `?api=<地址>` 临时指定（优先级最高，刷新即失效）；
2. `index.html` 里 `window.__SPORTMATE_CONFIG__.apiBaseUrl` 构建时注入的默认地址；
3. 兜底本地后端 `http://127.0.0.1:8000`。

是否使用离线示意数据同理：地址栏 `?mock=0` 走真实后端、`?mock=1` 强制离线，优先级高于 `index.html` 的 `useMock`。

因此公网托管只需要做两件事：把 `index.html` 的默认配置指向公网后端，再把静态目录托管出去，请求层代码无需改动。

---

## 2. 默认配置改动（`src/frontend/frontend/index.html`）

将 `index.html` 末尾的配置块改为默认直连公网后端：

```html
<script>
  window.__SPORTMATE_CONFIG__ = {
    useMock: false,
    apiBaseUrl: 'https://sportmate-backend.fastapicloud.dev',
  }
</script>
```

- `useMock: false`：公网打开默认走真实后端；
- `apiBaseUrl`：指向已上线的 FastAPI Cloud 实例；
- 保留 `?mock=1` 离线兜底：答辩现场若断网或后端未唤醒，仍可在地址栏加 `?mock=1` 切回内置示意数据演示，无需改文件。

> 注意：线上实例冷启动约需 30–60 秒，首次打开若提示连接不上，稍等重试即可；建议验收前 2 分钟先访问一次 `/health` 预热。

---

## 3. GitHub Pages 托管步骤

仓库为 public，直接用 GitHub Pages 发布静态目录：

1. 进入仓库 `Settings → Pages`；
2. `Source` 选择 `Deploy from a branch`；
3. `Branch` 选 `main`，目录留 `/(root)`，保存；
4. 在仓库根目录新增空文件 `.nojekyll`（阻止 Jekyll 处理，避免下划线开头文件被忽略），提交；
5. 等待 1–2 分钟，访问：
   ```
   https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/
   ```

工程位于 `src/frontend/frontend/`，所以公网 URL 必须带上这层路径；工程内部全部使用相对路径，换域名、换子目录不需要改代码。

备选托管（不推荐优先使用）：Vercel / Netlify 静态部署，输出目录指向 `src/frontend/frontend/`，其余参数用法相同。

---

## 4. 访问参数说明

| 参数 | 作用 |
| --- | --- |
| `?mock=0` | 本次打开走真实后端（默认配置已是 false，可省略） |
| `?mock=1` | 强制使用内置离线示意数据（断网兜底对比用） |
| `?api=<地址>` | 临时覆盖后端地址，不刷新覆盖默认配置 |

直连公网后端的完整打开方式（免本地起服务）：

```
https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/?mock=0&api=https://sportmate-backend.fastapicloud.dev
```

---

## 5. 验收对照（对应 Issue #31 验收标准）

| 验收标准 | 落地方式 | 证据 |
| --- | --- | --- |
| 公网前端 URL 可访问 | GitHub Pages 发布 `src/frontend/frontend/` | 公网 URL 打开截图 |
| API base 可配置（`?api=`） | `http.js` 解析顺序支持 `?api=` 覆盖 | 带 `?api=` 参数打开的截图 |
| 登录对公网后端可用 | 默认 `useMock:false` + 公网 CORS `*` | `demo_lisi / demo123456` 登录并加载公网活动列表截图/GIF |

联调已由后端侧验证：`OPTIONS /auth/login` 带 `Origin: https://falcons-fzu-mu-se-group12.github.io` 返回 200 且 `Access-Control-Allow-Origin: *`，静态前端经 `?mock=0&api=...` 跨域登录 `demo_lisi / demo123456` 并成功加载 4 场公网活动（见 `docs/shots/beta-backend/issue31-public-cors-login-activities.png`）。

---

## 6. 本地复现（验收前自检）

```bash
# 终端 A：起后端（可选，公网模式不需要）
cd src/backend
python -m uvicorn main:app --port 8000

# 终端 B：起前端静态服务
cd src/frontend
node tools/server.mjs
```

浏览器打开（直连公网后端，本机不必起后端）：

```
http://127.0.0.1:5178/frontend/?mock=0&api=https://sportmate-backend.fastapicloud.dev
```

登录 `demo_lisi / demo123456`，进入活动列表确认加载公网种子活动，即为通过。
