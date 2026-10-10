# E3 固定项目与 C0/C1/C2 索引

- 项目：E3 Tiny Make Baseline（课程派生人工样本）。
- 仓库来源：本交付包内的 `evidence/20261009-175307-177907/baseline.bundle`，无远程地址。
- 默认构建命令：`make`；完整构建：`make clean`、`make`；功能验证：`./app`。
- 固定源码版本恢复：`git clone <bundle路径> <新目录>` 后 `git switch --detach C0/C1/C2`。
- 样本仓库与交付仓库分开；以下 SHA 不代表组员分别提交的贡献。

| 版本 | 完整 SHA | 前一版本 | 配置 | 人工预期 |
| --- | --- | --- | --- | --- |
| C0 | d7b80ca46543a012b0a4161a87db1164505fcd43 | 初始提交 | cc -O0，MODE=0 | 项目内 main.o 依赖声明正确；clean=10 |
| C1 | ab7f38f676d8d63f5c8ce7d51b0bd53cf64cd2cb | C0 | cc -O0，MODE=0 | 新增 include feature.h，MD main.o→feature.h；clean=12 |
| C2 | dd07243e387fb0d7abf79b50a3933c436857a905 | C1 | cc -O0 -DMODE=7 | 仅改编译命令；MD 仍存在；保留 C1 产物时增量=12，clean=19 |

macOS 原运行见 `evidence/20261009-175307-177907/`。2026-10-10 在 macOS、Linux 都从同一 bundle 还原上述 SHA 并复跑通过。Linux 新基线生成器另外创建的 SHA 是同源码另一次运行的历史，不替代此固定索引。

环境、工具版本和镜像 ID 在 evidence 中；不能只用 MODE 字符串替代完整环境配置。C2 配置改变是本次专门测试的变化，正式检测服务需明确处理配置失配。
