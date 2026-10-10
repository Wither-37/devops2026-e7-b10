# Linux 原始跟踪观察

日期：2026-10-10。证据：`evidence/docker-20261010-104153-874920/`。

- 环境：Linux aarch64（Docker Desktop LinuxKit 6.12.76）；GNU Make 4.3；GCC 12.2.0；strace 6.1。
- 实际镜像：`sha256:a15e0c7cf5bc1e4478b151aeb1143ddf5fd40097d4af1877b7d7cc5173e2417c`。完整镜像/容器元信息、构建与执行日志已保存。
- 执行时网络禁用，2 CPU、1 GiB 内存。采集完成后取回证据并删除本次独立容器，镜像保留在本机。
- Linux 基线行为检查：18/18；恢复原固定 SHA 后的检查：6/6。

原始跟踪位于 `linux-evidence/linux-20261010-104247-309752/`。`commands.json` 保存了 `strace -ff -o ... -e trace=%file,%process make`、make -pn、./app 与工具版本命令。

实际记录中 `trace.log.194` 有 `openat(AT_FDCWD, "config.h", O_RDONLY|O_NOCTTY) = 4`，表示成功打开项目头文件；同一进程 trace 的 execve 可定位到 GCC 的 cc1 编译进程。与 make 解析声明时访问文件的过程分开看。

本观察支持“编译时 config.h 被读取”，MD 的人工判断还要结合 main.o 规则没有 config.h 以及增量漏重建行为。unused.h 的 RD 依据是已知源码与声明差异、修改触发多余编译；make 为时间戳检查访问 unused.h，不等于编译器把它作为头文件读取。

这里没有完成依赖推断器，不把文件访问索引当作实际图或工具准确率。保留的 PID、绝对路径是该次容器运行值，他人运行时可变化。
