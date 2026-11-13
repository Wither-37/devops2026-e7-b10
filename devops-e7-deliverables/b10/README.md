# E7 B10 DRAFT 验证交付说明

## 身份与范围

- 验证与门禁实现：韩笑 / 241250079
- 输入（E5 复现与候选）：吴雨泽 / 241250085
- 小组/轨道：B10 / B
- 论文方法：DRAFT
- 本次范围：E7 论文 1 验证（服务测试 + 五个真实场景 + 质量门禁）

## 贡献分工

| 成员 | 贡献 |
| --- | --- |
| 吴雨泽（241250085） | E5 的真实失败复现、失败日志与两份候选 Dockerfile，构成 E6/E7 的输入 |
| 韩笑（241250079） | E7 质量门禁实现：`services/draft/draft/gate.py` 判定逻辑、`scripts/run_e7_b_gate.py` 故障注入与执行、`make e7` 目标、`tests/test_gate.py` 8 项自助测试、云主机执行（41 项测试 + 五场景 + 门禁自检）与证据归档、本文档与 `docs/e7/B10_VERIFICATION.md` |

门禁判定、故障注入与自助测试在本人指令下由 AI 助手协助实现，云主机执行由 AI 助手在本人授权下完成，命令输出与证据由本人复核。

## 做了什么

1. `services/draft/draft/gate.py`：门禁判定逻辑，纯函数，可单元测试；
2. `scripts/run_e7_b_gate.py`：逐场景注入受控故障、调用容器内 `draft e6`、校验证据并汇总；
3. `make e7`：一条命令跑完服务测试与五个场景，产出 `gate-result.json` 与 `results.csv`；
4. `services/draft/tests/test_gate.py`：8 项自助测试，验证门禁会拒绝错误结果；
5. `--inject-bad-oracle`：故意让 `success` 判定失败，演示门禁拦截。

## 执行结果

2026-11-13 在课程云主机（Ubuntu 22.04.5 / Docker 29.1.3）执行 `make e7`：

- 容器内服务测试：`41 passed`
- 五个场景全部通过：`success`（SUCCEEDED）、`wrong-output`（正确拒绝）、`invalid-candidate`（构建前拒绝）、`build-failed`（exit 23 后停止）、`runtime-timeout`（TIMED_OUT 且容器已清理）
- `gate-result.json` 的 `passed=true`
- 自检：`--inject-bad-oracle` 退出码 1、`passed=false`

## 运行

```sh
make e7
```

## 证据索引

目录：`evidence/20261113-211219-e7/`

| 路径 | 用途 |
| --- | --- |
| `gate/` | 正式门禁运行：`gate-result.json`、`results.csv`、`image/`、`unit-tests/`、五个场景目录 |
| `gate/runtime-timeout/fault-injection.json` | 超时注入说明（延迟 10 秒、验证预算 1 秒） |
| `gate/runtime-timeout/evidence/cleanup-check/` | 超时容器清理核查（`No such container`） |
| `selftest/` | 故意让 `success` 失败的自检运行，证明门禁会拦截 |
| `SHA256SUMS` | 全部证据的完整性摘要 |

各场景目录内含 `command.json`、`stdout.log`、`stderr.log`、`fixture/`、`candidate.Dockerfile` 与 `evidence/`（`iter-01`、`iter-02`、`result.json` 等）。

详细判定口径与差异见 `docs/e7/B10_VERIFICATION.md`。