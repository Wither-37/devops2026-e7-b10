# B10 E13–E14 支持工具

本目录在 E11–E12 实现上增加 E13 报告交接与运行日志密钥扫描，并提供 E14 四角色 Compose 编排入口。

## E13

- `handoff_a_to_b.py`：核验 A 当次结果、目标提交和产物哈希，再生成 B 可消费的 `fixed-md` 报告。
- `pipeline.py` 中的 `load_fixed_report`：请求带 `fixed_report_sha256` 时先核对接收字节；旧请求未带摘要时保持兼容。
- `scan_runtime_logs.py`：扫描指定文本证据，命中值只输出掩码；退出码 0 表示无命中、1 表示命中、2 表示输入缺失或不可读。
- `tests/`：学生可见的交接和报告传输哈希测试。教师隐藏测试不在本目录。

## E14

Compose 通过 `127.0.0.1:18081–18084` 调用 BuildChecker、EChecker、DRAFT、MDFixer。仅 DRAFT 服务挂载 Docker socket。运行前在 Linux Docker 主机设置 `E14_ROOT` 和固定的 `E14_IMAGE`：

```sh
export E14_ROOT="$PWD" E14_IMAGE=course-e11e12:241250085
docker run --rm --network none --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -e PYTHONPATH=/course/labs/e11e12:/course/labs/e8e10:/course/labs/e11e12/vendor:/app \
  -v "$PWD:/course" -w /course "$E14_IMAGE" python3 labs/e11e12/prepare_a10.py
docker compose -f labs/e13e14/compose.yaml -p e14-241250085 up -d --wait
python3 labs/e13e14/orchestrate.py --request data/integration-sample/e12.json --out work/e14-sample-01
python3 labs/e13e14/orchestrate.py --request data/real-request.json --out work/e14-a10-01
python3 labs/e13e14/scan_runtime_logs.py work/e14-sample-01
docker compose -f labs/e13e14/compose.yaml -p e14-241250085 down
```

固定样例通过仅证明工具链可运行。A/B 双向实际项目、C1–C8、教师隐藏测试、Issue/修复 PR 和审查仍需双方输入与原始证据。
