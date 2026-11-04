# E6：B10 DRAFT MVP 记录

## 贡献分工

| 成员 | 贡献 |
| --- | --- |
| 吴雨泽（241250085） | E5 的真实失败复现、失败日志与两份候选 Dockerfile，构成 E6 的输入 |
| 韩笑（241250079） | E6 自动构建与验证实现：`services/draft/draft/autobuild.py`、`draft e6` CLI、`make e6` 目标、`scripts/verify_e6_b_evidence.py`、单元测试与本文档 |

候选校验、两轮构建编排与测试在本人指令下由 AI 助手协助实现，命令输出与代码由本人复核；两次真实构建尚未在云主机执行，状态见文末。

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

预期：命令返回 0；`result.json` 中 `status=SUCCEEDED`，`attempts[0].failure_class=MISSING_MAKE`，`attempts[1].build_exit_code=0`，`verification.output_matches=true`。

## 当前状态

| 项目 | 状态 |
| --- | --- |
| 代码：候选校验、两轮构建、同镜像运行、清理 | 完成 |
| 单元测试 | 33 项本地通过（Windows 11 / Python 3.13.7 / pytest 9.1.1，见 `evidence/local-pytest-20261104.txt`） |
| 真实两轮构建与运行验证 | **待云主机执行**：本机没有 Docker（WSL 内也无），无法产生真实镜像与运行证据 |
| 证据目录 `iter-01`/`iter-02`/`result.json` | 由 `make e6` 生成，尚未提交 |

在云主机上执行后，把 `work/<时间>/e6/` 复制到 `devops-e6-deliverables/b10/evidence/<时间>-e6/`，并用 `scripts/verify_e6_b_evidence.py` 复核，再更新本表。

## 与论文原型的差异

- 不调用模型生成修复：候选来自 E5 已保存的模型回复，本步只做构建与验证。
- 不做多轮迭代与候选重选（D-07 的迭代终止部分留到 E7 的故障场景）。
- 单样例、单候选，不覆盖论文的数据集与统计结论。