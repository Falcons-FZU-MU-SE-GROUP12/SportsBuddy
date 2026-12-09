# B7 公网匹配接口部署复核记录 · 2026-12-09（Issue #32 运维/后端复核）

- **执行人**：张竞天（后端组）
- **公网地址**：https://sportmate-backend.fastapicloud.dev
- **复核范围**：`GET /health`、`GET /match/parse`（访客态与登录态）、`POST /match/parse`、`GET /match`（只读复核，不写脏演示库）

## 一、公网接口实测结果

| 检查项 | 请求 | HTTP | 关键返回 | 结论 |
| --- | --- | --- | --- | --- |
| 服务健康与自动种子 | `GET /health` | 200 | `database="ok"`, `auto_seed=true`, `counts={sports:10, users:3, activities:5}` | 通过 |
| 访客态一句话找局 | `GET /match/parse?q=今晚想在旗山校区打篮球，新手可以吗&use_llm=false` | 200 | `count=1`, `score=100.0`, `parse_source="rule"`, 识别 4 要素（篮球/旗山校区/beginner/今晚） | 通过 |
| 无 Key LLM 降级验证 | `GET /match/parse?q=今晚想在旗山校区打篮球，新手可以吗&use_llm=true` | 200 | `parse_source="rule"`, `llm_fallback=true`, 无 500 报错 | 通过 |
| 零命中草稿兜底 | `POST /match/parse`（`{"q":"周末想找人打网球","use_llm":true}`） | 200 | `count=0`, `parse_source="rule"`, `llm_fallback=true`, 返回可编辑 `draft`（`周末网球局`） | 通过 |
| 结构化条件匹配 | `GET /match?sport=篮球&campus=旗山校区` | 200 | 返回按分数降序排列的活动与 `reason.explanation` | 通过 |

## 二、复现命令（Windows PowerShell）

```powershell
$Base = "https://sportmate-backend.fastapicloud.dev"
Invoke-RestMethod "$Base/health"
Invoke-RestMethod "$Base/match/parse?q=$([uri]::EscapeDataString('今晚想在旗山校区打篮球，新手可以吗'))&use_llm=true"
Invoke-RestMethod -Method Post -Uri "$Base/match/parse" -ContentType "application/json" `
  -Body '{"q":"周末想找人打网球","use_llm":true}'
```

## 三、运维观察与答辩注意事项

- 公网环境未注入第三方付费 `SPORTMATE_LLM_API_KEY`，所有 `use_llm=true` 请求均稳定走本地规则引擎降级路径，对外统一口径为「规则引擎解析 + LLM 可选降级」；
- 免费实例冷启动约需 15–30 秒，课堂演示前 2 分钟建议先访问一次 `/health` 完成预热。
