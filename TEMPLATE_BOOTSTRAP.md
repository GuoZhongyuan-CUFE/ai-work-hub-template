# 三步启动新项目
1. 用平台模板创建私有仓，或将本目录连同隐藏的 .agent 和 .gitignore 复制到新目录，排除 .git。手动复制后在新目录执行 `git init`。两种 AI 打开同一个新目录。
2. 使用 Python 3.11+，在对应环境执行 `python -m pip install PyYAML`。选下表一档，把下方口令中的尖括号内容替换后发给任一 AI。
3. 阅读开机摘要与验收结果，确认项目名、任务、治理设备、写锁 NONE。下一次用 BUILD 加任务，切到另一 AI 发 AUDIT，审查通过并确认后发 APPROVE。日常维护用 QUICK。

| 档位 | 适用与裁剪 | verify 的专项检查 |
|---|---|---|
| research（默认） | 科研写作、实证数据工程。保留证据账本，在 manuscripts 填稿件目录或文件。尚无稿件可留空。 | 账本本地路径、重复编号、已登记稿件的 EVID 引用 |
| dev | 软件、数据管道。把 entrypoints.spec 和 tests 改为实际规格和测试文件。可省略稿件配置。 | 两个入口文件存在且非空，实际测试另行执行 |
| study | 系统学习。保留工单和交接，slots 可为空，账本可不填。 | 基础结构、锁和已登记资产 |

三个档位保留公共骨架。相对路径从仓根算，建议用正斜杠。账本本地路径用反引号或 Markdown 内联链接，外部网址不联网验证。仅治理设备上的 ACTIVE 资产可在本机核验，文件摘要用 verify --check-sha。母板通过表示结构可用，项目占位符仍需填写。

## 建项初始化口令
> QUICK。仅在当前新副本初始化项目 <PROJECT_NAME>，档位 <PROFILE>，目标 <GOAL>，输入与权限 <SCOPE>，交付与验收 <ACCEPTANCE>。按 AGENTS.md 开机并加锁，配置 PROJECT_STATE.yaml 的设备、阶段与档位入口，填写唯一工单。按需建立最小目录。dev 档建立真实规格与可执行的最小测试并运行，缺少需求时列出阻塞。未验证资产保持空槽，不编造证据或审查结论。更新变更记录，运行 verify --check-sha、handoff 和 brief，报告待填项与下一口令。不修改母板，不推送。

## 快速检查
在仓根运行以下命令。可用 --help 查看各子命令参数。

    python -B scripts/hub_cli.py brief
    python -B scripts/hub_cli.py verify --check-sha
