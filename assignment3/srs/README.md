# Assignment 3 SRS 归档与 Beta 口径勘误说明

本目录保留作业三提交的原始基线文件：
- `需求规格说明书V3.1.docx`
- `需求规格说明书V3.1.pdf`

> **Beta 阶段口径勘误（Issue `#35` / DOC-02）**：  
> 原始 SRS V3.1 中关于「信用分初始 100、临期取消 −5、爽约 −15」的早期草案，已自 Alpha Issue `#15` 起按校园高频组局实际体验正式调整为 **初始 80、签到 +2、临期取消（<2h） −2、爽约 −10、区间 [0, 100]、<60 禁报**，并新增 `credit_logs` 审计流水与 DEF-04 考勤归属约束。  
> 完整权威对照表与代码常量索引见 [`docs/srs-credit-rules-sync.md`](../../docs/srs-credit-rules-sync.md)。
