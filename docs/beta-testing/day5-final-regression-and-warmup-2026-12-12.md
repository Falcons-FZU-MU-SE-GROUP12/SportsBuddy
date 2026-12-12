# Beta Day 5（2026-12-12）最终后端回归、公网预热与部署确认记录

- **执行人**：张竞天（832401323，后端组）
- **被测提交**：`95b5fdf`（含 PR `#40` DEF-09、PR `#41` DEF-10/DEF-11 与 181/217 终版基线）
- **确认线上后端部署**：FastAPI Cloud `https://sportmate-backend.fastapicloud.dev` — Deployment **`1a7a8b46-9429-48f3-a204-09e8ec0200f8`**（`status: "success"`，`created_at: 2026-12-12T06:45:44Z` / 14:45 CST）
- **确认线上前端部署**：GitHub Pages `https://falcons-fzu-mu-se-group12.github.io/SportsBuddy/src/frontend/frontend/`（实测已生效 `ui.js` DEF-09 `data-state`、`activity.js` DEF-11 `hasStarted` 与 `notifications.js` B8）

---

## 一、最终全量回归结果（冻结终版基线 181 / 217）

| 检查项 | 命令 | 实测结果 |
| --- | --- | --- |
| 后端代码规范 | `python -m ruff check .` | **0 errors**（All checks passed） |
| 后端全量测试 | `python -m pytest -q` | **181 passed / 0 failed** |
| DEF-01 并发抢位探针 | `python tools/race_probe.py` | **exit 0**（12 并发抢容量 2 → 2×201、10×409，`joined_count=2`、`slots_left=0`） |
| 前端静态与契约自检 | `node src/frontend/tools/verify.mjs` | **217 passed / 0 failed**（含 L 段 10 项 + M 段 DEF-09 10 项） |

---

## 二、`warmup_public.py` 两轮公网预热实测（2026-12-12 · Deployment `1a7a8b46`）

执行 `python src/backend/tools/warmup_public.py --rounds 2`，退出码 `0`（8/8 HTTP 200）：

| 轮次 | 端点 | HTTP | 实测耗时 | 响应大小 |
| --- | --- | --- | --- | --- |
| Round 1 | `GET /health` | **200** | 961.8 ms | 210 B |
| Round 1 | `GET /sports` | **200** | 1,028.8 ms | 649 B |
| Round 1 | `GET /activities?status=open` | **200** | 1,427.6 ms | 1,981 B |
| Round 1 | `GET /docs` | **200** | 1,059.1 ms | 958 B |
| Round 2 | `GET /health` | **200** | 1,011.3 ms | 210 B |
| Round 2 | `GET /sports` | **200** | 1,046.9 ms | 649 B |
| Round 2 | `GET /activities?status=open` | **200** | 791.8 ms | 1,981 B |
| Round 2 | `GET /docs` | **200** | 795.8 ms | 958 B |

---

## 三、双端终版部署确认结论

1. **FastAPI Cloud 后端**：Deployment `1a7a8b46` 状态为 `success`，`/health` 返回 `status="ok"`, `version="0.2.0-beta"`, `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}`；`?status=open` 返回 4 场开放局，`?status=finished` 返回 1 场历史局。
2. **GitHub Pages 前端**：已自动随 `main` 更新，拉取线上 `src/shared/ui.js`（含 `data-state`）与 `src/pages/activity.js`（含 `hasStarted`）确认 DEF-09、DEF-10、DEF-11 修复全部上线，解决了 `defect-log.md` 中“DEF-11 待重新部署公网”的收尾提醒。
3. **答辩预热口令**：答辩开讲前 3 分钟运行 `python src/backend/tools/warmup_public.py --rounds 2` 即可消除冷启动延迟。
