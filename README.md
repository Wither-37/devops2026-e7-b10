# DevOps Build Dependency Replication

- 配对组：A10、B10
- GitLab：https://git.nju.edu.cn/devops2026/devops2026
- 当前阶段：E2 需求与接口契约初稿

当前成果位于 [`devops-e2-deliverables/`](devops-e2-deliverables/README.md)，包括统一任务 Schema、四类任务样例、接口契约、ADR、Backlog、A10 四人分工与贡献记录和验证脚本。

E2 提交范围、完成情况和提交前检查见 [`SUBMISSION.md`](SUBMISSION.md)。

E3 的 A10 本地基线与四人分工见 [`devops-e3-deliverables/`](devops-e3-deliverables/README.md)：MD/RD、C0/C1/C2 行为已在 macOS 和 Linux 验证，Linux 原始跟踪已保存；不是检测器实现或跨组联调结果。

A10 四人的固定主责、依赖顺序与完成标准见 [`devops-e2-deliverables/docs/A10_WORK_PLAN.md`](devops-e2-deliverables/docs/A10_WORK_PLAN.md)。

`examples/` 中的仓库 URL、提交 SHA 和镜像名称目前只用于契约测试。E3 确定第一个 C/Make 实验项目后，再用真实仓库与 C0/C1/C2 替换。

在 PowerShell 7（`pwsh`）中验证当前契约：

```powershell
cd devops-e2-deliverables
.\validate.ps1
```

Windows 自带的 PowerShell 5.1 没有 `Test-Json`，此时改用 Python（需安装 `jsonschema`）：

```powershell
cd devops-e2-deliverables
python validate.py
python validate_artifacts.py
```
