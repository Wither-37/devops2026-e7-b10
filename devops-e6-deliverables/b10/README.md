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

## 执行结果

2026-11-04 在课程云主机（Ubuntu 22.04.5 / Docker 29.1.3）执行 `make e6`：

- 第一轮构建：退出码 1，`MISSING_MAKE`（`make: not found`）
- 第二轮构建：退出码 0，镜像 `sha256:ec0abd284d3a32406d1c7c070896b3b1a11775558150b7254bfd192c730f3942`
- 运行验证：同一镜像 ID、`--network none`、退出码 0、输出 `hello E3`
- 校验脚本：`passed: true`，`trace_id=e6-b-d05559136ee14b1bb5cf6790844b1f0b`

## 运行

```sh
make e6
make e6 CANDIDATE=devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-02.Dockerfile
```

## 证据索引

目录：`evidence/20261104-232948-e6/`

| 文件 | 用途 |
| --- | --- |
| `iter-01/build-stderr.log` | 第一次构建原始日志（`/bin/sh: 1: make: not found`，exit 127） |
| `iter-01/Dockerfile` | 第一次构建的固定输入 |
| `iter-02/Dockerfile` | 选定的候选 Dockerfile（`candidate-01`） |
| `iter-02/build-stderr.log` | 候选构建日志（安装 make/gcc/libc6-dev） |
| `iter-02/image-inspect.json` | 镜像 inspect 原始输出 |
| `verify.log`、`verify-stderr.log` | 同镜像运行输出（`hello E3`）与错误 |
| `result.json` | 两轮退出码、失败分类、镜像 ID、验证结论、`trace_id`、耗时 |
| `verify-container-id.txt`、`cleanup-stderr.log` | 容器 ID 与清理记录（`--rm` 已移除，`docker rm` 报 `No such container`） |
| `e6-verify.json` | 宿主侧证据校验结果（`passed: true`） |
| `SHA256SUMS` | 上述证据的完整性摘要 |

详细方法与差异见 `docs/e6/B10_MVP.md`。