# [E2-A10] BuildChecker 全量检测契约评审

- 评审人：陆俊达（A10）
- 状态：初稿（按 A10_WORK_PLAN.md 分工准备，定稿以评审确认为准）
- 关联 Issue：待建后补链接
- 评审对象：`schema/task.schema.json` 的 `fullCheckInput`、`INTERFACE_CONTRACT.md` §5.2/§6/§7、`examples/valid/full-check.request.json`、`examples/responses/full-check-succeeded.response.json`、`examples/artifact-fixtures/job-full-001/`

## 结论

输入约束明确（完整 SHA、`configuration_id`、clean build 命令），四类输出产物（ACTUAL_GRAPH、DECLARED_GRAPH、ERROR_REPORT、EXECUTION_LOG）齐备，响应样例正确演示了"发现 MD 仍为 SUCCEEDED"。

## 发现与建议

1. **ACTUAL_GRAPH / DECLARED_GRAPH 本体没有 JSON 结构定义。** §7 只定义了"发现记录"，图文件内部格式未约定。E3 选定实验项目后必须先冻结图格式（节点 = 编译单元/头文件？边 = include 还是链接依赖？），否则 A、B 两边各写各的，增量检测无法读图。
2. **"实际依赖"的判定口径未写明：直接 include，还是预处理器实际读取的传递闭包？** 两种口径对 RD 的判定结果不同（某 .o 声明了头文件 A，本 .c 未直接 include 但经另一头文件传递包含——按前者是 RD，按后者不是）。建议在契约或 E3 文档明确口径。
3. **`clean_build_command` 建议补充"为什么必须 clean"的说明。** 增量构建会让 ACTUAL_GRAPH 失真（未重建的 .o 不暴露真实依赖），建议契约写明，避免实现时省略 clean。
4. **DECLARED_GRAPH 的来源未约定：** 手写 Makefile 依赖行、`make -pn` 还是编译器 `-MMD` 生成？来源不同，RD 口径不同，建议随图格式一并冻结。

## 验证

- `full-check.request.json` 通过 Schema（`python validate.py` 9/9 之一）。
- `full-check-succeeded.response.json` 在 `missing_count=1` 时仍为 `SUCCEEDED`、`error=null`，符合 ADR-0001 Decision 第 6 条与契约 §4。
