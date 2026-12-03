# 决策记录

背景与约束：
E10-B 的 `validate()` 在 sandbox 副本中验证候选补丁，5 项检查（patch_applies/build/test/header_change/no_missing）全过才把 Makefile 写回源项目；任何拒绝必须保留源字节并留证据。原实现拒绝时只有 `accepted=False`、分散的 `checks` 和可能为 None 的 `error`：判断"哪项检查导致拒绝"要逐字段比对；异常中断时（如编译失败、坏 Patch）失败的检查根本不出现在 `checks` 中，`checks` 里还混有"没执行"与"执行了且为 False"两种状态。

选择与替代方案：
B 轨道本次的问题是"失败怎样保证原目录不变"，以及三次判定（错误测试拒绝/正常接受/坏 Patch 拒绝）的拒绝原因是否可读。选择在 `validate()` 结果中新增 `failed_checks` 字段：已执行且为 False 的检查名列表（lab.py:118-123）。替代方案：a) 把失败原因拼进 `error` 字符串——与异常信息混淆，机器不可解析；b) 重构 `checks` 为三态结构——破坏与手册断言、既有证据格式的兼容。均被拒绝；`failed_checks` 是纯新增字段，既有字段、断言、回写/回滚逻辑一字不动。

代价与覆盖范围：
接受案例多一个空列表字段（`[]`）；异常中断的检查不出现在 `failed_checks` 中（例：坏 Patch 在 `git apply --check` 即失败，`failed_checks=[]`，原因在 `error` 的 COMMAND_FAILED 信息里）——该语义在代码注释与本报告中写明，避免误读。它不改变判定结果，只改变判定结果的可读性。

验证命令与实际证据：
- 全量单测（含 `StudentE10B` 断言 `failed_checks=['header_change','no_missing']`）：`Ran 9 tests in 2.567s / OK`（`work/unit-tests-20261203-152106.log`）。
- 一键回归：`python3 labs/e8e10/lab.py e10 --track B --out work/verify-e10-B` → `COMPLETED`；三份 `validation.json` 中 `reject-test/accept/reject-patch` 的 `failed_checks` 分别为 `["test"]`、`[]`、`[]`（第三项拒绝原因在 `error`）。
- 手册路线（未修改代码时执行）：`work/e10-B-manual.VNRnLj`，三案例通过，`B_GATE_PASS`。
