# E2 演示产物映射与校验

本次参考已有 `lab2/E2_接口契约交付包` 的映射、成功响应和修复验证思路，按当前仓库 `0.1.0` 字段重新整理，未直接覆盖原包 `1.0.0` Schema。

所有 `examples/artifact-fixtures/` 内容均为人工构造的接口演示数据。日志中的成功、报告中的 accepted 和镜像引用不是实际工具运行结果；Dockerfile 未构建，Patch 未在真实仓库应用。JSON 标记 `demo: true`，发现来源为 `INSTRUCTOR_ORACLE`。

## 读取方式

`artifact-map.json` 将 URI 精确映射到相对交付包根目录的文件，例如：

```text
artifact://a10-b10/job-full-001/actual-graph.json
→ examples/artifact-fixtures/job-full-001/actual-graph.json
```

消费者使用完整 URI 查表，拒绝未知 URI；解析路径后要求仍在 `examples/artifact-fixtures/` 内。不能直接将外部 URI 拼接成任意本地路径。共享整个交付包即可在另一台机器复现本地解析。真实共享存储和 HTTP 下载端点仍待两组确定。

读取成功响应中的产物时，对文件原始字节计算 SHA-256，与响应 `sha256` 比较；摘要不匹配应拒绝读取。随后核对 producer_job_id、commit、configuration_id；JSON 载荷也需匹配。SHA-256 证明字节一致，不证明来自真实工具运行。修改文件后必须同步更新摘要并重新验证。

## 演示链路

- DRAFT：Dockerfile、构建日志、验证日志和镜像引用。
- FULL_CHECK：C0（40 个 `1`）的实际图、声明图、MD 报告、执行日志。
- INCREMENTAL_CHECK：以 C0 为 baseline，生成 C1（40 个 `2`）的图；消除 `md-config`，新增 `md-version`。
- REPAIR：消费 C1 的 `md-report.json`，给出 Patch、修复报告、构建/验证日志和空的重检报告。
- FAILED 示例的错误日志也有本地映射，不包含成功产物的摘要元数据。

`finding_id` 在这组固定样例中用于关联发现；生产环境的稳定 ID 生成与跨提交匹配规则仍待评审。

## 验证

在仓库根目录运行：

```bash
python3 devops-e2-deliverables/validate_artifacts.py
```

只需 Python 标准库。检查四类成功响应的必需产物、摘要、元数据、报告计数、修复接受条件，以及所有合法请求/响应中的 URI 可解析性。这是样例语义校验，不是完整响应 JSON Schema，也不运行四篇论文工具。
