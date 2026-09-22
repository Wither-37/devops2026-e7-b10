# AI 使用记录

## 记录 001：E2 接口契约初稿

- 日期：2026-09-20
- 工具/模型：Codex（具体模型由使用者在提交前补充）
- 任务：阅读 `E2_需求与接口契约_20260910.pptx` 和四篇论文摘要，整理 E2 接口契约与八人分工初稿。
- 提示摘要：解释复现实验的逐步推进方式；约定微服务数据传递；留下设计文件和可见的个人贡献。

### AI 建议

- 使用异步 Job 模型，创建请求返回 202，后续按 `job_id` 查询。
- 用 `artifact://` URI 传递依赖图、日志和 Patch，大文件不内嵌在轮询响应中。
- 将 MD/RD 作为成功分析结果，将环境、执行和分析器异常写入 `job.error`。
- 为四类任务建立 JSON Schema、合法样例和非法样例。
- 将八人分配到可独立验收的文件和验证任务，并登记 Git 证据。

### 人工判断

| 建议 | 处理 | 理由 | 跟进状态 |
| --- | --- | --- | --- |
| 异步 Job 与 202/GET | 待 A/B 评审 | 符合课件要求，后续实现需要任务存储 | 待认领评审 |
| `artifact://` URI | 暂时采纳 | 能先稳定契约，但仍需确定实际目录/下载接口 | 待认领 |
| MD/RD 属于 `SUCCEEDED` | 采纳 | 发现依赖问题代表分析器正常完成 | 已写入契约，待交叉复核 |
| 四类请求共用一个 Schema | 暂时采纳 | 便于统一验证；若维护困难可拆分并保留公共定义 | 待认领复核 |
| 八人从待办池自主认领 | 采纳 | 适应成员时间差异，实际贡献以 Issue、提交和评审为准 | 持续执行 |

### 人工修改或拒绝

- 将状态 `PENDING` 改为课程课件使用的 `QUEUED`。
- 限定 MDFixer 只消费 `MISSING`，非法 RD 请求应被 Schema 拒绝。
- 不把论文声称的实验成功率当成本组复现结果；本组数据必须另行运行并记录。
- 示例仓库、提交 SHA 和镜像名均为占位数据，不能作为实验结果提交。

### 验证

- 关联文件：`schema/task.schema.json`、`examples/`、`docs/`、`validate.ps1`、`validate.py`。
- 计划命令：Windows 运行 `pwsh -File .\validate.ps1`；CI 可运行 `python validate.py`。
- 实际结果：2026-09-20 在 PowerShell 7 运行 `pwsh -File .\validate.ps1`，4 个合法样例通过，4 个非法样例均按预期拒绝，结果为 `8/8 checks passed`。当前捆绑 Python 未安装 `jsonschema`，因此只完成了 `validate.py` 语法检查；CI 使用前需安装该依赖。

## 记录 002：A10 成员评审/复核文档与 E3 候选调研起草

- 日期：2026-09-22
- 工具/模型：Claude Code
- 任务：起草 A10 的 E2-07 独立复核记录、三份契约评审初稿（陆俊达、陈夏桢、张靖宇署名文档）与 E3 候选项目调研初稿。
- 提示摘要：按课程 PPT 的 A 组任务与仓库待办池产出可评审初稿；命令须真实执行，结论可独立复核；不代其他成员创建提交或证据。

### AI 建议

- Windows 无 PowerShell 7 时用 `validate.py` 做独立复核，并记录环境差异（`Test-Json` 仅 PowerShell 7 可用）。
- 基线一致性属脚本级语义校验，建议契约补充"服务端必查清单"；基线图的 sha256 校验建议改为强制。
- E3 候选首选 hiredis（多编译单元 + 手写依赖行，已核对上游 `read.o` 未声明 `ffc.h` 的真实 MD 候选），备选 sds。

### 人工采纳、修改或拒绝

- 采纳：校验记录中的命令均由陆俊达本机实际执行；评审初稿顶部标注"初稿（按 A10_WORK_PLAN.md 分工准备，定稿以评审确认为准）"。
- 修改：E3 调研只记录已验证事实（gitee 镜像克隆核对、本机 gcc 编译 sds 通过），未验证项明确标注"待验证"。
- 拒绝：不代其他成员创建提交或证据；评审文档按 A10_WORK_PLAN.md 的固定主责署名，定稿以评审确认为准。

### 验证

- 关联文件：`validation/lujunda-2026-09-22.txt`、`docs/reviews/lujunda-buildchecker-review.md`、`docs/reviews/chenxiazhen-echecker-review.md`、`docs/reviews/zhangjingyu-adr-review.md`、`experiment/candidates.md`；另整合 `.gitattributes`（产物哈希按 LF 字节校验）与 `docs/A10_WORK_PLAN.md`。
- 实际结果：`python devops-e2-deliverables/validate.py` → `9/9 checks passed`；`python devops-e2-deliverables/validate_artifacts.py` → `4/4 success responses passed; 17 artifact mappings resolved`（Windows 10，Python 3.12.6，jsonschema 4.26.0）。

## 后续记录模板

```text
日期：
工具/模型：
任务与提示摘要：
AI 建议：
人工采纳、修改或拒绝：
理由：
关联 Issue/PR/提交 SHA：
验证命令与结果：
```

## 记录 003：既有交付包对照与补充

- 日期：2026-09-22；工具：Codex。
- 用户要求：参考已有 E2 交付包，补充当前仓库、贡献记录并提交 Git。
- AI 辅助：对照两套契约，补齐成功响应、人工演示产物、映射和 SHA-256，新增配置不匹配反例与产物语义校验，记录本机验证输出。
- 处理：沿用本仓库 0.1.0 字段，不迁入原包不兼容的 1.0.0 Schema；保留演示和真实执行边界。
- 人工复核：待成员检查并由对方组评审，未声称已人工确认或工具联调通过。
- 实际验证：请求 9/9，四类成功响应通过，17 个产物映射可解析；详见 `validation/zengyy-2026-09-22.txt`。
