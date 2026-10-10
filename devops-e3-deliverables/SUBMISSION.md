# E3 A10 本地交付总览

日期：2026-10-10。成员：曾杨洋、陆俊达、陈夏桢、张靖宇。分工见 `docs/A10_WORK_PLAN.md`。

## A 组课程清单与证据

| 课件要求 | 本包产物 | 当前状态 |
| --- | --- | --- |
| MD/RD 项目与人工判断依据 | fixtures/md-rd、oracle.json、BASELINE_SPEC.md | 已准备，macOS/Linux 实际行为验证通过 |
| 正确的 C0 及构建配置 | snapshots/C0、baseline.bundle、experiment/commits.md | 原 SHA 可恢复，clean=10 |
| 新增 include 的 C1 | snapshots/C1、人工历史图/变化 | 原 SHA 可恢复，新增 feature.h MD，clean=12 |
| 只改编译命令的 C2 | snapshots/C2、compile-commands.json | 仅 Makefile 差异，增量=12、clean=19 |
| 真实 SHA、预期报告、命令和日志 | evidence、expected-graphs.json、expected-changes.json | 已保存，人工答案与实际观察分开 |
| 环境/README/可复现命令 | README、Dockerfile.lab、environment、镜像 ID | 已记录并实测 |
| Linux 原始跟踪 | Linux trace.log.*、config-h-access.txt、make -pn 输出 | 已采集并保存 |
| 失败与未完成项 | 历史 docker-check.json、REVIEW_CHECKLIST.md | 失败检查保留；成员亲自复核尚未完成 |
| 个人贡献 | docs/CONTRIBUTIONS.md、AI_USAGE.md | 本地工作如实登记；不冒充其他成员证据 |

## 实际验收

macOS 基线 18/18；Linux 基线 18/18；原 SHA 在 macOS、Linux 恢复复跑各 6/6；strace 成功采集。交付校验与 ZIP 重跑记录位于 `validation/`。

## 交付范围与待补项

- 本包完成 E3 A 组测试基线的代码、人工预期和实际运行证据，不等于完成 BuildChecker/EChecker 服务。
- 采用课件允许的小型人工样本，不声称已验证 hiredis、完成论文复现或跨组真实数据联调。
- 四位成员仍需按分工亲自复跑、检查并填写评审记录。不能把建议负责人或由 Codex 生成的文件当成本人已提交的贡献。
- 所有内容保留于本地 zengyy 分支；本次没有远端 Issue/MR/推送，交付仓库新增文件尚未 Git 提交。
- Dockerfile 可重新构建，但上游镜像和软件包可能变化；正式比较锁定本次镜像 ID 与工具环境，不跨环境比较性能。
