# DevOps 课程实验：E2 需求与接口契约

本目录是 A10、B10 配对组在正式复现四篇论文之前的接口基线。E2 阶段只定义交接方式并用样例验证，暂不要求部署 HTTP 服务。

## 四项工具与分工

| 小组 | 工具 | 当前职责 | 主要输出 |
| --- | --- | --- | --- |
| A | BuildChecker | 对固定提交和构建配置做全量依赖检测 | 实际依赖图、声明依赖图、MD/RD 报告 |
| A | EChecker | 基于历史图和新提交做增量检测 | 当前发现、发现变化、更新后的依赖图 |
| B | DRAFT | 生成并迭代可构建环境 | Dockerfile、镜像引用、构建日志、验证结果 |
| B | MDFixer | 根据 MD 报告修复 Makefile | Git Patch、修复报告、构建与重检结果 |

## 当前可提交成果

- `schema/task.schema.json`：统一 Job 模型和四类任务输入约束。
- `examples/valid/`：四类合法创建请求。
- `examples/invalid/`：应被拒绝的任务类型、缺失 baseline 和非 MD 修复请求。
- `examples/responses/`：受理响应、成功结果、系统失败的样例。
- `docs/INTERFACE_CONTRACT.md`：端点、状态、错误码、产物引用和版本约定。
- `docs/ADR-0001-async-job-and-artifact-protocol.md`：选择异步 Job 与产物 URI 的理由及代价。
- `docs/BACKLOG.md`：后续工作、负责人、产物和验收条件。
- `docs/CONTRIBUTIONS.md`：八名成员的独立任务和 Git 证据登记表。
- `AI_USAGE.md`：AI 使用、人工判断和验证记录。
- `validate.ps1`：Windows/PowerShell 下无需额外安装即可验证样例。
- `validate.py`：适合 Linux 或 CI，使用标准 `jsonschema` 包验证样例。
- `validation/`：实际运行环境、命令和校验结果。
- `docs/GITLAB_WORKFLOW.md`：八名成员的 Issue、分支、MR 和评审计划。

## 立即验证

在本目录运行：

```powershell
pwsh -File .\validate.ps1
```

Linux 或 CI 可运行：

```bash
python -m pip install jsonschema
python validate.py
```

预期结果为 4 个合法样例通过、5 个非法样例按预期拒绝，最后显示 `9/9 checks passed`。

## 建议的实验推进顺序

1. **E2 接口基线**：冻结 `0.1.0` 契约，A、B 互换样例并完成评审。
2. **E3 最小复现**：选一个小型 C/Make 项目，固定 C0、C1、C2 三个提交和一个构建配置。
3. **单工具跑通**：DRAFT 先给出可构建环境，BuildChecker 在 C0 生成全量图，EChecker 在 C1/C2 做增量检测，MDFixer 消费一个固定 MD 报告。
4. **服务封装**：把命令行工具封装成四个异步 Job 接口。大文件写入共享产物目录，Job 只保存元数据和 URI。
5. **端到端联调**：按 DRAFT、BuildChecker、EChecker、MDFixer、重新构建与重检的顺序执行；用 `trace_id` 串联一次流程。
6. **扩大实验**：逐步增加项目、提交和构建配置，记录成功率、耗时、准确性及失败类型；只复现已经具备稳定输入的论文环节。
7. **报告与证据**：每个结论关联配置、日志、提交 SHA、产物校验值和负责人提交记录。

## 提交前必做

- 配对组编号为 A10-B10，八名成员姓名已登记；首次合并后继续补充各自的 Issue、提交 SHA 和评审记录。
- 第一批 JSON 中的示例仓库、提交 SHA 和镜像名称仅用于验证接口；E3 确定实验项目后再替换为真实值。
- 每位成员至少有一个独立 Issue、一次可识别提交和一条验证记录。
- A、B 双方各自运行任一校验脚本，在 `CONTRIBUTIONS.md` 中记录命令和结果。
- 合并前由对方小组检查：能否仅凭 URI 读取产物，能否解释 MD 与系统执行失败的区别。

## 2026-09-22 补充验证

四类成功响应和本地演示产物见 `examples/responses/`、`artifact-map.json` 和 [产物映射说明](docs/ARTIFACT_MAPPING.md)。

```bash
python3 validate_artifacts.py
```

预期四类成功响应通过，17 个映射及合法请求/响应中的 URI 均可解析。此脚本不依赖 jsonschema。请求 Schema 校验仍需运行 `validate.py`；本次未运行 PowerShell。演示数据不代表真实工具执行。
