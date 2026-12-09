# B1–B3 验收标准（11 条 AC）统一判定总表

> 归属：产品需求组（张子乐、叶毅帆）  
> 关联 Issue：B1 `#26` · B2 `#27`（上游 `#12`）· B3 `#28`（上游 `#13`）  
> 验收基线：`main@7471bef`（已含 PR `#25`、`#36`、`#37`、`d18c73e`、`e802d35`）

| 任务 | Issue | AC 编号 | 验收标准 | 证据位置 | 当前状态 |
| --- | --- | --- | --- | --- | --- |
| **B1** | `#26` | AC-1 | 运动图标由英文键名映射为 emoji（修复 DEF-05） | PR `#25`（`7e5bb57`、`80bacc8`）、`docs/03-acceptance/issue26-def05-verification.md` | **已通过并关闭** |
| **B1** | `#26` | AC-2 | 列表 / 发起 / 找局 / 我的四处筛选芯片均显示 emoji + 中文名 | `docs/shots/issue26-before-390.png` vs `issue26-list-390.png`、`verify.mjs` J 段 5 项 | **已通过并关闭** |
| **B1** | `#26` | AC-3 | 320px 窄屏无横向溢出 | `docs/shots/issue26-list-320.png` | **已通过并关闭** |
| **B2** | `#27` (`#12`) | AC-4 | 发起人可在 UI 内勾选到场并提交考勤（提交后保留 flash 提示） | `d18c73e`、`docs/shots/issue12-manage-01..03.png` | **已通过并关闭** |
| **B2** | `#27` (`#12`) | AC-5 | 发起人不被自动记入到场（DEF-04 回归保护） | `src/backend/tests/test_issue12_attendance_acceptance.py`、`test_issue32_nlp_and_b2_b3_integration.py` | **已通过并关闭** |
| **B2** | `#27` (`#12`) | AC-6 | 非发起人访问管理页被拦截 | `docs/shots/issue12-manage-04-non-organizer-blocked.png` | **已通过并关闭** |
| **B2** | `#27` (`#12`) | AC-7 | 截图、测试日志齐全且上游 `#12` 关闭 | `docs/issues-11-14-frontend-evidence.md`、`docs/test-logs-2026-12-09/` | **已通过并关闭** |
| **B3** | `#28` (`#13`) | AC-8 | 「我发起的」「我报名的」两 tab 分组与计数正确 | PR `#37`（`40d4d5c`）、`docs/issue13-my-activities.md` | **已通过并关闭** |
| **B3** | `#28` (`#13`) | AC-9 | 活动状态徽标与操作按钮路由正确，已结束活动隐藏「取消活动」 | `824812e`、`verify.mjs` K 段（总计 197 项全过） | **已通过并关闭** |
| **B3** | `#28` (`#13`) | AC-10 | 空态、发起态、报名态运行截图完整 | `docs/shots/issue28-empty-390.png` / `joined-390.png` / `organized-390.png` | **已通过并关闭** |
| **B3** | `#28` (`#13`) | AC-11 | 上游 `#13` 关闭并登记 WORKLOG | `d69b49c`、`WORKLOG.md` | **已通过并关闭** |
