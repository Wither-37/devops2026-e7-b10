# A10 四人工作分配

本分工按 E2 课件中 A 组职责制定。A10 负责 BuildChecker 全量依赖检测和 EChecker 跨提交增量检测，同时要与 B10 明确 DRAFT 环境输入和 MDFixer 所需 MD 报告。分工中的“负责人”对交付物完整性负责，不表示只能由一人讨论或评审。

## 分工总表

| 成员 | 主责 | 需要完成的文件 | 验收方法 | 推荐 Issue / 分支 |
| --- | --- | --- | --- | --- |
| 陆俊达 | 统一 Job 模型与 BuildChecker 全量检测契约 | `schema/task.schema.json`；FULL_CHECK 请求和成功响应 | 全量请求通过 Schema；输出含实际图、声明图、MD/RD 报告和执行日志；能解释 MD/RD 为何仍是 `SUCCEEDED` | `[E2-A10] BuildChecker 全量检测契约` / `e2/a10-buildchecker-contract` |
| 陈夏桢 | EChecker 增量检测契约与基线约束 | INCREMENTAL_CHECK 请求、成功响应和三份非法样例 | 合法样例通过；缺 baseline、commit 不匹配、configuration 不匹配均被拒绝；输出含新增/消除发现和更新图 | `[E2-A10] EChecker baseline 与增量输出` / `e2/a10-echecker-contract` |
| 张靖宇 | A/B 交接协议、状态错误码与 ADR | `INTERFACE_CONTRACT.md`、ADR、`artifact-map.json`、`ARTIFACT_MAPPING.md` | B10 能按 URI 读取 A10 的 MD 报告；能区分系统失败和检测发现；A/B 双方留下 ADR 评审结论 | `[E2-A10] 接口交接与 ADR` / `e2/a10-interface-adr` |
| 曾杨洋 | 样例集成、自动校验、AI 使用和提交材料 | 三个校验脚本、`validation/`、`AI_USAGE.md`、`SUBMISSION.md`、贡献表 | 请求校验 9/9；四类成功响应和全部 artifact 映射通过；记录真实命令、结果和提交 SHA | `[E2-A10] 契约验证与提交整合` / `e2/a10-validation-submission` |

## 依赖关系

1. 陆俊达先确认公共 Job 字段和 FULL_CHECK 输出，陈夏桢在同一字段语义上定义 INCREMENTAL_CHECK。
2. 张靖宇根据两类检测输出冻结 URI、状态和错误码，并把未决项写入 ADR。
3. 曾杨洋在前三项稳定后运行全套验证，汇总提交清单和证据；失败时把问题退回对应负责人修正。
4. 至少由另一名 A10 成员交叉评审；涉及 B10 消费方式的内容再由一名 B10 成员确认。

## 每人完成标准

每名成员完成任务时必须同时留下：一个 GitLab Issue、一个个人分支、至少一个有意义的提交、一个 Merge Request、验证命令及结果、至少一名评审人。只在文档里写姓名不算个人贡献证据。

## 课堂交换脚本

- 第一轮：张靖宇向 B10 说明 A10 需要的镜像、构建命令、完整 commit 和 `configuration_id`；B10 返回 DRAFT 产物样例。
- 第二轮：陆俊达向 B10 提供 FULL_CHECK 的 MD 发现样例；B10 说明 MDFixer 怎样读取并验证该报告。
- 第三轮：陈夏桢提供缺 baseline 或配置不匹配的失败输入；双方确认 HTTP 状态和错误码。
- 会后：曾杨洋运行校验并保存输出，四人分别把 Issue、SHA、MR 和评审记录补入 `CONTRIBUTIONS.md`。
