# GitLab 协作与个人贡献计划

## 仓库

- 地址：https://git.nju.edu.cn/devops2026/devops2026
- 默认分支：`main`
- 配对组：A10-B10

`main` 保存已评审内容。工作采用待办池模式，成员按时间和兴趣认领 Issue，通过个人分支和 Merge Request 留下实际贡献。

## 待办池

| 建议 Issue 标题 | 主要产物 | 验收方式 | 状态 |
| --- | --- | --- | --- |
| `[E2] 评审统一 Job 模型和版本策略` | `schema/task.schema.json`、ADR | Schema 可校验，版本变化规则明确 | 待认领 |
| `[E2] 评审 BuildChecker 全量检测契约` | FULL_CHECK 请求与响应样例 | 输出包含图、MD/RD 和日志引用 | 已认领：陈夏桢（`docs/reviews/chenxiazhen-review.md`） |
| `[E2] 评审 EChecker baseline 约束` | INCREMENTAL_CHECK 与非法样例 | 缺失或不匹配 baseline 被拒绝 | 已认领：张靖宇（`docs/reviews/zhangjingyu-review.md`） |
| `[E2] 复核契约校验和运行记录` | 校验脚本、验证记录 | 独立运行并记录结果 | 已完成（陆俊达，`validation/lujunda-2026-09-22.txt`） |
| `[E2] 评审 DRAFT 输入输出契约` | DRAFT 请求和产物说明 | 构建与验证成功判据明确 | 待认领 |
| `[E2] 调研首个 C/Make 实验项目` | 候选项目与选择标准 | 至少比较两个可构建项目 | 初稿完成（`experiment/candidates.md`，组内确认待做） |
| `[E2] 评审 MDFixer 修复契约` | REPAIR 请求、Patch 与拒绝规则 | 只消费 MD，失败候选不接受 | 待认领 |
| `[E2] 评审产物 URI 和错误码` | 接口契约、失败响应、ADR | 双方能定位和读取产物 | 待认领 |

## 每个人的工作要求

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
