# 微服务接口契约 0.1.0

## 1. 范围

本契约用于 DRAFT、BuildChecker、EChecker 和 MDFixer 四个服务之间传递任务元数据、输入、状态、结果和错误。E2 只要求 Schema 与样例一致，不要求服务上线。

配对组编号：`A10-B10`。

## 2. 统一原则

- 所有 JSON 使用 UTF-8，时间使用 UTC ISO 8601，例如 `2026-09-20T14:30:00Z`。
- `repository.commit`、`base_commit` 必须使用完整 Git SHA，不接受分支名代替固定版本。
- 每次平台流程使用一个 `trace_id`；每个工具执行产生独立 `job_id`。
- `POST` 只受理任务并返回 HTTP 202，客户端用 `GET /v1/jobs/{job_id}` 查询状态。
- 日志、依赖图、Patch 等大文件通过 `artifact://` URI 交接，Job JSON 只保存产物元数据。
- 同一个创建请求带相同 `Idempotency-Key` 时，服务端返回同一 `job_id`，避免重复执行。

## 3. 参考端点

| 工作 | 方法与端点 | `job_type` |
| --- | --- | --- |
| 生成构建环境 | `POST /v1/dockerfile-jobs` | `DRAFT` |
| 全量依赖检测 | `POST /v1/full-check-jobs` | `FULL_CHECK` |
| 增量依赖检测 | `POST /v1/incremental-check-jobs` | `INCREMENTAL_CHECK` |
| 修复缺失依赖 | `POST /v1/repair-jobs` | `REPAIR` |
| 查询任务 | `GET /v1/jobs/{job_id}` | 任意 |

创建请求头：

```http
Content-Type: application/json
Idempotency-Key: a10-b10-c0-full-check-01
```

受理响应：

```json
{
  "schema_version": "0.1.0",
  "job_id": "job-full-001",
  "trace_id": "trace-a10-b10-demo01",
  "job_type": "FULL_CHECK",
  "status": "QUEUED"
}
```

## 4. 状态

| 状态 | 含义 | 是否终态 |
| --- | --- | --- |
| `QUEUED` | 服务已接受，等待执行 | 否 |
| `RUNNING` | 后台执行中 | 否 |
| `SUCCEEDED` | 分析或修复流程正常完成，结果可读 | 是 |
| `FAILED` | 环境、执行器或分析器失败 | 是 |
| `TIMED_OUT` | 超过任务时间限制 | 是 |
| `CANCELLED` | 用户或调度器取消 | 是 |

检测到 MD 或 RD 仍然属于 `SUCCEEDED`。发现写入 `ERROR_REPORT` 的 `findings`；只有工具没有正常完成时才写 `job.error`。

## 5. 四类任务输入输出

### 5.1 DRAFT

输入必须包含仓库 URL、完整提交 SHA、构建命令、验证命令、最大迭代次数和超时。

输出产物至少包含：

- `DOCKERFILE`
- `BUILD_LOG`
- `VERIFY_LOG`
- 可选 `IMAGE_REF`

### 5.2 FULL_CHECK

输入必须包含固定仓库提交、`configuration_id`、镜像或等价环境、项目根目录和 clean build 命令。

输出产物至少包含：

- `ACTUAL_GRAPH`
- `DECLARED_GRAPH`
- `ERROR_REPORT`，其中可同时包含 `MISSING` 与 `REDUNDANT`
- `EXECUTION_LOG`

### 5.3 INCREMENTAL_CHECK

输入除仓库与环境外，还必须包含：

- `base_commit`：历史图对应的 C0 完整 SHA。
- `repository.commit`：待检测的 C1 或 C2 完整 SHA。
- `baseline.actual_graph_uri`：历史实际依赖图。
- `baseline.commit`：必须与 `base_commit` 相同。
- `baseline.configuration_id`：必须与当前构建配置相同。

服务在执行前检查提交和配置是否匹配。输出包括当前发现、新增/消除的发现、更新后的实际依赖图。

