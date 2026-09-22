# 八人贡献记录

配对组编号为 A10-B10。每个人至少负责一个可单独验收的产物，并保留 Issue、提交 SHA、MR/评审记录和验证命令。共同讨论不能替代个人证据。

## 成员名单

| 成员 | 所属组 |
| --- | --- |
| 陆俊达 | A10 |
| 陈夏桢 | A10 |
| 张靖宇 | A10 |
| 曾杨洋 | A10 |
| 苗子轩 | B10 |
| 韩笑 | B10 |
| 吴雨泽 | B10 |
| 茶子奕 | B10 |

## A10 固定主责

A10 四人的主责、依赖顺序与完成标准见 [A10_WORK_PLAN.md](A10_WORK_PLAN.md)：

| 成员 | 主责产物 |
| --- | --- |
| 陆俊达 | 统一 Job 模型与 BuildChecker 全量契约（E2-01/E2-03） |
| 陈夏桢 | EChecker baseline 与增量输出（E2-04） |
| 张靖宇 | 接口交接、错误码与 ADR（E2-06） |
| 曾杨洋 | 契约验证与提交整合（E2-07/E2-08） |

## 待办认领规则

- 所有任务统一列入 `BACKLOG.md` 和 GitLab Issues，不预先固定到个人。
- 有时间的成员自行认领 Issue，并在开始工作前把自己设为 Assignee。
- 同一任务可以由多人协作，但每个人需要留下可识别的提交、验证或评审记录。
- 完成后通过 Merge Request 合并，并把实际贡献登记到下表。
- 未被认领的任务保持“待认领”，不要提前填写成员姓名。

## 实际贡献登记

每完成一次工作追加一行，不要覆盖历史记录。

| 日期 | 成员 | Issue | 提交 SHA | 文件/内容 | 验证命令与结果 | 评审人 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-09-22 | 陆俊达 | Issue 待建，链接待补 | `7e7762c16978f4f5e3ff9c614075bde41a393885` | E2-07 独立复核：`validation/lujunda-2026-09-22.txt`（Windows/Python 3.12.6 环境差异说明）；E3-01 候选调研初稿：`experiment/candidates.md`（含上游真实 MD 候选核对） | `python devops-e2-deliverables/validate.py`：`9/9 checks passed` | 待 B10 成员评审 |
| 2026-09-22 | 陆俊达 | Issue 待建，链接待补 | `2ba9b3e25a4dfb11820d15ac8971bef9661e2298` | E2 整合：引入 [A10_WORK_PLAN.md](A10_WORK_PLAN.md) 四人固定主责与 `.gitattributes`（修复 Windows 检出后产物 SHA-256 不匹配，17 个映射恢复可校验）；三份契约评审初稿按主责归位（陆俊达/陈夏桢/张靖宇署名）；BACKLOG、ADR、GITLAB_WORKFLOW、SUBMISSION、AI_USAGE 同步对齐 | `python devops-e2-deliverables/validate.py`：`9/9 checks passed`；`python devops-e2-deliverables/validate_artifacts.py`：`4/4`，17 个产物映射可解析 | 待 B10 成员评审 |
| 待填写 | 陈夏桢 |  |  |  |  |  |
| 待填写 | 张靖宇 |  |  |  |  |  |
| 待填写 | 苗子轩 |  |  |  |  |  |
| 2026-09-22 | 韩笑 | 对应 E2-05/06/07；远端 Issue 待补 | `761346cfc20be4801b24f5d7639feccfb22b5219` | B10 侧评审 DRAFT、MDFixer/REPAIR 契约与产物 URI/错误码；ADR-0001 B10 侧签字；独立复核校验脚本并记录 Windows 下 SHA-256 换行符不匹配问题 | `python devops-e2-deliverables/validate_artifacts.py`：因 `core.autocrlf=true` 导致 CRLF 与 LF 摘要不一致，从首个产物起报 `SHA-256 mismatch`（非内容错误）；`validate.py` 因本机缺 jsonschema 未运行、无 pwsh。详见 [本机复核记录](../validation/hanxiao-2026-09-22.txt) 与 [B10 走查](reviews/hanxiao-review.md) | 待 A10 成员评审 |
| 2026-09-21 | 吴雨泽 | 首次推送时尚未建 Issue，待补链接 | `c54e26bda6d39953663789a2ca0466b1795a4eb1` | 整理并首次推送 A10-B10 的 E2 接口契约初稿与提交材料 | `.\validate.ps1`：`8/8 checks passed` | 待 A10 成员评审 |
| 待填写 | 茶子奕 |  |  |  |  |  |
| 2026-09-22 | 曾杨洋 | 对应 E2-02/03/04/05/07；远端 Issue 待补 | `23ca0bb61c10cf1e42b40159d9fb7c12894c4078` | 对照已有 E2 接口契约交付包，补齐 DRAFT/增量检测/修复成功响应；补全全量检测声明图和日志；新增 17 个本地演示产物映射、SHA-256 校验、配置不匹配反例、产物校验脚本及接口走查记录 | `python3 devops-e2-deliverables/validate.py`（临时 venv 安装 jsonschema）：9/9；`python3 devops-e2-deliverables/validate_artifacts.py`：4 类成功响应、17 个映射通过；4 个负向回归通过。详见 [本机验证记录](../validation/zengyy-2026-09-22.txt) | 待 B10 成员评审 |

