# 测试记录 2026-12-09

- 被测版本：`d18c73e` (test/2026-12-09) — 2026-12-08 fix(manage): keep flash message after attendance submit (#12)
- 运行环境：Windows + Python 3.14.7（pydantic 2.12.5 / SQLAlchemy 2.1.2）+ Node v22.23.2
- 生成时间：2026-12-09 12:28:38

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| 后端 pytest | PASS | 142 项 / 失败 0 / 错误 0 / 跳过 0 / 22.55s |
| 代码规范 ruff | PASS | All checks passed! |
| 并发探针 DEF-01 | PASS | 结果: 本次未复现超员（容量守住了，但窗口可能只是没被撞到）。 |
| 前端 verify | PASS | [32m[1m全部通过：197 项检查[0m |
| E2E（真实后端+浏览器） | PASS | 合计 9 步：通过 9，失败 0 |

截图：13 张（e2e\）

## 原始文件
- pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt / e2e\
