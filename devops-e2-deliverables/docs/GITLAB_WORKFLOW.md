# GitLab 协作与个人贡献计划

## 仓库

- 地址：https://git.nju.edu.cn/devops2026/devops2026
- 默认分支：`main`
- 配对组：A10-B10

`main` 保存已评审内容。每位成员使用自己的 Issue、分支和 Merge Request，避免八个人的工作集中在一个提交中。

## 首轮 Issue 与分支

| 成员 | 建议 Issue 标题 | 建议分支 | 主要文件 |
| --- | --- | --- | --- |
| 陆俊达（A1） | `[E2][A1] 评审统一 Job 模型和版本策略` | `e2/a1-job-model` | `schema/task.schema.json`、ADR |
| 陈夏桢（A2） | `[E2][A2] 评审 BuildChecker 全量检测契约` | `e2/a2-full-check` | FULL_CHECK 请求与响应样例 |
| 张靖宇（A3） | `[E2][A3] 评审 EChecker baseline 约束` | `e2/a3-incremental-check` | INCREMENTAL_CHECK 与非法样例 |
| 曾杨洋（A4） | `[E2][A4] 复核契约校验和运行记录` | `e2/a4-contract-tests` | 校验脚本、验证记录 |
| 苗子轩（B1） | `[E2][B1] 评审 DRAFT 输入输出契约` | `e2/b1-draft-contract` | DRAFT 请求和产物说明 |
| 韩笑（B2） | `[E2][B2] 调研首个 C/Make 实验项目` | `e2/b2-project-candidates` | 候选项目与选择标准 |
| 吴雨泽（B3） | `[E2][B3] 评审 MDFixer 修复契约` | `e2/b3-repair-contract` | REPAIR 请求、Patch 与拒绝规则 |
| 茶子奕（B4） | `[E2][B4] 评审产物 URI 和错误码` | `e2/b4-artifact-protocol` | 接口契约、失败响应、ADR |

## 每个人的工作要求

1. 从自己的 Issue 开始，并在描述中写明产物和验收方法。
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

