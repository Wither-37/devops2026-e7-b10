# E3：A10 测试基线与本地验证

本目录在本地 `zengyy` 分支准备，用于 A 组基线验证与证据整合。使用依据课件重新编写的小型 C/Make 人工样本，不是课程原实验包，也不是 hiredis 复现。四人分工见 [A10_WORK_PLAN.md](docs/A10_WORK_PLAN.md)，个人清单见 [ZENGYY_TASKS.md](docs/ZENGYY_TASKS.md)，交付总览见 [SUBMISSION.md](SUBMISSION.md)。

## 已完成与未完成

- macOS 本地构建验证：18/18 检查通过，包含 MD/RD 行为、C0/C1/C2 输出、命令变化和真实提交检查。
- 已保存完整 SHA、源代码快照、命令/退出码/输出、人工答案、历史补丁与 Git bundle。
- Linux 构建与 strace：2026-10-10 已完成。GNU Make 4.3、GCC 12.2.0、strace 6.1、Linux aarch64。18/18 构建检查通过，原始 trace 捕获编译器读取 config.h；原样本 SHA 恢复复跑 6/6 通过。
- 尚未执行 BuildChecker/EChecker，未计算检测准确率，未完成组内交叉复核或远端提交。

## 一键复现

在仓库根目录执行：

```sh
python3 devops-e3-deliverables/scripts/run_baseline.py
```

需要 `git`（支持 init -b）、GNU Make、`cc`、Python 3。样本和配置固定，脚本不需要第三方 Python 库或联网。每次创建新的 `work/<运行编号>/` 与 `evidence/<运行编号>/`，不覆盖旧结果。最后输出 `EVIDENCE_DIR=...`、`STATUS=PASSED CHECKS_PASSED=18`；失败退出码为 1，并保留已执行命令与错误。`work/` 内含样本构建产物和独立 Git 仓库，已忽略；证据可单独保存。

脚本会在样本仓库中创建真实 C0/C1/C2 提交和 tags，作者标为本人现有 Git 身份；这与外层交付仓库的提交分别记录。没有 Git remote，不会推送。每次运行提交时间不同，SHA 可能不同，以当次 `commits.json` 为准。

| 场景 | 人工预期 | 运行时验证 |
| --- | --- | --- |
| MD | main.o 缺 config.h | 首次 1，修改 VALUE 后增量 1，clean 后 2 |
| RD | main.o 多声明 unused.h | 只改 unused.h 注释仍出现编译命令，输出保持 2 |
| C0 | 规则声明 main.c、config.h，无本例范围内的 MD/RD | clean 输出 10 |
| C1 | 新增 feature.h，Makefile 漏声明 | clean 输出 12；FEATURE 改成 3 后增量 12、clean 13 |
| C2 | 源码恢复 C1，只把 CFLAGS 改为 -O0 -DMODE=7 | 保留 C1 产物时增量 12，clean 19；feature.h 的 MD 仍存在 |

人工答案在 `fixtures/oracle.json`，标记为 `INSTRUCTOR_ORACLE`。范围仅限 main.o 的项目内文件依赖，排除系统头文件及链接阶段。RD 的判断来自已知样本源码与多余编译行为，不声称用文件跟踪证明了“未读取”。脚本使用真实时间推进保证修改的头文件晚于 main.o，避免 GNU Make 3.81 秒级时间戳干扰。

## 首次运行与真实版本

证据目录：[20261009-175307-177907](evidence/20261009-175307-177907/)。

| 版本 | 完整 SHA | 变化 |
| --- | --- | --- |
| C0 | d7b80ca46543a012b0a4161a87db1164505fcd43 | 正确初始声明；MODE=0 |
| C1 | ab7f38f676d8d63f5c8ce7d51b0bd53cf64cd2cb | 新增 feature.h 使用，遗漏前置依赖 |
| C2 | dd07243e387fb0d7abf79b50a3933c436857a905 | 仅改变 Makefile 的 CFLAGS；MODE=7 |

查看 `environment.json`（环境）、`commands.json`（实际命令）、`observations.json`（18 项断言）、`compile-commands.json`（C1/C2 命令）、`commits.json`（真实版本）、`snapshots/`（对应源码）、`status.json`（结果与边界）、`sha256.json`（证据摘要）。固定版本索引见 [experiment/commits.md](experiment/commits.md)，人工图及变更预期见 `fixtures/expected-graphs.json` 和 `fixtures/expected-changes.json`。

恢复已保存的原始版本，不依赖被忽略的 work 目录：

```sh
# 恢复到你选择的一个尚不存在的目录
git clone devops-e3-deliverables/evidence/20261009-175307-177907/baseline.bundle /tmp/e3-zengyy-replay
cd /tmp/e3-zengyy-replay
git switch --detach C0
make clean
make
./app
# 输出 10
```

在同一副本中切换 C1 后 `make clean && make && ./app` 应输出 12；保留该产物切换 C2 后 `make && ./app` 应仍输出 12，随后 `make clean && make && ./app` 应输出 19。bundle 中保存的是源码历史，构建产物需重跑生成。

## Linux 容器复现与原始跟踪

本次完整 Linux 证据见 [docker-20261010-104153-874920](evidence/docker-20261010-104153-874920/)，采集说明见 [LINUX_TRACE_REVIEW.md](docs/LINUX_TRACE_REVIEW.md)。Docker Desktop 运行后在仓库根目录执行：

```sh
python3 devops-e3-deliverables/scripts/run_linux_container.py
```

这会构建本地 Debian 工具环境，然后在网络禁用、2 CPU/1 GiB 内存的独立容器中依次运行新基线生成、原 SHA bundle 恢复验证和 strace；先复制日志，再清理本次容器。记录实际镜像 ID 和工具版本。构建需联网下载基础镜像/软件包，不部署云资源、不上传镜像。Dockerfile 当前使用 Debian bookworm 标签与仓库软件包，未来重新构建版本可能变化；正式对比使用本次记录的镜像 ID。

对原固定 SHA 做本机独立复跑：

```sh
python3 devops-e3-deliverables/scripts/replay_bundle.py
```

以下也可在已有 Git、GNU Make、cc、Python 3、strace 的 Linux 上直接执行。

将本目录放入已经配置好工具的 Linux 环境，在仓库根目录运行：

```sh
python3 devops-e3-deliverables/scripts/run_baseline.py
python3 devops-e3-deliverables/scripts/capture_linux_trace.py
```

第二个脚本创建独立样本副本，执行 `strace -ff -e trace=%file,%process make`、`make -pn`，保存原始跟踪、包含 config.h 的访问记录、源码、环境与命令输出。返回 `STATUS=CAPTURED` 只表示采集成功，不表示已完成依赖推断。不能仅依据一条 openat 记录直接报告 MD，后续实现还需区分进程、构图并归一化路径。

本次只构建本地 Linux 实验镜像，不启动云资源、不做 B 组 DRAFT/MDFixer；跨组真实数据联调按课件安排在 E12。

## 检查交付与打包

```sh
python3 devops-e3-deliverables/scripts/verify_delivery.py
python3 devops-e3-deliverables/scripts/package_delivery.py
```

第一条核对人工图/发现/变化、真实提交关系、实际断言、Linux 证据和摘要；第二条验证后生成 `A10-E3-local.zip`，排除 work、缓存和旧压缩包，并记录清单。组员亲自复跑后的评审与贡献证据仍须各自补填，见 [REVIEW_CHECKLIST.md](docs/REVIEW_CHECKLIST.md)。
