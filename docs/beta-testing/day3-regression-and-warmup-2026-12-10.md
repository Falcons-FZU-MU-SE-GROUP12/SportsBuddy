# Beta Day 3（2026-12-10）全量回归、接口修复与公网预热记录

- **执行人**：张竞天（832401323，后端组）
- **基线提交**：`a764052`（Day 2 收尾 `main`）
- **公网后端**：https://sportmate-backend.fastapicloud.dev（最新部署 Deployment `ad99b340-ed94-4ec3-a720-fef0f290ae8a`）

---

## 一、Day 3 基线最终回归（151 项）

在修改任何代码前，先在最新 `main@a764052` 上完整复跑 Day 2 基线：

| 检查项 | 命令 | 结果 |
| --- | --- | --- |
| 后端代码规范 | `python -m ruff check .` | **0 errors**（All checks passed） |
| 后端全量测试 | `python -m pytest -q` | **151 passed / 0 failed** |
| DEF-01 并发抢位探针 | `python tools/race_probe.py` | **exit 0**（12 并发抢容量 2 → 2×201、10×409，`joined_count=2`、`slots_left=0`） |
| 前端静态与契约自检 | `node src/frontend/tools/verify.mjs` | **207 passed / 0 failed** |

---

## 二、接口问题排查与修复（`GET /activities?status=...` 状态刷新滞后）

### 1. 问题定位
审查 `src/backend/services.py` 中 `list_activities()` 发现：原先当客户端传入 `status` 筛选参数（如 `GET /activities?status=open`、`?status=ongoing`、`?status=finished`）时，SQL 在查询阶段直接按数据库落库的旧 `Activity.status` 过滤，之后才逐条调用 `refresh_activity_status()`。这会导致两类接口边界失真：
1. 已过结束时间但尚未被访问刷新过的活动（库里仍为 `open`），会被 `GET /activities?status=open` 误返回（且响应体里显示 `"status": "finished"`）；
2. 已开场或已结束的活动在首次被列表按 `?status=ongoing` 或 `?status=finished` 筛选时被漏查，同时分页 `offset`/`limit` 计数受脏数据影响。

### 2. 修复方案
- 修改 [`src/backend/services.py`](../../src/backend/services.py) 的 `list_activities()`：当传入 `status` 或 `only_available=True` 时，统一先刷新时间驱动状态（`open → ongoing → finished`），再按最新 `status` 与余位条件过滤并切片分页，最后提交状态刷新。
- 新增 3 项回归测试 [`src/backend/tests/test_day3_activities_status_filter.py`](../../src/backend/tests/test_day3_activities_status_filter.py)：
  - `test_day3_status_open_excludes_elapsed_activities_and_finished_includes_them`
  - `test_day3_status_ongoing_catches_newly_started_activity`
  - `test_day3_status_filter_pagination_counts_refreshed_rows_accurately`
- 修复后连同于承昊（B7 5 项）与张鑫宇（B8 5 项）新增回归测试，全量 `pytest` 提升至 **164 passed / 0 failed**，`ruff check .` 保持 **0 errors**。

---

## 三、公网预热脚本与实测耗时

新增答辩前可一键执行的公网只读预热脚本 [`src/backend/tools/warmup_public.py`](../../src/backend/tools/warmup_public.py)（零第三方依赖），在最新部署 `ad99b340` 上线后连续执行两轮预热（`python tools/warmup_public.py --rounds 2`）：

| 轮次 | 端点 | HTTP | 实测耗时 | 响应大小 |
| --- | --- | --- | --- | --- |
| Round 1 | `GET /health` | **200** | 943.2 ms | 210 B |
| Round 1 | `GET /sports` | **200** | 955.1 ms | 649 B |
| Round 1 | `GET /activities?status=open` | **200** | 768.1 ms | 1,981 B |
| Round 1 | `GET /docs` | **200** | 727.2 ms | 958 B |
| Round 2 | `GET /health` | **200** | 1,156.5 ms | 210 B |
| Round 2 | `GET /sports` | **200** | 732.8 ms | 649 B |
| Round 2 | `GET /activities?status=open` | **200** | 739.5 ms | 1,981 B |
| Round 2 | `GET /docs` | **200** | 1,504.0 ms | 958 B |

- 线上实测同步验证修复结果：`GET /activities?status=open` 精准返回 4 条 `open`（无 `finished` 混入），`GET /activities?status=finished` 精准返回 1 条历史完赛记录。
- **答辩前预热建议**：上台前 3 分钟运行 `python src/backend/tools/warmup_public.py --rounds 2`，确认退出码为 0。
