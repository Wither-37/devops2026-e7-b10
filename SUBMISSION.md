# E2 提交总览

## 基本信息

- 课程阶段：E2 需求与接口契约
- 配对组：A10、B10
- GitLab：https://git.nju.edu.cn/devops2026/devops2026
- 提交分支：`main`
- 提交版本 SHA：最终打包前填写（应与压缩包内容一致）
- 压缩包名称：`A10-B10-E2.zip`

## 本次完成内容

1. 定义 DRAFT、FULL_CHECK、INCREMENTAL_CHECK、REPAIR 四类异步任务。
2. 约定统一 Job 字段、状态、系统错误和分析发现的表示方式。
3. 约定通过 `artifact://` URI 传递依赖图、日志、错误报告和 Patch。
4. 提供四类合法请求、五类非法请求和全部四类成功响应样例，并附 17 个本地演示产物的 SHA-256 映射。
5. 提供 JSON Schema 和 PowerShell/Python 验证脚本。
6. 提供 ADR、Backlog、AI 使用记录和 A10 四人分工/贡献登记表。

## 验证

在项目根目录执行：

```powershell
cd devops-e2-deliverables
.\validate.ps1
```

2026-09-21 实际运行结果：

```text
PASS valid/draft.request.json
PASS valid/full-check.request.json
PASS valid/incremental-check.request.json
PASS valid/repair.request.json
PASS invalid/incremental-baseline-mismatch.request.json: rejected as expected
PASS invalid/incremental-missing-baseline.request.json: rejected as expected
PASS invalid/repair-redundant.request.json: rejected as expected
PASS invalid/unknown-job-type.request.json: rejected as expected

8/8 checks passed
```

完整记录见 `devops-e2-deliverables/validation/2026-09-21-contract-validation.txt`。

2026-09-22 Windows 独立复核（完整记录见 `devops-e2-deliverables/validation/lujunda-2026-09-22.txt`）：

```text
python validate.py           -> 9/9 checks passed（含配置不匹配反例）
python validate_artifacts.py -> 4/4 success responses passed;
                                17 artifact mappings resolved
```

## 当前未完成内容

- 第一个真实 C/Make 实验项目尚未确定，样例中的仓库 URL、提交 SHA 和镜像名只用于验证契约。
- 四个 HTTP 服务尚未部署。E2 阶段只定义接口，不要求部署。
- ADR 仍需 A10、B10 接口负责人共同确认并填写签字日期。
- Issue、提交 SHA 和 MR 记录将在 GitLab 首次推送后补入贡献表。

## 下一步

1. 将本目录推送至 GitLab，并记录首次提交 SHA。
2. 为八名成员创建独立 Issue，各自从 `main` 建立分支。
3. A10、B10 交换请求和响应样例，完成 ADR 评审。
4. 进入 E3 后选择一个小型 C/Make 项目并固定 C0、C1、C2。

## 提交检查

- [x] 组号与成员姓名已登记
- [x] 接口契约与四类请求样例已提供
- [x] 错误、状态与产物传递规则已提供
- [x] ADR、Backlog、AI 使用记录已提供
- [x] 请求校验 9/9 通过，四类响应与产物映射 4/4 通过
- [ ] 最终 `main` 提交 SHA 已填写
- [ ] 八名成员的 Issue、提交和 MR 证据已填写
- [ ] A10、B10 接口负责人已完成 ADR 签字
- [ ] 最终压缩包已从目标提交导出
