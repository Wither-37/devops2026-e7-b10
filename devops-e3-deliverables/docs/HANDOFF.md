# A10 的 E3 交接说明

交接包包含课程派生源码、C0/C1/C2 的真实 Git bundle、人工图与发现预期、命令/退出码/日志、环境与源码摘要。独立运行命令见 README。

1. 固定报告 `fixtures/oracle.json` 中的 MD/RD 可作为预期答案；B10 的 MDFixer 只取 MISSING 项，并在同一源码/Makefile 版本上做实验。不把 RD 当修复输入。
2. baseline.bundle 恢复的版本标签 C0/C1/C2 和完整 SHA 可本地检出；这些 SHA 属于样本仓库，不是外层交付仓库。
3. C0/C1 是 MODE=0，C2 是 MODE=7，消费者必须关注编译命令/配置变化。人工图仅覆盖 main.o 的项目内文件，不包含系统头文件。
4. Linux 跟踪只提供原始文件/进程记录；本次没有 BuildChecker/EChecker 实际检测响应，不能把 Oracle 或 grep 索引当检测器输出。
5. 本包没有镜像上传、artifact:// 服务或四服务联调。B10 现在可使用本地样本准备测试；真实数据交接与联调在 E12。
