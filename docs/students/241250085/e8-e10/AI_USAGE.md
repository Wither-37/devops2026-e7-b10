# AI使用记录

## 工具/模型/日期

WorkBuddy 智能体（GLM），2026-12-03，在本地 Windows（Git Bash + Docker Desktop，容器 `course-e8e10:241250085`）执行。

## 输入上下文与问题

课程材料 `02_操作手册` 的 B 组页（公共准备、10_E10_B组、08 个人测试编写示例、07 提交与排错）与 `03_实验包`（`lab.py`、`test_profile.py`、环境 Dockerfile）；个人仓库 `student/241250085/e8-e10` 分支（基于导入提交 `e96b79b`）。问题是按 B 组手册完成 E10，并给出可复核的证据和个人贡献。

## 模型建议

1. 按 `10_E10_B组` 第 0—10 步逐步执行，`lab_new_run`/`lab_python` 保留每步输出与 `STEP_EXIT_CODE`；本地执行需先构建 `course-e8e10:241250085` 镜像。
2. 在 `validate()` 结果中新增 `failed_checks`，让拒绝原因机器可读。
3. 新增 2 项测试：手册示例 2F 的编译失败候选；独立设计的"能构建但仍有 MD"候选（加到 `helper.o` 行）。
4. 报告按 `04_模板` 填写，并区分"参考实现"和"本人改动"。

## 采纳/拒绝及理由

- **采纳**上述建议，且每条用真实运行验证：手册路线 10 步、单测 `Ran 9 tests / OK`、一键回归 `COMPLETED`、三次 `validation.json` 字段核对。
- **拒绝**"直接改代码再跑手册路线"：手册要求先用未修改的参考代码产生基线证据，个人改动用新 OUT（`work/verify-e10-B`）验证。实际执行顺序为先跑完 `work/e10-B-manual.VNRnLj`，再改代码、跑单测与回归。
- **拒绝**"把 `failed_checks` 做成三态或重构 `checks`"：会破坏与手册断言及既有证据格式的兼容。
- **拒绝**"在报告中声称 E8/E9 由本人完成"：E8/E9 已由组员 241250079 完成并在其分支留存证据，本报告如实标注。

## 人工修改

- 241250085 确认个人分支、本地 git 身份（user.name/email）、执行位置（本地 Docker）与提交内容，并对最终提交负责。
- 代理改动仅限 `labs/e8e10/lab.py` 的 `validate()`（`failed_checks`，3 行）与 `test_profile.py` 新增的 `StudentE10B` 类（2 项测试）；检测算法其余部分、fixture、环境 Dockerfile 未改动。

## 实际验证命令/输入/结果

```text
bash run_e10_manual.sh（手册 0—10 步等价路线）
→ 全部 STEP_EXIT_CODE=0；EXPECTED_TEST_REJECTION / ACCEPTED_ALL_CHECKS_PASS /
  EXPECTED_BAD_PATCH_REJECTION / B_GATE_PASS [{'test-rejection',...},...,3/3]；
  SOURCE_CMP_EXIT=0、AFTER_REJECTION_CMP_EXIT=0（OUT=work/e10-B-manual.VNRnLj）

docker run ... python3 -m unittest discover -s labs/e8e10 -p test_profile.py -v
→ Ran 9 tests in 2.567s / OK    （work/unit-tests-20261203-152106.log）

python3 labs/e8e10/lab.py e10 --track B --out work/verify-e10-B → COMPLETED e10 B
（改动后回归；failed_checks: ["test"] / [] / []）
```

## 未调用模型时写明未调用

论文扩展中的 LLM 提示生成未实现，本实验**未调用**任何外部模型服务；AI 使用仅限上表的编码代理。
