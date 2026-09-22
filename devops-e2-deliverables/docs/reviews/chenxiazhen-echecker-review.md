# [E2-A10] EChecker baseline 与增量输出评审

- 评审人：陈夏桢（A10）
- 状态：初稿（按 A10_WORK_PLAN.md 分工准备，定稿以评审确认为准）
- 关联 Issue：待建后补链接
- 评审对象：`schema/task.schema.json` 的 `incrementalCheckInput`、`INTERFACE_CONTRACT.md` §5.3 与 §8、`examples/valid/incremental-check.request.json`、`examples/invalid/` 三个增量样例、两个校验脚本的语义检查函数

## 结论

总体成立，可作为 E2 基线。基线三要素（`actual_graph_uri`、`commit`、`configuration_id`）齐备，缺失、提交不匹配、配置不匹配三类非法输入均有对应样例且被拒绝。

## 发现与建议

1. **baseline 一致性是"脚本级语义校验"，不是 Schema 强制。** JSON Schema 无法表达跨字段相等（`baseline.commit == base_commit`、`baseline.configuration_id == environment.configuration_id`），目前由 `validate.ps1` 的 `Test-Semantics` 和 `validate.py` 的 `semantic_errors` 双实现。若服务端实现只按 Schema 校验，会漏掉 `REQ_1002`/`REQ_1003`。建议在契约 §5.3 增加"服务端必查清单"，把两条相等性检查与错误码一一对应写明。
2. **基线图完整性校验建议从"必要时"改为"必须"。** 契约 §6 说消费者"必要时校验 sha256"；对增量检测而言，基线图是全部推理的起点，被篡改或损坏的基线图应直接以 `ART_2002` 拒绝，而不是带病检测。
3. **BACKLOG 未决问题"EChecker 输出新增/消除发现的唯一标识规则"建议在 E3 前冻结。** 它直接决定增量输出是否可比。建议以 `type + target + dependency + configuration_id` 作为身份键，`location` 变化不视为新发现。
4. **`image_ref` 与 baseline 之间无一致性约束。** 基线图产生于某个镜像环境，当前仅校验 `configuration_id` 字符串相同；不同镜像同名配置的场景在 E3 引入多配置实验前需要补充约定。

## 验证

`python devops-e2-deliverables/validate.py` → `9/9 checks passed`；其中三个增量非法样例（缺失 baseline、commit 不匹配、configuration_id 不匹配）均按预期拒绝。
