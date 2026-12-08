# 公网冒烟记录 · 2026-12-08

后端上线地址：**https://sportmate-backend.fastapicloud.dev**（FastAPI Cloud，提交 `55a8c23`）
前端：**未公网托管**，演示方式为本地静态服务 `?mock=0&api=https://sportmate-backend.fastapicloud.dev`

## 一、只读冒烟（不写数据，不污染演示库）

| 接口 | 结果 | 关键返回 |
| --- | --- | --- |
| `GET /health` | **200** | `status=ok, database=ok, auto_seed=true, counts={sports:10, users:3, activities:5}` |
| `GET /activities?limit=2` | **200** | 返回活动列表，首条「上周羽毛球热身局」 |
| `POST /auth/login`（demo_lisi） | **200** | 返回 bearer token |
| `GET /activities/mine` | **200** | `organized: 0`，`joined` 含「今晚篮球半场 3v3」 |
| `GET /reminders` | **200** | 返回 1 条即将开始的活动提醒 |
| `GET /match/parse?q=明天下午在旗山打羽球` | **200** | `count=1, parse_source=rule` |

结论：**后端公网可用，数据已种子化，免本地启动即可演示。**

## 二、两个必须写清楚的口径

1. **LLM 分支没有真实执行过**：`parse_source` 全是 `rule`（没配 `SPORTMATE_LLM_API_KEY`）。对外表述应为「规则引擎解析 + LLM 可选降级」，不要写「LLM 智能解释」。
2. **前端没有公网地址**：`falcons-fzu-mu-se-group12.github.io` 及 `/SportsBuddy/`、`/SportsBuddy/frontend/` 均 404，无 `gh-pages` 分支。B6（#31）实际只完成了「API base 可配置」，托管没落地。

## 三、复现命令

```powershell
$base = "https://sportmate-backend.fastapicloud.dev"
Invoke-RestMethod "$base/health"
$tok = (Invoke-RestMethod "$base/auth/login" -Method Post -ContentType "application/json" `
        -Body '{"username":"demo_lisi","password":"demo123456"}').access_token
Invoke-RestMethod "$base/activities/mine" -Headers @{ Authorization = "Bearer $tok" }
Invoke-RestMethod "$base/reminders"       -Headers @{ Authorization = "Bearer $tok" }
Invoke-RestMethod "$base/match/parse?q=明天下午在旗山打羽球"
```

## 四、本地回归（同版本 c525fcd）

`pytest 129 passed / ruff 0 / 探针 exit 0 / verify 183`，见 `records\2026-12-08-main\summary.md`。
公网与本地的接口行为一致，没有出现"本地过、线上挂"。
