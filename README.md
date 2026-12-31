# 双 AI 项目协作模板

用同一套文件管理科研写作、数据工程、代码开发或系统学习。网页端 AI 帮你规划任务，Codex 和 Antigravity 在新项目中轮流执行与审查。

**[网页 AI 建项任务词说明书](网页AI建项任务词说明书.md)** · [三步引导卡](TEMPLATE_BOOTSTRAP.md) · [协作规则](AGENTS.md)

## 第一次开项目

### 1. 用模板创建独立的私有仓库

登录 GitHub，打开[模板首页](https://github.com/GuoZhongyuan-CUFE/ai-work-hub-template)，点击 **Use this template → Create a new repository**。填写新项目名，选择 **Private**，完成创建。以后每个项目都从这里新建，无需保留本地母板。[GitHub 操作说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template)

### 2. 让网页端 AI 写出第一轮任务词

打开[网页 AI 建项任务词说明书](网页AI建项任务词说明书.md)，下载 Markdown 原文件并上传给网页端 AI，或复制全文。只发送私有仓库链接时，网页端 AI 可能无法读取。附上这段话，替换方括号中的内容即可。

> 请按附件说明书规划新项目。我想完成【最终成果】，手头有【可用材料】，限制是【时间、预算、禁止操作】。我已用模板建好独立副本。请推荐档位、划分阶段，给出一段能直接交给本地 AI 的首轮任务词，写清产物、验收和停止条件。

只描述材料和字段，不上传密钥、个人信息或受限原文。

### 3. 在本机打开新仓库

从**新项目**的 Code 菜单复制 HTTPS 地址。下面的 PowerShell 示例需要 Git、Python 3.11+ 和已获私有仓访问权的账号。在准备存放项目的目录中运行。

```powershell
git clone "<新项目的 HTTPS 地址>" "<新项目名>"
Set-Location -LiteralPath "<新项目名>"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyYAML
.\.venv\Scripts\python.exe -B scripts/hub_cli.py brief
```

让 Codex 或 Antigravity 打开这个新目录，选择其中的虚拟环境，粘贴网页 AI 生成的首轮任务词。两个 AI 应轮流使用**同一份本地目录**，不同克隆之间的写锁互不相通。

### 4. 核对初始化结果

首次开机看到 `<PROJECT_NAME>`、`<GOAL>` 和零个活跃资产是正常的。初始化完成后，核对[项目状态](PROJECT_STATE.yaml)和[当前工单](collab/ACTIVE_TASK.md)已写入真实项目名、目标、交付件和验收条件。

| 主要交付 | 档位 | 首轮重点 |
|---|---|---|
| 论文、研究报告、实证样本 | `research` | 核对来源、样本口径和证据编号，登记已有稿件路径 |
| 软件、可重复运行的数据管道 | `dev` | 指定真实规格文件与测试入口，实际运行最小测试 |
| 课程、读书或技能训练 | `study` | 约定练习、判分依据和复习时间，资产槽位可留空 |

收尾时运行 `python -B scripts/hub_cli.py verify --check-sha` 和 `python -B scripts/hub_cli.py brief`。确认治理检查通过、写锁为 `NONE`，再按工单单独验收实际成果。

## 日常接力的四条口令

把口令发到本地 AI 对话框。下表是可直接改写的例句，执行细节以 [AGENTS.md](AGENTS.md) 为准。

| 口令 | 交给谁 | 示例 |
|---|---|---|
| **QUICK** | 任一 AI | QUICK。初始化新项目，填写第一张工单，完成后停下。 |
| **BUILD** | 执行方 | BUILD。按当前工单完成候选成果，提交自测证据，交另一 AI 审查。 |
| **AUDIT** | 另一 AI | AUDIT。独立复核上一轮候选版本、验收结果和数据边界，在审查单写明裁决。 |
| **APPROVE** | 经你批准后交给收口方 | APPROVE。核对独立审查已通过且版本未变，更新定稿、账本和变更记录。 |

日常小修可以只用 QUICK。里程碑按 BUILD → AUDIT → 人工批准 → APPROVE 接力。审查要求修改时，退回 BUILD，修订后重新 AUDIT。每次换人先看[交接卡](collab/CURRENT_HANDOFF.md)，已有写锁时先核实占用者。

## 常用入口

[当前工单](collab/ACTIVE_TASK.md) · [审查记录](collab/reviews/README.md) · [证据或规格账本](evidence/EVIDENCE_OR_SPEC_LEDGER.md) · [决策记录](DECISIONS.md) · [变更记录](CHANGELOG.md)
