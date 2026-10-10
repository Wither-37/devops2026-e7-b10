# E3 A10 四人任务分工

日期：2026-10-10。成员：曾杨洋、陆俊达、陈夏桢、张靖宇。

本分工根据《E3 并行测试基线》的 A 组清单安排，并衔接 E2 的既有主责。所有实现先集中在本地 `zengyy` 分支准备；这里的负责人是后续核对、解释和维护该产物的人，不表示已经由该成员本人完成。本轮由 Codex 辅助准备组级产物，各成员须独立复跑并留下自己的真实证据。

## 分工与验收

| 成员 | 本次主责 | 对应文件/产物 | 本人复核时应能解释/证明 |
| --- | --- | --- | --- |
| 陆俊达 | MD/RD 故障项目及人工答案 | `fixtures/md-rd/`、`fixtures/oracle.json`、`docs/BASELINE_SPEC.md` | config.h 为什么是 MD；unused.h 为什么是 RD；增量旧值与多余编译分别有什么证据 |
| 陈夏桢 | C0/C1/C2 版本与历史图预期 | `fixtures/commits/`、`experiment/commits.md`、`fixtures/expected-graphs.json`、`fixtures/expected-changes.json` | 三个真实 SHA 可检出；C1 新增 include，C2 仅改编译命令；C2 的 MD 未消除，命令变化应单独记录 |
| 张靖宇 | Linux 环境、原始跟踪及交接范围 | `Dockerfile.lab`、`scripts/capture_linux_trace.py`、Linux evidence、`docs/HANDOFF.md` | 区分 make 与编译器进程；确认 config.h 实际读取；环境、路径范围和人工标签可被他人理解 |
| 曾杨洋 | 自动验证、打包与证据整合 | 运行脚本、验证脚本、README、`SUBMISSION.md`、贡献记录和 AI 记录 | 一键运行、报告与摘要一致；失败可定位；提交包可解压重跑；不混淆人工预期和实际结果 |

## 并行顺序

1. 陆俊达核对 MD/RD 小样本；陈夏桢同时核对 C0/C1/C2 源码与图预期，不必等待 B 组。
2. 张靖宇可同时准备 Linux 环境，再在同一组样本上采集原始跟踪。
3. 曾杨洋先准备验证与材料结构，收到各项产物后跑完整检查并打包。
4. 交叉复核：陆俊达检查陈夏桢的提交差异；陈夏桢检查陆俊达的 MD/RD 依据；张靖宇检查环境与可复现性；曾杨洋汇总结果。复核完成后再签字，不能只把本文件姓名当贡献证据。

## 本次课程边界

E3 的目标是可判断对错的输入、人工预期及真实构建/失败记录，不要求完成 BuildChecker/EChecker 服务。E5/E8 才分别推进实现，E12 才接另一组真实数据。B 组可使用固定 MD 输入独立准备 MDFixer，所以本次 A/B 都可以先开始。

## 每人后续要补的真实记录

在自己的机器上执行 README 命令，保存环境、完整输出和对结果的判断，登记到 `docs/REVIEW_CHECKLIST.md`。个人 Issue、MR、提交等在用户授权远端工作后再补；本轮不代任何成员创建或伪造这些记录。
