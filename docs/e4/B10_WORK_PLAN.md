# E4：B10 分工与复跑记录

> E4 构建依赖复现。B10 负责 `services/draft/` 的 DRAFT 可复现环境（doctor / build / test / smoke / scan 五步证据链）。
> 本文件登记 B10 各成员的复跑记录；每位成员在各自学号目录跑一遍 `make all`，把结果登记到下表。

## 成员名单

| 成员 | 组 | 学号 |
| --- | --- | --- |
| 苗子轩 | B10 | 待填写 |
| 韩笑 | B10 | 241250079 |
| 吴雨泽 | B10 | 待填写 |
| 茶子奕 | B10 | 待填写 |

## 复跑记录

| 成员 | 学号 | 源码 SHA | 复跑目录 | 结果 |
| --- | --- | --- | --- | --- |
| 韩笑 | 241250079 | `4d16dc3` | `/root/241250079/draft` | build/test/smoke 通过；doctor 报内存不达标；scan 检出 E3 遗留 API key（详见下） |
| 苗子轩 | 待填写 | 待填写 | 待填写 | 待填写 |
| 吴雨泽 | 待填写 | 待填写 | 待填写 | 待填写 |
| 茶子奕 | 待填写 | 待填写 | 待填写 | 待填写 |

## 韩笑复跑详情（2026-10-21）

- 分支：`e4/b10-reproducible-environment-20261020`，源码 SHA：`4d16dc3de19e4e8cb4424bdd74d370e95cb48902`
- 环境：Ubuntu 22.04.5 LTS，kernel 5.15.0-186-generic，x86_64，2 CPU / 1.7 GiB 内存 / 69.2 GiB 磁盘
- 证据目录：`work/20261021-144719`（doctor）、`work/20261021-144738`（build）、`work/20261021-144751`（test）、`work/20261021-144801`（smoke）、`work/20261021-144812`（scan）

| 步骤 | 结果 | 证据 |
| --- | --- | --- |
| `make doctor` | exit 1（1 个问题：内存 1.7GiB < 3.5GiB；另 CPU 2<4、磁盘 69.2<100 两条 warning） | `env.json` |
| `make build` | 通过，镜像 `e4-draft:241250079` | `build.log` / `image.json` / `toolchain.lock` |
| `make test` | 通过（4 passed） | `test.log` |
| `make smoke` | 通过（`"passed": true`；检出 broken Dockerfile 的 `make: not found`） | `smoke.json` |
| `make scan` | exit 1（检出 12 处：E3 证据 `commands.json:144` 及 git 历史中的 API key） | `secret-scan.txt` |

注：doctor 的 exit 1 为共享服务器硬件不达标（内存/CPU/磁盘低于门槛）；scan 的 exit 1 为 E3 阶段已提交的真实 API key（与同组 241250085 及 A10 的 `SECURITY_FINDINGS.md` 结论一致），均非本次复跑引入。
