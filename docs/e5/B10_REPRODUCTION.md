# E5：B10 DRAFT 复现记录

## 贡献信息

- 姓名：吴雨泽
- 学号：241250085
- 小组/轨道：B10 / B
- 方法：ICSE DRAFT
- 上游分支：`e4/b10-reproducible-environment-20261020`

## 复现目标

使用 E3 的课程样例和 E4 的固定构建环境，对未安装 GNU Make 的 Dockerfile 执行真实构建。验收条件是：

1. 构建在 `RUN make` 处失败。
2. 完整日志中包含 `make: not found`。
3. `build_exit_code` 为非 0 且非超时码 124。
4. 从真实日志生成错误驱动和上下文驱动两份提示词。
5. 保存两次模型的原始回复和来源记录。

## 执行命令

```sh
make e5
```

`make e5` 将服务镜像重新构建后执行 `python3 -m draft e5`。预期的 Dockerfile 构建失败被视为复现成功，因此最外层命令退出码为 0。

## 与论文原型的差异

- 本次使用单个课程编写的 C/Make 微型样例，用于复现 DRAFT 的“构建失败—错误反馈—候选生成”流程，不等同于重跑论文的全部项目数据集。
- 提示词是课程适配版，保留了实际失败 Dockerfile 和构建日志，不声称为论文原始提示模板。
- E5 记录两份候选的产生过程；自动构建、程序输出验证和迭代终止在 E6 完成。

## 执行结果

- 执行日期：2026-11-03
- 环境：Ubuntu 22.04.5 LTS / x86_64 / Docker 29.1.3
- 实现提交：`943b62f`
- DRAFT 服务镜像 ID：`sha256:aed6e93818d4cfa3ad8ae1d754059478093f2eda0e98ff38b233db449c763309a`
- 服务器原始路径：`/root/241250085/e5-draft/work/20261103-133150/e5`
- 仓库证据路径：`devops-e5-deliverables/b10/evidence/20261103-133150`
- Docker 构建退出码：`1`
- 根因：`/bin/sh: 1: make: not found`
- 复现判定：`passed: true`

## 两份候选的复现记录

将两份实际生成的提示分别交给 OpenAI Codex（GPT-5-based），日期为 2026-11-03，未使用 API 批量调用。错误驱动回复显式安装 `make gcc libc6-dev`；加入 README 的上下文驱动回复安装 `build-essential`。原始回复、提示摘要和“无人工修改”记录位于 `devops-e5-deliverables/b10/model-responses/`。

E5 只保存候选生成记录，未宣称候选已通过构建和程序验证。这两项属于 E6。
