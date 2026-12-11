# Beta Day 4（2026-12-11）后端全量回归、公网预热与部署确认记录

- **执行人**：张竞天（832401323，后端组）
- **关联 Issue**：[`#39 DEF-10 后端修复验证`](https://github.com/Falcons-FZU-MU-SE-GROUP12/SportsBuddy/issues/39)
- **确认线上部署**：FastAPI Cloud `https://sportmate-backend.fastapicloud.dev` — Deployment **`b848f88e-79c8-4dde-b77c-fcf639ac4baf`**（`status: "success"`，`created_at: 2026-12-11T07:04:51Z`）

---

## 一、后端全量回归（169+ → 178 项全过）

在合入于承昊 DEF-10 后端修复（6 项回归测试）与张鑫宇 Day 4 B8 边界回归（3 项回归测试）后，完整复跑全仓自动化检查：

| 检查项 | 命令 | 实测结果 |
| --- | --- | --- |
| 后端代码规范 | `python -m ruff check .` | **0 errors**（All checks passed） |
| DEF-10 专项测试 | `python -m pytest tests/test_issue39_def10_leave_guard.py -v` | **6 passed / 0 failed** |
| 后端全量测试 | `python -m pytest -q` | **178 passed / 0 failed**（在 `a50cb46` 169 项基线上新增 +9 项全绿） |
| DEF-01 并发抢位探针 | `python tools/race_probe.py` | **exit 0**（12 并发抢容量 2 → 2×201、10×409，`joined_count=2`、`slots_left=0`） |
| 前端静态与契约自检 | `node src/frontend/tools/verify.mjs` | **207 passed / 0 failed** |

---

## 二、`warmup_public.py` 两轮公网预热实测（2026-12-11）

执行 `python src/backend/tools/warmup_public.py --rounds 2` 对新部署 `b848f88e` 完成两轮预热，退出码 `0`：

| 轮次 | 端点 | HTTP | 实测耗时 | 响应大小 |
| --- | --- | --- | --- | --- |
| Round 1 | `GET /health` | **200** | 1,291.7 ms | 210 B |
| Round 1 | `GET /sports` | **200** | 911.1 ms | 649 B |
| Round 1 | `GET /activities?status=open` | **200** | 2,050.2 ms | 1,981 B |
| Round 1 | `GET /docs` | **200** | 1,050.1 ms | 958 B |
| Round 2 | `GET /health` | **200** | 875.4 ms | 210 B |
| Round 2 | `GET /sports` | **200** | 1,134.1 ms | 649 B |
| Round 2 | `GET /activities?status=open` | **200** | 710.3 ms | 1,981 B |
| Round 2 | `GET /docs` | **200** | 1,063.2 ms | 958 B |

---

## 三、线上部署生效确认（DEF-10 真库只读防线复核）

对公网最新部署 `b848f88e` 的历史已结束演示活动 `id=1`（`上周羽毛球热身局`，`status="finished"`）使用 `demo_lisi` 发起 `DELETE /activities/1/join`：

- **响应状态与正文**：**HTTP 409**（1,065.5 ms），`{"detail":"活动已结束，无法取消报名","error":"service_error"}`
- **不变量核验（零脏写）**：
  - `demo_lisi` 信用分：**82 → 82**（不扣分）
  - `credit_logs` 条数：**2 → 2**（不新增扣分流水）
  - 活动 `id=1` 参与人数：**1 → 1**，`status="finished"`（不抹除历史参与记录）
- 确认 DEF-10 后端修复已在公网实例生效，待前端侧合入并交测试组（王少杰）复验关闭 `#39`。
