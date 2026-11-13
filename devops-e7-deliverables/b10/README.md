# E7 B10 DRAFT 验证交付说明

## 身份与范围

- 验证与门禁实现：韩笑 / 241250079
- 输入（E5 复现与候选）：吴雨泽 / 241250085
- 小组/轨道：B10 / B
- 论文方法：DRAFT
- 本次范围：E7 论文 1 验证（服务测试 + 五个真实场景 + 质量门禁）

## 做了什么

1. `services/draft/draft/gate.py`：门禁判定逻辑，纯函数，可单元测试；
2. `scripts/run_e7_b_gate.py`：在宿主机逐场景注入故障、调用容器内 `draft e6`、校验证据并汇总；
3. `make e7`：一条命令跑完服务测试与五个场景，产出 `gate-result.json` 与 `results.csv`；
4. `services/draft/tests/test_gate.py`：自助测试，验证门禁会拒绝错误结果；
5. `--inject-bad-oracle`：故意让 `success` 判定失败，演示门禁拦截。

## 运行

```sh
make e7
```

证据目录：`work/<时间>/e7/`，包含：

| 文件/目录 | 用途 |
| --- | --- |
| `image/` | 服务镜像 inspect 结果 |
| `unit-tests/` | 容器内 pytest 日志与退出码 |
| `success/`、`wrong-output/`、`invalid-candidate/`、`build-failed/`、`runtime-timeout/` | 每个场景的注入输入、命令、日志与工作流证据 |
| `runtime-timeout/fault-injection.json` | 超时注入说明（延迟 10 秒、验证预算 1 秒） |
| `runtime-timeout/evidence/cleanup-check/` | 超时容器清理核查 |
| `gate-result.json` | 总判定与逐场景结果 |
| `results.csv` | 逐场景明细表 |

## 判定标准

服务测试通过 + 五个场景全部 `passed=true`，`make e7` 返回 0。详见 `docs/e7/B10_VERIFICATION.md`。