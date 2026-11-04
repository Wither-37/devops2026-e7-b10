# E6 B10 DRAFT MVP 交付说明

## 身份与范围

- 自动构建与验证实现：韩笑 / 241250079
- 输入（E5 复现与候选）：吴雨泽 / 241250085
- 小组/轨道：B10 / B
- 论文方法：DRAFT
- 本次范围：E6 论文 1 MVP（候选校验、两轮构建、同镜像运行验证）

## 做了什么

`services/draft/draft/autobuild.py` 实现 B 组 E6 的最小闭环：

1. 第一次构建 E3/E4 的 `fixtures/draft/Dockerfile.broken`，要求真实失败且归类为 `MISSING_MAKE`；
2. 校验候选 Dockerfile 只新增 `RUN`、FROM 仍按 digest 固定、`WORKDIR`/`COPY`/`RUN make`/`CMD` 未变；
3. 第二次构建候选并取镜像 ID；
4. 用同一镜像 ID 在 `--network none` 下运行，校验退出码 0 与输出 `hello E3`；
5. 保存两轮日志、镜像 inspect、运行输出、清理记录和 `result.json`。

配套：`draft e6` CLI、`make e6` 目标、`scripts/verify_e6_b_evidence.py` 证据校验脚本、单元测试。

## 运行

```sh
make e6
make e6 CANDIDATE=devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-02.Dockerfile
```

## 证据索引（生成后填写）

| 文件 | 用途 |
| --- | --- |
| `iter-01/build-stdout.log`、`iter-01/build-stderr.log` | 第一次构建原始日志（预期 make 缺失） |
| `iter-01/Dockerfile` | 第一次构建的固定输入 |
| `iter-02/Dockerfile` | 候选 Dockerfile |
| `iter-02/build-stdout.log`、`iter-02/build-stderr.log` | 候选构建日志 |
| `iter-02/image-inspect.json` | 镜像 inspect 原始输出 |
| `verify.log`、`verify-stderr.log` | 同镜像运行输出与错误 |
| `result.json` | 两轮退出码、失败分类、镜像 ID、验证结论、`trace_id` |
| `verify-container-id.txt`、`cleanup.log` | 容器清理记录 |

## 状态

- 代码与单元测试完成（本地 33 项通过）。
- 真实构建与运行验证待云主机执行：本机无 Docker，`result.json` 与镜像证据尚未生成。
- 详细方法与差异见 `docs/e6/B10_MVP.md`。