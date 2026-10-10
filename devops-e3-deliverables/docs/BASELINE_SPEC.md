# A10 基线范围与判断依据

项目：E3 Tiny Make Baseline，组内依据课件编写的人工 C/GNU Make 样本。不依赖网络、不依赖 B10 镜像，不声明已经选定 hiredis。源代码许可证见目录 `LICENSE`。

## 固定范围

编译目标为 `main.o`，可执行文件为 `app`，实际关系取该编译过程读取的项目内源码和头文件（包括传递包含）。本例没有项目内传递包含。系统头文件、编译器内建头文件、Makefile 自身读取及 app 链接关系不在人工发现集合里。边统一为 `target -> dependency`，路径相对样本根目录。

`fixtures/expected-graphs.json` 是人工预期实际图与声明图；`fixtures/expected-changes.json` 是跨版本人工预期。它们不是工具实际产物。对于此范围，MD = 实际边减声明边，RD = 声明边减实际边。

## MD/RD 项目

源码读取 `config.h`，但 Makefile 写的是 `main.o: main.c unused.h`，因此漏声明 config.h、多声明 unused.h。判断依据不只是编译能否成功：

1. VALUE=1 的首次构建输出 1。
2. config.h 改为 VALUE=2，修改时间晚于 main.o；增量 make 不重编译，程序仍输出 1。
3. 相同源码 make clean 后重建输出 2，证明增量产物过时。
4. unused.h 只改注释，时间晚于 main.o；make 再次执行编译和链接，程序仍输出 2，证明发生多余工作。

## C0/C1/C2 与配置

- C0：BASE=10、MODE 默认 0；main.o 正确声明 main.c、config.h。clean 输出 10。
- C1：新增 feature.h（FEATURE=2），源码输出 BASE+FEATURE+MODE，却未增加 Makefile 依赖。clean 输出 12。再将 FEATURE 改成 3，增量仍输出 12、clean 输出 13；验证后恢复 C1 源码和产物。
- C2：仅修改 Makefile 中 CFLAGS 为 `-O0 -DMODE=7`，源码与 C1 相同。保留 C1 产物直接 make 输出 12，clean 后输出 19。feature.h 的 MD 仍在。

C0/C1 配置记为 MODE=0，C2 配置为 MODE=7；固定目标、编译器、环境和路径口径。正式增量/全量比较必须在同一待测 commit、同一配置、同一归一化范围内进行。C1 的 MODE=0 基线不能直接冒充 C2 的 MODE=7 基线；后续检测器应明确检测命令变化、刷新基线或拒绝配置不匹配。本次只准备这个测试案例，不声称服务端已经完成该逻辑。

## Linux 原始证据怎么解释

`strace -ff` 按进程保存 trace，`execve` 说明对应命令；编译器/预处理器对头文件的成功访问与 make 自己读 Makefile 不同。`make -pn` 保存解析后的声明。本次保留原始记录与定位索引，后续工具仍需进程关联、路径归一化、构图与比对；只看到一次 openat 不能自动得出完整 MD/RD 结论。
