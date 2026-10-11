# 四种依赖声明风格

四种样例表达同一问题：`main.c` 读取 `config.h`，修复前的构建规则没有建立 `main.o -> config.h`。

| 风格 | 修复位置 | 文件 |
| --- | --- | --- |
| Target | 直接在 `main.o` 规则中补 `config.h` | 上级目录的 `Makefile.before` 与 `reference.patch` |
| Macro | 在 `DEPS` 中补 `config.h` | `styles/macro/` |
| Hybrid | 保留 `main.c` 直接项，在 `HEADERS` 中补 `config.h` | `styles/hybrid/` |
| Implicit | 编译时生成 `.d` 文件并通过 `-include` 读取 | `styles/implicit/` |

`run_mdfixer_baseline.py` 对四种风格执行相同检查：修复前只改头文件仍输出旧值，应用参考 Patch 后再次只改头文件会触发重新编译并输出新值。

