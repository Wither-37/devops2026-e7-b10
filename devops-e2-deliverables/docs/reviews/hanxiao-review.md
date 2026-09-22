# B10 侧接口走查与复核记录

日期：2026-09-22。登记成员：韩笑（B10）。本记录覆盖 B 组负责的两个工具（DRAFT、MDFixer）及公共产物 URI/错误码，并独立复核校验脚本；不代表 A10 成员已完成交叉评审。

## 1. DRAFT 契约评审（B 组工具）

- 输入 `draft.request.json` 含 `repository`（url、commit、project_root）、`build`（command、verify_command）、`max_iterations`、`timeout_seconds`，满足 E2-02「A10 能说明如何读取镜像和日志」的前置条件。
- `draft-succeeded.response.json` 输出 `DOCKERFILE`、`BUILD_LOG`、`VERIFY_LOG`，并可选 `IMAGE_REF`（本例 image.json），与契约 §5.1 一致。
- 判定用 `summary.iterations / build_passed / verification_passed` 表达构建与验证是否成功，A 组可据此判断环境是否可构建。

结论：通过。A 组按 `artifact://` URI 即可读取 Dockerfile 与构建/验证日志。

## 2. MDFixer / REPAIR 契约评审（B 组工具）

- Schema `repairInput` 将 `report_type` 固定为 `const: "MISSING"`，`RD` 输入会在 Schema 层被拒绝，满足 E2-05「RD 输入被拒绝，只消费 MD」。
- `repair-succeeded.response.json` 输出 `GIT_PATCH`、`REPAIR_REPORT`、`BUILD_LOG`、`VERIFY_LOG` 及重检 `ERROR_REPORT`，覆盖契约 §5.4 全部必需产物。
- 候选补丁只有在 `build_passed / tests_passed` 为真且重检 `recheck_missing_count == 0` 时才 `accepted: true`；否则需在修复报告记录拒绝原因（契约 §5.4），`validate_artifacts.py` 已实现该断言。

结论：通过。

## 3. 产物 URI 与错误码评审

- 契约约定 `artifact://<pair>/<job>/<filename>` 映射到双方可读共享目录，本地演示映射见 `../artifact-map.json`（17 项）。
- 消费者校验 `producer_job_id`、`commit`、`configuration_id`、必要时 `sha256`；`validate_artifacts.py` 覆盖这四项及「目录逃逸」「产物缺失」两种异常。
- 错误码区分了 `MISSING`/`REDUNDANT` 分析结果（仍为 `SUCCEEDED`）与 `ENV_3002`/`EXEC_4002`/`ANALYSIS_5001` 等执行失败，语义清晰。

结论：通过。

## 4. 独立复核发现的问题（跨平台 SHA-256 不匹配）

在 Windows 11 使用默认 `core.autocrlf = true` 克隆后，文本文件被 checkout 成 CRLF 换行，而四个成功响应里硬编码的 `sha256` 是按 LF 计算的，导致 `validate_artifacts.py` 从第一个产物开始全部报 `SHA-256 mismatch`。

实测（本机 Python 3.13）：

| 文件 | 响应中期望 SHA-256（前 12 位） | Windows 检出实际（前 12 位） |
| --- | --- | --- |
| `job-full-001/actual-graph.json` | `1fe2254d2c58` | `1365c33a2e2c` |
| `job-draft-001/Dockerfile` | `7cb39a273025` | `60c641ae8e50` |
| `job-repair-001/fix.patch` | `66e1d85533d1` | `26b79c969e63` |

建议（供后续协商，本次未改动仓库）：
- 在仓库根目录增加 `.gitattributes`，对演示产物声明 LF（如 `*.json text eol=lf`、`*.log text eol=lf`、`*.patch text eol=lf`）或对纯演示 fixture 标记 `-text`；或
- 校验脚本改为「按规范化换行后再计算摘要」，使校验与平台无关；或
- 在 README/契约中明确声明演示 `sha256` 仅在 LF 检出下成立。

## 5. 本次未完成

- A10 成员交叉评审、真实 HTTP/工具联调、最终 ZIP 打包复核、远端 Issue/MR 未完成。
- 本机无 `jsonschema`（pip 受代理限制无法安装）且无 `pwsh`，故 `validate.py` 与 `validate.ps1` 未在本机复跑；`validate_artifacts.py` 已跑通到校验逻辑，仅因换行符问题失败。
