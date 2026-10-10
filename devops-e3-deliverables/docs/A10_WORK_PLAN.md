# E3 A10 四人任务分工

成员：曾杨洋、陆俊达、陈夏桢、张靖宇。

## 分工与验收

| 成员 | 本次主责 | 对应文件/产物 | 本人复核时应能解释/证明 |
| --- | --- | --- | --- |
| 陆俊达 | MD/RD 故障项目及人工答案 | `fixtures/md-rd/`、`fixtures/oracle.json`、`docs/BASELINE_SPEC.md` | config.h 为什么是 MD；unused.h 为什么是 RD；增量旧值与多余编译分别有什么证据 |
| 陈夏桢 | C0/C1/C2 版本与历史图预期 | `fixtures/commits/`、`experiment/commits.md`、`fixtures/expected-graphs.json`、`fixtures/expected-changes.json` | 三个真实 SHA 可检出；C1 新增 include，C2 仅改编译命令；C2 的 MD 未消除，命令变化应单独记录 |
| 张靖宇 | Linux 环境、原始跟踪及交接范围 | `Dockerfile.lab`、`scripts/capture_linux_trace.py`、Linux evidence、`docs/HANDOFF.md` | 区分 make 与编译器进程；确认 config.h 实际读取；环境、路径范围和人工标签可被他人理解 |
| 曾杨洋 | 自动验证、打包与证据整合 | 运行脚本、验证脚本、README、`SUBMISSION.md`、贡献记录和 AI 记录 | 一键运行、报告与摘要一致；失败可定位；提交包可解压重跑；不混淆人工预期和实际结果 |

## 并行顺序

1. 陆俊达核对 MD/RD 小样本；陈夏桢同时核对 C0/C1/C2 源码与图预期。
2. 张靖宇同时准备 Linux 环境，再在同一组样本上采集原始跟踪。
3. 曾杨洋先准备验证与材料结构，收到各项产物后跑完整检查并打包。
4. 交叉复核：陆俊达检查陈夏桢的提交差异；陈夏桢检查陆俊达的 MD/RD 依据；张靖宇检查环境与可复现性；曾杨洋汇总结果。

