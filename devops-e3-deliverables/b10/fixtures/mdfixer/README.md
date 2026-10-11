# MDFixer 固定输入

本样本与 A10 的 `fixtures/md-rd/` 保持一致。`main.c` 实际读取 `config.h`，而修复前的 Makefile 没有声明该依赖。

输入：

- `Makefile.before`：包含已知 MD 的修复前文件。
- `md-report.json`：只包含 MDFixer 应消费的 MISSING 项。
- `reference.patch`：把 `config.h` 加入 `main.o` 的前置依赖。
- `invalid.patch`：加入不存在的 `missing.h`，构建应失败并拒绝候选。

接受参考 Patch 需要同时满足：

1. Patch 可应用。
2. `make clean && make && ./app` 成功。
3. 再次只修改 `config.h`，不执行 clean，`make && ./app` 输出新值。

`unused.h` 的冗余声明保留，因为本次固定输入只要求修复 MD。

