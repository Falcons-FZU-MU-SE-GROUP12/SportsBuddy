# SportsBuddy 后端编码规范（Beta 阶段版）

> 归属：后端组（张竞天、于承昊、张鑫宇、许博寓）  
> 适用范围：`src/backend/` 全部 Python 源码、测试与运维脚本  
> 配合工具：`ruff`（配置见 [`src/backend/ruff.toml`](../src/backend/ruff.toml)）+ `pytest`

---

## 1. 语言版本与基础格式

- **Python 版本**：统一以 **Python 3.11+** 为语法基线（Render 线上固定 `3.12.5`），所有模块顶部显式声明 `from __future__ import annotations`。
- **代码风格**：严格遵守 PEP 8、**4 空格缩进**（禁止 Tab）、单行最大长度 **100 字符**、UTF-8 无 BOM 编码。
- **文件编码约定**：`requirements.txt` 与配置文件必须保持 **ASCII-only**，避免 Windows GBK 默认编码导致 `pip install` 失败。

---

## 2. 命名与分层规范

后端按职责严格分层，禁止跨层耦合（例如路由层直接写 ORM 查询或权限判断）：

| 文件 | 职责边界 | 规范要求 |
| --- | --- | --- |
| `config.py` | 环境变量与业务常量 | 全大写蛇形命名（如 `RELIABILITY_JOIN_THRESHOLD`、`CORS_ORIGINS`）；解析函数保持纯函数便于单测 |
| `models.py` | SQLAlchemy 2.x ORM 表定义 | `Mapped[...]` 显式类型标注；枚举沿用 `(str, Enum)` 兼容 3.11；复合唯一约束在 `__table_args__` 显式声明 |
| `schemas.py` | Pydantic v2 请求/响应契约 | 输入模型以 `Create`/`Update`/`Request` 结尾，输出模型以 `Out`/`Response` 结尾；字段长度/数值范围在 Schema 层拦截 |
| `services.py` | 领域逻辑与事务边界 | 业务规则违规统一抛出 `ServiceError(status_code, message)`；由全局异常处理器转为统一 JSON |
| `converters.py` | ORM → 响应模型映射 | **机密字段可见性**（如 `checkin_code` 仅发起人可见）集中在此层控制，禁止分散在路由层 |
| `routers.py` | FastAPI HTTP 路由 | 只做参数接收、鉴权依赖注入与调用 `services`；静态子路径（如 `/activities/mine`）必须声明在动态路径 `/activities/{id}` 之前 |
| `deps.py` | FastAPI 依赖注入 | 区分强制鉴权 `get_current_user` 与可选鉴权 `get_optional_user`（访客态可用接口如 `/match/parse`） |
| `main.py` | 应用生命周期与中间件 | 通过 `lifespan` 执行幂等 `init_db()` 与受控 `seed_demo_data()`；统一挂载 `CORSMiddleware`、全局 422/ServiceError 处理器与 `/health` |

---

## 3. 时间、并发与安全红线

1. **时区一致性（必守）**
   - 客户端请求时间必须使用带显式偏移的 ISO-8601 字符串（如 `2026-12-09T19:00:00+08:00`）。
   - 服务层入库前通过 `ensure_aware_utc()` 统一归一为**朴素 UTC** 存储；内部时间比较统一使用 `db.utcnow()`（朴素 UTC），严禁混用 aware 与 naive `datetime`。
2. **并发容量防超员（DEF-01 红线）**
   - SQLite 通过 engine 事件监听显式开启 `BEGIN IMMEDIATE`，PostgreSQL 对活动行加 `SELECT ... FOR UPDATE`，并在 `registrations` 表保留 `(activity_id, user_id)` 唯一约束兜底。
   - 任何涉及名额占用的写操作都必须在锁内重查当前有效人数后再写入。
3. **信用分可重算原则**
   - 信用分（初始 `80`，签到 `+2`，临近取消 `-2`，爽约 `-10`，区间 `[0, 100]`，低于 `60` 禁报）统一由 `recalculate_reliability()` 基于全量记录重算，同步写入 `credit_logs` 审计流水，禁止手动散点加减。
4. **认证与密码安全**
   - 密码使用标准库 `PBKDF2-HMAC-SHA256`（24 万次迭代 + 随机盐），不存明文；Session Token 数据库仅存 `SHA-256` 摘要。
   - API 密钥（如 `SPORTMATE_LLM_API_KEY`）严禁硬编码或提交至仓库，只通过环境变量注入，未配置时必须无感降级到规则引擎。
5. **REST 响应契约**
   - 204 接口必须声明 `response_class=Response` 且无响应体。
   - 所有 4xx/422 错误均返回 `{"detail": "<中文可读字符串>", "error": "..."}`，不直接暴露 Pydantic 原始数组或内部堆栈。

---

## 4. 静态检查与自动化测试门槛

每次提交或提 PR 前，必须在 `src/backend/` 下全部通过以下检查：

```powershell
# 1. Ruff 代码规范检查（要求 0 错误）
python -m ruff check .

# 2. 全量单元测试与 Issue 验收集成测试（当前 129 项）
python -m pytest -v

# 3. 并发报名竞态回归探针（要求退出码 0，不超员）
python tools/race_probe.py
```

### Ruff 规则集说明（`src/backend/ruff.toml`）

- 启用规则：`E`（pycodestyle）、`F`（Pyflakes）、`I`（isort 导入排序）、`UP`（pyupgrade）、`B`（flake8-bugbear）、`SIM`（flake8-simplify）、`RUF`（Ruff 专项）。
- 显式豁免项：`B008`（FastAPI `Depends(...)` 默认参数写法）、`RUF001`/`RUF003`（中文界面文案与注释中的全角标点）、`UP042`（保持 `str, Enum` 序列化行为一致）。

### 测试编写约定

- 所有测试使用 `tests/conftest.py` 提供的内存 SQLite `TestClient` Fixture，**禁止在测试中污染本地磁盘数据库**。
- 每个 GitHub Issue 对应独立的 `tests/test_issue<编号>_*.py` 验收测试文件，覆盖正向路径、权限边界与异常状态码（400/401/403/404/409/422）。

---

## 5. Git 协作与提交规范

- **分支策略**：禁止直接强推 `main`；功能与缺陷修复按任务切出 `feat/<任务>` 或 `fix/<任务>` 分支，通过 Pull Request 合并。
- **Commit Message 格式**：采用 Conventional Commits 并关联 Issue 编号：
  ```text
  <type>(<scope>): <简明英文或中文描述> (#<issue_id>)
  ```
  常用 `type`：`feat`、`fix`、`test`、`docs`、`refactor`、`chore`。
- **工作日志同步**：每次 PR/提交完成后在仓库根目录 [`WORKLOG.md`](../WORKLOG.md) 最上方追加一行客观记录。
