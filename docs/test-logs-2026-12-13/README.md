# 12/13 终版回归证据（王少杰，测试 #29 / B4）

被测版本：`main @ f1f4a50`（业务代码同 `3ef4fc4`：B7 晚间草稿修复 + CI；DEF-02 后端下推已经实测确认）
执行环境：Windows / Python 3.14.7 / Node v22 / 本地复跑（12/13 23:1x）

| 项 | 结果 | 证据文件 |
| --- | --- | --- |
| 后端 pytest | **183 passed / 0 failed / 0 error / 0 skipped**（21.5s，junit 权威计数） | `junit.xml`（`tests=183 failures=0 errors=0 skipped=0`）、`pytest.txt`（进度输出） |
| ruff | **All checks passed**（0 告警） | `ruff.txt` |
| 前端自检 verify.mjs | **217 / 217 全部通过** | `verify.txt` |

口径：183 = 12/12 基线 181 + 12/13 B7 晚间草稿修复的 2 条用例（`src/backend/tests/test_b7_draft_future_time_fix.py`）。217 未变（`verify.mjs` 未改动）。

命令：

```bash
# backend
cd src/backend && py -3.14 -m pytest -q --junitxml=../../docs/test-logs-2026-12-13/junit.xml
py -3.14 -m ruff check .
# frontend
cd src/frontend && node tools/verify.mjs
```

备注：`pytest.txt` 用 `-q` 只留进度行，完整通过数看 `junit.xml`；E2E 9/9 证据见 `docs/test-logs-2026-12-12/e2e.txt` 与 11 张截图（E2E 脚本未改动，12/12 结果继续有效）。
