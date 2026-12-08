# Issue #26 · DEF-05 运动图标 emoji 渲染 —— 复验、截图与验收记录

> 本文是 Beta Sprint B1（Issue #26）的**独立复验记录与证据页**：代码修复已由 Haoze Li 在
> PR #25 中合入 main（`80bacc8` 修复 + `64f3afe` 测试），本文负责按 Issue 的 Evidence
> 要求补齐「运行截图 + 测试结果 + 可复现步骤」，并逐条核对三条验收标准。
> 图片用相对路径 `../shots/`，贴到 Issue 评论里时换成
> `https://raw.githubusercontent.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/main/docs/shots/` 前缀。

| 项 | 内容 |
|---|---|
| Issue | [#26 [Beta][FE] Fix DEF-05: render sport icons as emoji, not English keys](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/26)（Beta Sprint · 2 点） |
| 缺陷编号 | DEF-05（来源：`docs/e2e/e2e-report-2026-11-28.md:88-96`） |
| 修复提交 | `80bacc8 fix(icons): map sport icon keys to emoji (DEF-05)`、`64f3afe test: add verify section J for DEF-05 (183 checks)`（随 PR #25 合入） |
| 复验基线 | `main` @ `f6c6504` |
| 影响页面 | 活动列表 `#/activities`、找局 `#/discover`、发起活动 `#/activity-new`、我的 `#/me`、我的局 `#/manage` |
| 运行方式 | 真实后端 FastAPI（127.0.0.1:8000）+ 前端 `?mock=0`，非离线示意数据 |

---

## 1. 验收标准逐条对照

| AC | 结论 | 实现 | 证据 |
|---|---|---|---|
| ① Icon keys render as emoji | ✅ | `store.js` 新增 `SPORT_EMOJI` 字典与 `sportEmoji(icon)`：英文键名查表、已是 emoji 原样透传、认不出回落 🤸；`sportIconOf()` 与 4 个页面统一走它 | `verify.mjs` J 段（5 项）；[../shots/issue26-list-390.png](../shots/issue26-list-390.png) 卡片图标 🏃/🏀/🏸；[../shots/issue26-before-390.png](../shots/issue26-before-390.png) 为同一页面修复前（`a22084f`）的对照 |
| ② Filter chips show emoji + Chinese label | ✅ | 活动列表 / 找局 / 发起活动 / 我的页的芯片与下拉统一改成 `sportEmoji(s.icon) + s.name`，不再拼 `s.icon` 原值 | J 段断言 `🏀 篮球` 且不含 `basketball 篮球`；[../shots/issue26-list-390.png](../shots/issue26-list-390.png) 中 🏀 篮球 / 🏸 羽毛球 / ⚽ 足球 / 🏓 乒乓球 … |
| ③ No layout overflow at 320px | ✅ | 芯片文案变短（最长「🏋️ 健身」）；`.sm-filters` 横向滚动 + `.sm-chip` nowrap；图标仍是固定 42×42 | [../shots/issue26-list-320.png](../shots/issue26-list-320.png)，320×760 实测 `scrollWidth == innerWidth == 320` |

---

## 2. 根因

- 后端 `sports` 表 `icon` 字段存的是**英文键名**（`src/backend/db.py:126-135` 的种子：
  `basketball` / `badminton` / `table-tennis` …），`models.py:113` 中类型为 `String(32)`。
- 前端把这列当**图标字符**直接拼进模板：`store.js` 的 `sportIconOf()` 返回 `s.icon`，
  `pages/activities.js`、`activity-new.js`、`discover.js`、`me.js` 又直接拼 `${s.icon} ${s.name}`。
- 于是 42×42 的图标位里塞进 `badminton` 这种 9 个字母的英文串，`font-size:21px` 下直接顶出卡片、
  盖住标题；筛选芯片变成「table-tennis 乒乓球」。与 E2E 报告记录的现象一致。

选择在前端做展示层翻译、而不是改后端数据：后端 `icon` 是稳定键名（新增项目补一行映射即可），
`?mock=1` 的夹具本来就是 emoji，映射对它是 no-op。

---

## 3. 修复涉及的文件（已合入 main）

| 文件 | 改动 |
|---|---|
| `frontend/src/store.js` | 新增 `SPORT_EMOJI`（后端 10 个键名 + `swimming`）与 `sportEmoji(icon)`；`sportIconOf()` 改为 `s ? sportEmoji(s.icon) : '🤸'` |
| `frontend/src/pages/activities.js` | 项目筛选芯片 label → `${sportEmoji(s.icon)} ${s.name}` |
| `frontend/src/pages/discover.js` | 找局页「按条件筛」同上 |
| `frontend/src/pages/activity-new.js` | 发起活动「运动项目」下拉同上 |
| `frontend/src/pages/me.js` | 「常玩项目」多选芯片同上 |
| `tools/verify.mjs` | 新增 J 段 5 项断言（178 → 183 项），覆盖键名映射、unknown→🤸、emoji 透传、`sportIconOf`、列表页芯片文案 |

未改后端、未改 CSS：`.sm-act__sport` 42×42 / `font-size:21px`、`.sm-filters` 横向滚动、
`.sm-chip` nowrap 原本就是对的，问题只是被塞进了英文键名。

---

## 4. 运行截图（真实后端，非 mock）

截图脚本打印的 `mock: null` 与请求列表证明走的是 `127.0.0.1:8000`：

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/sports          → icon 全是英文键名（basketball / badminton / table-tennis …）
http://127.0.0.1:8000/activities?limit=8&offset=0&status=open
```

| 截图 | 页面 / 操作 | 内容 |
|---|---|---|
| [../shots/issue26-before-390.png](../shots/issue26-before-390.png) | 修复前 `a22084f`（独立 worktree 起服务，同一后端），390×844 | 复现 DEF-05：芯片「basketball 篮球」「badminton 羽毛球」「table-tennis 乒乓球」，卡片图标位是 `running` / `basketball` / `badminton` 英文串 |
| [../shots/issue26-list-390.png](../shots/issue26-list-390.png) | 修复后 `f6c6504`，390×844 | 芯片「🏀 篮球 / 🏸 羽毛球 / ⚽ 足球 / 🏓 乒乓球 …」，三张卡片图标分别为 🏃 / 🏀 / 🏸 |
| [../shots/issue26-list-320.png](../shots/issue26-list-320.png) | 修复后，320×760 | 芯片行按预期横向滚动，页面 `scrollWidth == innerWidth == 320`，卡片标题不被图标压住 |

---

## 5. 自动化测试

```text
$ cd src/frontend && node tools/verify.mjs
...
J. DEF-05 运动图标 emoji 映射（不再显示英文键名）
  ✓ J 英文键名映射到 emoji
  ✓ J 未知键名给兜底 emoji
  ✓ J 已是 emoji 的图标原样透传
  ✓ J 后端英文 icon 经 sportIconOf 转 emoji
  ✓ J 筛选芯片显示 emoji 而非英文键名
────────────────────────────────────────────────────────────────
全部通过：183 项检查
```

---

## 6. 怎么复现

```powershell
# 后端（Python 3.11+；首次启动自动建表 + 10 种运动种子数据，icon 为英文键名）
cd src/backend
py -m pip install -r requirements.txt
py -m uvicorn main:app --port 8000
py seed_demo.py                   # 3 账号 + 3 场可报名活动（跑步 / 篮球 / 羽毛球）

# 前端（零依赖，另开终端）
cd src/frontend
node tools/server.mjs             # http://127.0.0.1:5178/frontend/
node tools/verify.mjs             # 183 项自检

# 打开（加 ?mock=0 即真实后端）
#   http://127.0.0.1:5178/frontend/?mock=0#/activities

# 重新出截图（普通桌面环境）
node tools/shot7.mjs --url="http://127.0.0.1:5178/frontend/?mock=0#/activities" `
  --out=../../docs/shots/issue26-list-390.png --w=390 --h=844
node tools/shot7.mjs --url="http://127.0.0.1:5178/frontend/?mock=0#/activities" `
  --out=../../docs/shots/issue26-list-320.png --w=320 --h=760
```

修复前的对照图用同一个后端、换 `a22084f` 的前端代码重截：

```powershell
git worktree add ../SportsBuddy-before a22084f
cd ../SportsBuddy-before/src/frontend
node tools/server.mjs --port 5179
node tools/shot7.mjs --url="http://127.0.0.1:5179/frontend/?mock=0#/activities" `
  --out=<repo>/docs/shots/issue26-before-390.png --w=390 --h=844
```

---

## 7. 边界与说明

1. 只修展示层：后端 `sports.icon` 仍是英文键名，新项目上线时需在 `SPORT_EMOJI` 里补一行；
   未收录的键名回落 🤸，不会渲染英文或空串。
2. 未改动后端与数据库；`?mock=1` 的夹具本来就是 emoji，映射对它是 no-op。
3. 截图在本地 FastAPI + `seed_demo.py` 演示数据下截取，不是真实用户数据。
4. 320px 做了无头浏览器实测 `scrollWidth`，未覆盖真机字体缩放场景；
   emoji 的具体字形取决于系统 emoji 字体（Windows 为 Segoe UI Emoji）。
