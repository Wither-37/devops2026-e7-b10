# E3 B10 测试基线

本目录准备 DRAFT 和 MDFixer 的测试输入、预期结果与实际运行证据。

## DRAFT 样本

项目位于 `fixtures/draft/`，使用 C 和 GNU Make 构建。功能验证要求程序输出 `hello E3` 且退出码为 0。

一键运行：

```sh
python devops-e3-deliverables/b10/scripts/run_draft_baseline.py
```

失败候选不安装 Make 和 C 工具链：

```sh
docker build -f devops-e3-deliverables/b10/fixtures/draft/Dockerfile.broken \
  -t nju-e3-b10-draft-broken:local \
  devops-e3-deliverables/b10/fixtures/draft
```

参考环境安装工具链并运行相同项目：

```sh
docker build -f devops-e3-deliverables/b10/fixtures/draft/Dockerfile.reference \
  -t nju-e3-b10-draft-reference:local \
  devops-e3-deliverables/b10/fixtures/draft
docker run --rm nju-e3-b10-draft-reference:local
```

预期失败候选返回非零退出码，日志包含 `make: not found`。参考环境构建成功，运行输出 `hello E3`。

首次实测记录位于 `evidence/draft-first-run/`。其中失败构建退出码为 127；参考镜像构建和运行退出码均为 0。

## MDFixer 样本

`fixtures/mdfixer/md-report.json` 从 A10 的人工报告中提取固定 MISSING 项：`main.o` 缺少 `config.h`。修复器只处理这条 MD，不顺便删除 `unused.h` 的 RD。

先完成上面的参考镜像构建，再运行：

```sh
python devops-e3-deliverables/b10/scripts/run_mdfixer_baseline.py
```

脚本在 `b10/work/` 创建独立副本，并在 `b10/evidence/` 新建运行记录。它验证修复前的旧值、参考 Patch、修复后的增量重建、无效候选拒绝和恢复。
