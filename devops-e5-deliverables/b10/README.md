# E5 B10 DRAFT 交付说明

## 身份与范围

- 复现与候选生成：吴雨泽 / 241250085
- 补充交付：韩笑 / 241250079
- 小组/轨道：B10 / B
- 论文方法：DRAFT
- 本次范围：E5 论文 1 复现基线

## 贡献分工

| 成员 | 贡献 |
| --- | --- |
| 吴雨泽（241250085） | 真实构建复现、错误定位、两份提示词、OpenAI Codex 原始回复与复现记录 |
| 韩笑（241250079） | 候选 Dockerfile 提取落盘、候选来源记录（课程模板字段）、`decision.json` 的选择规则与哈希、模型版本改注为"未记录"、E5 证据的 LF 换行固定与 `SHA256SUMS` 重算、本说明与复现记录的同步更新 |

候选提取、来源记录整理与哈希重算在本人指令下由 AI 助手协助完成，命令输出与文件内容由本人核对；原始构建日志、提示词与模型回复未作改动。

## 复现结果

2026-11-03 在课程云服务器 Ubuntu 22.04.5 LTS / x86_64 / Docker 29.1.3 上执行 `make e5`。固定样例在 `RUN make` 处真实失败：

- Docker 构建退出码：`1`
- 根因行：`/bin/sh: 1: make: not found`
- 复现判定：`passed: true`
- 源码提交：`943b62f`
- DRAFT 服务镜像 ID：`sha256:aed6e93818d4cfa3ad8ae1d754059478093f2eda0e98ff38b233db449c763309a`

选定的原始证据位于 `evidence/20261103-133150/`。

## 模型交互

将真实日志生成的两份提示分别交给 OpenAI Codex（具体模型版本未记录），未通过 API 批量调用，日期为 2026-11-03。

| 提示 | 原始回复 | 观察 |
| --- | --- | --- |
| `prompt-error-driven.txt` | `model-responses/error-driven-response.md` | 根据失败日志显式安装 make、gcc 和 C 库开发文件 |
| `prompt-context-driven.txt` | `model-responses/context-driven-response.md` | 根据 README 中的 C 编译器与 GNU Make 需求安装 build-essential |

两份文件均保存对话模型的原始回复，除提取 `.Dockerfile` 时去掉 Markdown 围栏外未做人工修改。E5 记录候选与选择理由，不做候选构建和程序验证；这两项属于 E6。

## 候选与选择

两份回复已落盘为可直接消费的候选文件，来源记录按课程模板 `templates/候选来源记录.json` 的字段填写：

| 候选 | 文件 | 策略 | 结论 |
| --- | --- | --- | --- |
| 1 | `iter-01/candidates/candidate-01.Dockerfile` | error-driven | 选定 |
| 2 | `iter-01/candidates/candidate-02.Dockerfile` | context-driven | 保留为 E6 备选 |

选择规则为"最小依赖 + 直接命中错误行"：候选 1 安装的正是失败命令缺失的 `make`，外加该样例需要的编译器与 libc 头文件；候选 2 使用 `build-essential` 元包，范围更宽。规则、候选哈希、历史去重检查和 `validation_status: NOT_BUILT` 见 `iter-01/candidates/decision.json`。

## 证据索引

| 文件 | 用途 |
| --- | --- |
| `iter-01/Dockerfile` | 真实构建输入 |
| `iter-01/build-retry.log` | 完整 Docker BuildKit 原始日志 |
| `iter-01/result-retry.json` | 命令、退出码和复现判定 |
| `iter-01/error-localization.json` | 关键词命中与根因行 |
| `iter-01/prompt-error-driven.txt` | 错误驱动提示 |
| `iter-01/prompt-context-driven.txt` | 加入 README 的上下文驱动提示 |
| `iter-01/candidates/candidate-01.Dockerfile` | 错误驱动候选（选定） |
| `iter-01/candidates/candidate-02.Dockerfile` | 上下文驱动候选（备选） |
| `iter-01/candidates/candidate-01-source.json` | 候选 1 来源记录（模板字段） |
| `iter-01/candidates/candidate-02-source.json` | 候选 2 来源记录（模板字段） |
| `iter-01/candidates/decision.json` | 选择规则、理由、候选哈希 |
| `project/` | 实验时的固定项目副本 |
| `SHA256SUMS` | 所有提交证据和模型回复的完整性摘要 |