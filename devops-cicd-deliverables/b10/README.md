# C05/C06 B10 流水线与合并门禁交付说明

## 身份与范围

- 流水线与证据：韩笑 / 241250079
- 小组/轨道：B10 / B
- 范围：C05（CI 正常、失败、恢复与 artifact）、C06（main 保护与合并门禁）

## 交付内容

- `.gitlab-ci.yml`：`unit-tests` + `secret-scan` 两个作业，跑在项目已有的 `linux-docker` 运行器上。
- 三次真实运行：正常（353043）、失败（353048）、恢复（353051）。
- `docs/cicd/B10_C05_C06.md`：设计、证据链、C06 阻塞与 Owner 操作步骤。
- `evidence/`：GitLab API 原始 JSON、关键作业日志尾部、JUnit 产物。

## 证据索引

| 文件 | 用途 |
| --- | --- |
| `evidence/gitlab-evidence.json` | 保护分支、项目门禁、流水线与作业状态 |
| `evidence/job-711468-trace-tail.log` | 失败作业日志（单元测试失败） |
| `evidence/job-711459-trace-tail.log`、`job-711475-trace-tail.log` | 正常与恢复运行的单元测试日志 |
| `evidence/job-711460-trace-tail.log`、`job-711476-trace-tail.log` | 密钥扫描日志 |
| `evidence/job-711459-artifacts.zip` | 正常运行的 JUnit XML 产物 |

## 状态

C05 完成。C06 的 main 保护已存在，但"失败流水线阻止合并"需 Owner 打开项目设置并完成最终合并；当前账号为 Developer，合并接口返回 401。详见 `docs/cicd/B10_C05_C06.md`。