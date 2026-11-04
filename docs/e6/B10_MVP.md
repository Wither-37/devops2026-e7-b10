# E6：B10 DRAFT MVP 记录

## 贡献分工

| 成员 | 贡献 |
| --- | --- |
| 吴雨泽（241250085） | E5 的真实失败复现、失败日志与两份候选 Dockerfile，构成 E6 的输入 |
| 韩笑（241250079） | E6 自动构建与验证实现：`services/draft/draft/autobuild.py`、`draft e6` CLI、`make e6` 目标、`scripts/verify_e6_b_evidence.py`、单元测试、云主机执行与本文档 |

候选校验、两轮构建编排与测试在本人指令下由 AI 助手协助实现，云主机执行由 AI 助手在本人授权下完成，命令输出与证据由本人复核。

## 方法与判定口径

1. 第一次构建 `fixtures/draft/Dockerfile.broken`：必须非 0 退出，且失败类别为 `MISSING_MAKE`（日志出现 `/bin/sh: ... make: not found`）。镜像源、网络、DNS 失败归为 `INFRASTRUCTURE`，不计为复现。
2. 候选校验（`prepare_candidate`）：FROM 必须按 digest 固定；镜像仓库与 tag 不变；原 digest 不变；只允许新增 `RUN`；`WORKDIR`、`COPY`、`RUN make`、`CMD` 的顺序与内容不变。任一条不满足即拒绝，不进入构建。
3. 第二次构建候选；成功后 `docker image inspect` 取镜像 ID。
4. 用同一镜像 ID 运行：`--network none --cpus 1 --memory 128m --pids-limit 64`，校验退出码为 0 且 stdout 为 `hello E3`。
5. 证据落盘：`iter-01`、`iter-02` 的构建日志、`image-inspect.json`、`verify.log`、`result.json`（含 `trace_id`、候选哈希、输入哈希、两轮退出码、验证结果、耗时）。

## 运行命令

```sh
make e6
# 换候选（例如 E5 的备选）
make e6 CANDIDATE=devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-02.Dockerfile
```

`make e6` 末尾自动执行 `python3 scripts/verify_e6_b_evidence.py --run-dir <证据目录>`，要求输出 `passed=true`。

## 执行结果（2026-11-04）

- 主机：课程云主机，Ubuntu 22.04.5 LTS / x86_64 / Docker 29.1.3 / Docker Compose 2.40.3
- 仓库：`/root/241250079/e6run`，分支 `e6-b10-draft-autobuild`，提交 `3823036`
- 命令：`make e6`
- run 目录：`work/20261104-232948/e6`
- 第一轮：`docker build` 退出码 1，`failure_class=MISSING_MAKE`（`/bin/sh: 1: make: not found`）
- 第二轮：构建退出码 0，镜像 ID `sha256:ec0abd284d3a32406d1c7c070896b3b1a11775558150b7254bfd192c730f3942`
- 运行验证：同一镜像 ID，`--network none`，退出码 0，stdout `hello E3`，`output_matches=true`
- 独立校验：`scripts/verify_e6_b_evidence.py` → `passed: true`，`trace_id=e6-b-d05559136ee14b1bb5cf6790844b1f0b`
- 耗时：79800 ms
- 清理：容器随 `--rm` 移除，`cleanup-stderr.log` 记录 `No such container`；`verify-container-id.txt` 保留容器 ID 作为清理证据

证据归档：`devops-e6-deliverables/b10/evidence/20261104-232948-e6/`（含 `result.json`、两轮日志、镜像 inspect、运行输出与 `e6-verify.json`）。

## 当前状态

| 项目 | 状态 |
| --- | --- |
| 代码：候选校验、两轮构建、同镜像运行、清理 | 完成 |
| 单元测试 | 33 项通过（本地 Windows 11 / Python 3.13.7 / pytest 9.1.1，见 `evidence/local-pytest-20261104.txt`） |
| 真实两轮构建与运行验证 | 完成（2026-11-04，云主机，run `20261104-232948`） |
| 证据目录 | `devops-e6-deliverables/b10/evidence/20261104-232948-e6/`，含 `e6-verify.json` |

## 与论文原型的差异

- 不调用模型生成修复：候选来自 E5 已保存的模型回复，本步只做构建与验证。
- 不做多轮迭代与候选重选（D-07 的迭代终止部分留到 E7 的故障场景）。
- 单样例、单候选，不覆盖论文的数据集与统计结论。