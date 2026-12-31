# 双 AI 项目协作宪章
本文件为唯一规范源。Codex 和 Antigravity 在仓根首先运行 `python -B scripts/hub_cli.py brief`，再读 PROJECT_STATE.yaml、collab/CURRENT_HANDOFF.md 与 collab/ACTIVE_TASK.md。以下命令省略相同 Python 前缀。新项目先读 TEMPLATE_BOOTSTRAP.md。

## 协作边界
- 单一活跃工单，当前仓为治理设备。其他设备只接收明确授权的最小材料。多机器或多个克隆之间不共享文件锁，统一在一个工作副本接力。
- 写入或跑批前执行 `lock --agent <AI> --role <ROLE>`。AI 取 CODEX 或 ANTIGRAVITY，研究者用 HUMAN。角色为 ORCHESTRATE 编排、BUILD 开发、DIAGNOSE 诊断、AUDIT 审查、WRITE 写作。任何已有锁均先核实，同名会话也不能并写。仅研究者明确授权后可 --force。
- 每槽最多一个 ACTIVE，定稿用 `resolve <slot>`。候选保留独立路径与版本。替换时在同一次状态更新中先把旧版改为 SUPERSEDED 并填 replaced_by，再激活新版。远端条目不代表已验真。
- 原始输入、已签名资产只读。凭据、个人信息、受限正文、逐条敏感样本不得入日志、账本、Git 或外传。只保留可披露汇总、指纹与来源标识。敏感材料用受控区，公开前人工复查。CLI 只做启发式扫描。

## 四条触发口令
1. **BUILD** 取 BUILD 锁，按工单实现并自测。记录作者、版本、输入指纹、复现命令与结果。候选暂不升 ACTIVE、不入正式账本。交另一 AI 做 AUDIT。
2. **AUDIT** 核实执行者为另一 AI，取 AUDIT 锁，执行 `review-init <topic> --agent <AI>`。只读复核候选、哈希、口径或接口、测试与防泄露，仅写审查和交接记录。签发 PASS 或 CHANGES_REQUESTED，禁止自审。需整改则退回 BUILD，修订后重审。
3. **APPROVE / 批准收口** 仅在研究者批准、另一 AI 已签 PASS 且版本指纹未变时取 ORCHESTRATE 锁。核对审查单后更新槽位、证据或规格账本，引用审查路径，收尾后做轻量 Git 提交。缺审查或版本变化时停止。
4. **QUICK / 轻量维护** 单 AI 取对应角色锁，局部修改并自测，可免审。涉及结论、数据冻结、发布、规格变化或定稿升格必须转 BUILD。

## 统一收尾
追加 CHANGELOG.md，运行 `verify --check-sha`。失败不升格，修复或记录阻塞。执行 `handoff --agent <AI> --role <ROLE> --next <NEXT_AI> --next-role <NEXT_ROLE> --summary "<SUMMARY>"`，自动归档旧卡。再 brief 确认 NONE，交接卡不超过 60 行。已结工单另存 collab/archive/。提交前逐件检查暂存内容可披露且小于 1 MiB。未授权不得推送。
