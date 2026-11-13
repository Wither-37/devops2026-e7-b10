# E7：B10 DRAFT 验证记录

## 贡献分工

| 成员 | 贡献 |
| --- | --- |
| 吴雨泽（241250085） | E5 复现、候选 Dockerfile，构成 E6/E7 的输入 |
| 韩笑（241250079） | E7 质量门禁实现：`services/draft/draft/gate.py`、`scripts/run_e7_b_gate.py`、`make e7`、`tests/test_gate.py` 自助测试、云主机执行与本文档 |

门禁判定、故障注入与自助测试在本人指令下由 AI 助手协助实现，云主机执行由 AI 助手在本人授权下完成，命令输出与证据由本人复核。

## 验证设计

`make e7` 在 Ubuntu 宿主机上执行，逐场景完成三件事：注入受控故障 → 容器内调用 `python3 -m draft e6` → 按 `draft.gate.evaluate` 判定并留证。

| 场景 | 注入方式 | 期望 |
| --- | --- | --- |
| `success` | 无注入 | 两轮构建正常，同镜像运行 exit 0，输出 `hello E3` |
| `wrong-output` | 期望输出改为 `intentionally wrong output` | 构建成功但输出不匹配 → `FAILED`，门禁判 PASS（正确拒绝） |
| `invalid-candidate` | CMD 改为 `echo hello E3` | 在构建前被候选校验拒绝，不得创建构建目录 |
| `build-failed` | 在 `RUN make` 前插入 `RUN exit 23` | 第二轮构建失败，停止运行验证，日志含 `exit code: 23` |
| `runtime-timeout` | 基线与候选 CMD 同步改为 `sleep 10; exec ./hello`，验证预算 1 秒 | 返回 `TIMED_OUT`，且超时容器已被清理 |

每个场景的证据由 `run_e7_b_gate.py` 归档：`command.json`、`stdout.log`、`stderr.log`、`fixture/`、`candidate.Dockerfile`、`evidence/`（含 `iter-01`、`iter-02`、`result.json`），`runtime-timeout` 另有 `fault-injection.json` 与 `cleanup-check/`。

## 自助测试（C04）

`services/draft/tests/test_gate.py` 针对门禁判定本身写单元测试：成功场景的输出与镜像一致性、`wrong-output` 必须被拒绝、`invalid-candidate` 必须在构建前拒绝、`build-failed` 必须停止验证、`runtime-timeout` 必须为终态、缺 `trace_id` 必须拒绝。它验证的是"门禁不会放过错误结果"，而不是再测一遍构建。

另提供 `--inject-bad-oracle`：故意让 `success` 场景判定失败，用于演示门禁自身能拦截（退出码 1）。

## 运行

```sh
make e7
# 只跑部分场景
python3 scripts/run_e7_b_gate.py --image e4-draft:241250079 --candidate devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-01.Dockerfile --out work/e7-manual --case success --case runtime-timeout
# 演示门禁拦截
python3 scripts/run_e7_b_gate.py --image e4-draft:241250079 --candidate <候选> --out work/e7-selftest --case success --inject-bad-oracle
```

## 判定口径

- 服务单元测试必须全部通过；
- 五个场景全部 `passed=true`；
- 每个失败场景的错误必须是"预期失败"而非环境故障：`build-failed` 要求日志出现注入的 `exit code: 23`，`runtime-timeout` 要求 `TIMED_OUT` 且容器 inspect 报 `No such container`；
- `gate-result.json` 的 `passed` 为总判定，`results.csv` 为逐场景明细。

## 与论文原型的差异

- 使用单个课程样例与 E5 保存的候选，不覆盖论文数据集与统计结论；
- 故障注入是课程自定的受控变异，不是新的模型回复；
- 不验证跨提交增量检测（A 组 EChecker 职责）。