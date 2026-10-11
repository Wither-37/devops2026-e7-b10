# B10 运行证据索引

正式结果以目录内 `status.json` 的 `PASSED` 为准。

- `draft-20261010-160058/`：DRAFT 一键脚本正式通过记录。
- `mdfixer-20261010-155940/`：Target、Macro、Hybrid、Implicit 四种声明风格全部通过，同时验证无效候选拒绝与恢复。

以下目录保留在本机并通过 `.gitignore` 排除，不能作为通过证据：

- `draft-first-run/`：首次手动运行以及不兼容 `--progress=plain` 的预检记录，后来由正式脚本记录替代。
- `mdfixer-20261010-155206/`：Patch 在外层仓库子目录执行时没有改到工作副本。
- `mdfixer-20261010-155314/`：只验证了 Target 风格，后来由四风格正式记录替代。
- `mdfixer-20261010-155428/`、`mdfixer-20261010-155513/`、`mdfixer-20261010-155620/`、`mdfixer-20261010-155730/`：Implicit Patch 的 hunk 或 CRLF/LF 不匹配。

后续运行会创建带时间的新目录，不覆盖以上记录。
