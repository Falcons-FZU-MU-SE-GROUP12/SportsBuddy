# 测试记录 2026-12-10-final

- 被测版本：`b17000a` (test/2026-12-10) — 2026-12-10 test(beta): day-2 regression 164/207/E2E 9-9, verify #12 flash, log DEF-09/DEF-10 (#12 #28)
- 运行环境：Windows + Python 3.14.7（pydantic 2.12.5 / SQLAlchemy 2.1.2）+ Node v22.23.2
- 生成时间：2026-12-10 17:22:34

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| 后端 pytest | PASS | 169 项 / 失败 0 / 错误 0 / 跳过 0 / 20.97s |
| 代码规范 ruff | PASS | All checks passed! |
| 并发探针 DEF-01 | PASS | 结果: 本次未复现超员（容量守住了，但窗口可能只是没被撞到）。 |
| 前端 verify | PASS | [32m[1m全部通过：207 项检查[0m |
| E2E（真实后端+浏览器） | PASS | 合计 9 步：通过 9，失败 0 |

截图：11 张（e2e\）

## 原始文件
- pytest.txt / junit.xml / ruff.txt / race_probe.txt / verify.txt / e2e.txt / e2e\