### 曾杨洋：本次贡献说明（2026-09-22）

- 参考本人已有 `lab2/E2_接口契约交付包`，按当前仓库 `0.1.0` 契约重新适配；本次提交不追溯证明旧包的创建时间或历史提交。
- 补充内容与设计判断见 [接口走查](reviews/zengyy-review.md) 和 [产物映射说明](ARTIFACT_MAPPING.md)。
- 本次由 Codex 辅助编辑、验证并提交，使用现有 Git 作者配置 `ZengYY1117 <ZengYY1117@noreply.gitcode.com>`，贡献登记姓名为曾杨洋。
- 上表 SHA 指向实际内容及验证证据提交；本贡献登记通过后续文档提交保留，避免在提交自身内填写尚未生成的 SHA。
- 所有工具输出均为明确标记的演示数据；真实工具运行、跨组评审、远端 Issue/MR、最终 ZIP 复核仍待完成。

### 韩笑：本次贡献说明（2026-09-22）

- 按待办池认领 B 组侧任务：评审 DRAFT 与 MDFixer/REPAIR 契约、产物 URI 与错误码，并对 ADR-0001 完成 B10 侧签字。
- 独立复核校验脚本，发现 Windows 默认 `core.autocrlf=true` 使文本产物检出为 CRLF，与响应中按 LF 计算的 `sha256` 不一致，`validate_artifacts.py` 从首个产物起报 `SHA-256 mismatch`（非内容错误）；详见 [B10 走查](reviews/hanxiao-review.md) 第 4 节。
- 设计判断：演示 `sha256` 应与换行符规范绑定，否则跨平台检出不可复现；建议通过 `.gitattributes`（`* text eol=lf`）或校验脚本规范化换行后计算摘要，待双方协商，本次未改动仓库。
- 本机无 `jsonschema`（pip 受代理限制）且无 `pwsh`，故 `validate.py` 与 `validate.ps1` 未复跑，`validate_artifacts.py` 已运行并定位问题；证据见 [本机复核记录](../validation/hanxiao-2026-09-22.txt)。
- 上表 SHA 为本次文档提交 `761346cfc20be4801b24f5d7639feccfb22b5219`（随本行回填另行提交）；真实工具运行、A10 交叉评审、远端 Issue/MR、最终 ZIP 复核仍待完成。

## 推荐的 Git 工作流

1. 从待办池选择一个未完成任务，在对应 Issue 中留言认领。
2. 分支名包含 Issue 编号和任务，例如 `e2/12-incremental-contract`。
3. 提交说明写清产物，例如 `docs(e2): add incremental baseline contract`。
4. PR 描述附验证命令、结果和一个失败样例。
5. 至少由对方组一名成员评审；评审意见和修改提交都保留。
6. 合并后把 Issue、SHA、PR 和验证结果登记到上表。

## 个人周报模板

```text
姓名：
本周完成：
关联 Issue/PR：
提交 SHA：
我做出的设计判断：
验证命令和结果：
失败或未完成项：
下一步：
```
