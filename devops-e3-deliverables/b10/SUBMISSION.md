# E3 B10 本地交付总览

## 范围

本目录完成 E3 阶段的 DRAFT 和 MDFixer 测试基线。它提供固定输入、预期结果、参考答案和实际运行证据，不声称已经实现 DRAFT 或 MDFixer 服务。

## DRAFT

| 要求 | 产物 | 结果 |
| --- | --- | --- |
| 固定项目与构建命令 | `fixtures/draft/` | `make` 生成 `hello` |
| 功能验证 | `./hello` | 退出码 0，输出 `hello E3` |
| 失败候选 | `Dockerfile.broken` | 退出码 127，`make: not found` |
| 参考环境 | `Dockerfile.reference` | 镜像构建和容器运行成功 |
| 可重复运行 | `scripts/run_draft_baseline.py` | 每次创建独立 evidence 目录 |

## MDFixer

固定报告来自 A10 的 `fixtures/oracle.json`，只提取 `main.o` 缺少 `config.h` 的 MISSING 项。参考修复保留 `unused.h` 的 RD，不扩大本次修复范围。

| 要求 | 结果 |
| --- | --- |
| 修复前行为 | 修改 `config.h` 后增量构建仍输出旧值 1 |
| Target 直接声明 | 修复后再次修改头文件，增量输出 3 |
| Macro 声明 | 修复后再次修改头文件，增量输出 3 |
| Hybrid 声明 | 修复后再次修改头文件，增量输出 3 |
| Implicit `.d` 声明 | 修复后再次修改头文件，增量输出 3 |
| 无效候选 | 因不存在的 `missing.h` 构建失败并拒绝 |
| 恢复 | 恢复原 Makefile 后构建成功，输出 1 |

一键复现：

```sh
python devops-e3-deliverables/b10/scripts/run_draft_baseline.py
python devops-e3-deliverables/b10/scripts/run_mdfixer_baseline.py
```

## 边界

- 使用课程要求允许的自建小型 C/GNU Make 项目，暂不引入 hiredis。
- Docker 基础镜像使用 `python:3.13-slim` 标签；每次运行的实际镜像信息保存在 evidence 中。
- 当前 Docker CLI 使用 legacy builder，不支持 `--progress=plain`；正式脚本未使用该参数。
- 本阶段没有 HTTP 服务、镜像上传或跨组真实服务联调。

