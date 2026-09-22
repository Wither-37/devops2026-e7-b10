# GitLab 协作与个人贡献计划

## 仓库

- 地址：https://git.nju.edu.cn/devops2026/devops2026
- 默认分支：`main`
- 配对组：A10-B10

`main` 保存已评审内容。A10 四人按 [A10_WORK_PLAN.md](A10_WORK_PLAN.md) 的固定主责创建 Issue，通过个人分支和 Merge Request 留下实际贡献。B10 的个人任务由 B10 自行安排。

## 待办池

| 建议 Issue 标题 | 主要产物 | 验收方式 | 状态 |
| --- | --- | --- | --- |
| `[E2-A10] 统一 Job 模型和 BuildChecker 全量契约` | `schema/task.schema.json`、FULL_CHECK 请求/响应 | Schema 可校验；输出含图、MD/RD 和日志 | 陆俊达 |
| `[E2-A10] EChecker baseline 与增量输出` | INCREMENTAL_CHECK 与非法样例 | 缺失或不匹配 baseline 被拒绝 | 陈夏桢 |
| `[E2-A10] 接口交接、错误码与 ADR` | 接口契约、产物映射、ADR | B10 可读取 MD；双方完成 ADR 评审 | 张靖宇 |
| `[E2-A10] 契约验证与提交整合` | 校验脚本、运行记录、AI_USAGE、提交清单 | 9/9 请求校验和产物校验通过 | 曾杨洋 |
| `[E2] 评审 DRAFT 输入输出契约` | DRAFT 请求和产物说明 | 构建与验证成功判据明确 | 待认领 |
| `[E2] 调研首个 C/Make 实验项目` | 候选项目与选择标准 | 至少比较两个可构建项目 | 初稿完成（`experiment/candidates.md`，组内确认待做） |
| `[E2] 评审 MDFixer 修复契约` | REPAIR 请求、Patch 与拒绝规则 | 只消费 MD，失败候选不接受 | 待认领 |
| `[E2] 评审产物 URI 和错误码` | 接口契约、失败响应、ADR | 双方能定位和读取产物 | 待认领 |

进展（2026-09-22）：E2-07 已在 Windows 独立复核（`validation/lujunda-2026-09-22.txt`），`validate.py` 9/9、`validate_artifacts.py` 4/4 且 17 个产物映射可解析；三份契约评审初稿按 A10_WORK_PLAN 归位至 `docs/reviews/`。

## A10 每个人的工作要求

1. 从待办池认领 Issue，把自己设为 Assignee，并在描述中写明产物和验收方法。
2. 从最新 `main` 创建个人分支。
3. 至少完成一次有意义的文件修改，不用为了产生提交而修改无关空格。
4. 运行 `validate.ps1`，把结果写入 MR 描述。
5. 由另一组至少一名成员评审 MR。
6. 合并后将 Issue、提交 SHA、MR 和验证结果登记到 `CONTRIBUTIONS.md`。

## 提交说明示例

```text
docs(e2): clarify DRAFT build verification
test(e2): add invalid incremental baseline case
docs(e2): record A10-B10 artifact URI decision
```

## MR 描述模板

```text
关联 Issue：
修改内容：
设计判断：
验证命令：
验证结果：
未完成项：
希望评审人重点检查：
```
