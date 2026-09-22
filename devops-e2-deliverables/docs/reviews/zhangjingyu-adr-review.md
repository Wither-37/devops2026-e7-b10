# [E2-A10] 接口交接、错误码与 ADR 评审

- 评审人：张靖宇（A10 接口负责人）
- 状态：初稿（按 A10_WORK_PLAN.md 分工准备，定稿以评审确认为准）
- 关联 Issue：待建后补链接
- 评审对象：`INTERFACE_CONTRACT.md` §3/§4/§6/§8、`artifact-map.json`、`docs/ARTIFACT_MAPPING.md`、`docs/ADR-0001-async-job-and-artifact-protocol.md`、`examples/responses/accepted.response.json`、`examples/responses/system-failed.response.json`

## 结论

端点命名、异步状态机、错误码分层与 ADR-0001 的异步决策成立；`ARTIFACT_MAPPING.md` 与 `artifact-map.json` 已把"两组机器如何读取同一产物"从待办变成可执行约定，B10 可按相对路径定位全部 17 个演示产物。

## 发现与建议

1. **`artifact-map.json` 隐含要求双方仓库检出后目录结构一致。** E3 产物一旦出仓库（真实运行日志、大文件），建议按 ADR 预留的 `GET /v1/artifacts/{artifact_id}` 升级，并在 ADR 写明切换条件（如产物体积上限或跨机部署）。
2. **错误码缺扩展规则。** 现有 10 个错误码没有"新增错误码"的流程约束。建议 §8 末尾补一句：新增错误码必须沿用既有前缀分类，并在同一 PR 中更新 Schema、样例与本表（对应 §9 版本策略）。
3. **CANCELLED 与 Idempotency-Key 的关系未定义。** 同键任务被取消后重试，应返回原 `job_id`（终态快照）还是创建新任务？建议明确"进入终态后幂等键返回原结果，需要重新执行必须更换新键"，避免重复执行昂贵任务。
4. **`TIMED_OUT` 状态与 `EXEC_4002`(HTTP 504) 的边界建议写明。** 查询已超时任务时 `GET /v1/jobs/{id}` 应返回 200 + `status=TIMED_OUT`；504 只用于创建请求在网关层超时的场景。两处容易混淆。

## ADR-0001 评审结论

Context/Decision/Alternatives/Consequences 完整，同步等待与响应内嵌两个备选方案被正确排除，代价（任务存储、轮询处理）已如实列出。建议 A10 侧签认；Alternatives 可补充"任务队列/消息中间件"一节说明因课程部署范围不采用，供 B10 评审时讨论。签字日期与关联 MR 待本评审定稿后填写。

## 验证

- `accepted.response.json`：`status=QUEUED`、含服务端生成的 `job_id`，与 ADR-0001 Decision 第 2 条一致。
- `system-failed.response.json`：`output=null`、`error.code=ENV_3002` 且 `details_uri` 指向日志产物，符合契约 §4"系统错误写入 job.error、检测发现写入 ERROR_REPORT"的分离原则。
