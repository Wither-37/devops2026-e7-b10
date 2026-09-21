# DevOps Build Dependency Replication

- 配对组：A10、B10
- GitLab：https://git.nju.edu.cn/devops2026/devops2026
- 当前阶段：E2 需求与接口契约初稿

当前成果位于 [`devops-e2-deliverables/`](devops-e2-deliverables/README.md)，包括统一任务 Schema、四类任务样例、接口契约、ADR、Backlog、八人贡献记录和验证脚本。

E2 提交范围、完成情况和提交前检查见 [`SUBMISSION.md`](SUBMISSION.md)。

`examples/` 中的仓库 URL、提交 SHA 和镜像名称目前只用于契约测试。E3 确定第一个 C/Make 实验项目后，再用真实仓库与 C0/C1/C2 替换。

在 PowerShell 中验证当前契约：

```powershell
cd devops-e2-deliverables
.\validate.ps1
```