### 5.4 REPAIR

输入包含当前仓库提交、Makefile、MD 报告 URI、环境、构建命令和验证命令。MDFixer 只消费 `MISSING`，若报告类型为 `REDUNDANT` 则拒绝请求。

输出产物至少包含：

- `GIT_PATCH`
- `REPAIR_REPORT`
- `BUILD_LOG`
- `VERIFY_LOG`
- 重检得到的 `ERROR_REPORT`

候选补丁若构建、测试或重检失败，服务不得把它标为已接受，需在修复报告中记录拒绝原因。

## 6. 产物格式

```json
{
  "artifact_id": "graph-001",
  "type": "ACTUAL_GRAPH",
  "uri": "artifact://a10-b10/job-full-001/actual-graph.json",
  "media_type": "application/json",
  "producer_job_id": "job-full-001",
  "sha256": "64位小写十六进制摘要"
}
```

`artifact://<pair>/<job>/<filename>` 映射到双方都可读的共享目录。本仓库 E2 演示映射见 `../artifact-map.json`，读取和 SHA-256 校验规则见 [ARTIFACT_MAPPING.md](ARTIFACT_MAPPING.md)；真实共享目录待确定；部署后可增加 `GET /v1/artifacts/{artifact_id}`。消费者需校验 `producer_job_id`、提交 SHA、`configuration_id`，必要时校验 `sha256`。

## 7. 发现记录

```json
{
  "type": "MISSING",
  "target": "main.o",
  "dependency": "include/config.h",
  "commit": "1111111111111111111111111111111111111111",
  "configuration_id": "gcc-debug",
  "detector": "BUILDCHECKER",
  "location": {
    "path": "Makefile",
    "line": 42
  },
  "evidence": {
    "actual_edge": true,
    "declared_edge": false
  }
}
```

人工构造的课堂样本把 `detector` 写为 `INSTRUCTOR_ORACLE`，不要伪装成工具输出。

## 8. 错误码

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| `REQ_1001` | 400 | JSON 或 Schema 不合法 |
| `REQ_1002` | 409 | baseline 提交与 `base_commit` 不一致 |
| `REQ_1003` | 409 | baseline 与当前配置不一致 |
| `ART_2001` | 404 | 产物不存在或无权读取 |
| `ART_2002` | 422 | 产物摘要或媒体类型不符 |
| `ENV_3002` | 422 | 镜像或环境构建失败 |
| `EXEC_4002` | 504 | 任务超时 |
| `ANALYSIS_5001` | 500 | 分析器异常退出 |
| `REPAIR_6001` | 422 | 修复输入不是 MD 报告 |
| `VERIFY_7001` | 422 | 候选补丁未通过构建、测试或重检 |

系统错误示例：

```json
{
  "code": "ENV_3002",
  "message": "docker image build failed",
  "retryable": false,
  "details_uri": "artifact://a10-b10/job-draft-001/build.log"
}
```

## 9. 版本策略

- 契约版本遵循 `主版本.次版本.修订版本`。
- 新增可选字段或新产物类型时增加次版本，消费者应忽略未知的可选字段。
- 修正文案或不改变语义的样例时增加修订版本。
- 删除字段、改名、修改既有字段语义或状态含义时增加主版本，并由 A、B 双方共同评审。
- Schema、样例、ADR 与变更记录必须在同一个 PR 中更新。

## 10. E2 验收场景

1. 四个 `examples/valid` 请求全部通过 Schema。
2. 未知 `job_type` 被拒绝。
3. 增量任务缺少 `baseline` 被拒绝。
4. baseline 的 commit 或 `configuration_id` 与当前任务不匹配时被拒绝。
5. 修复任务声明消费 RD 报告时被拒绝。
6. A 能解释 B 的 DRAFT 输出怎样供全量检测读取。
7. B 能解释 A 的 MD 报告怎样供 MDFixer 读取。
8. 双方能说明为什么检测到 MD 时状态仍为 `SUCCEEDED`。
