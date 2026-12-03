# ADR：集成接口决策

编号、日期、作者：ADR-001 / 2026-12-03 / 241250085
问题：E11/E12 把 E8–E10 的 scan/patch/validate 与 DRAFT 构建、BuildChecker 图接入一条编排流水线，A/B 两组通过版本化产物（envelope）和异步任务 API 联调。需要确定接口契约、版本绑定与失败语义，以及候选构建在云服务器上的网络源策略。

候选方案：
1. 直接函数调用串联（无 envelope，不校验产物哈希与 commit）。
2. 版本化 envelope + 产物 SHA256 + commit 校验 + 异步任务 API（本包实现）。

采用方案与原因：
采用方案 2。原因：跨组联调时产物由一方产生、另一方消费，必须有可验证的交接（schema_version/commit/SHA256）；异步 API 支持幂等提交与冲突拒绝，符合真实 CI/CD 集成语义。本实验沿用教学包既定实现（e11e12-1），未自造新协议。

输入输出字段：
- envelope：schema_version、job_id、trace_id、kind、commit、status、data、artifacts（uri/sha256/bytes）。
- 请求：mode（e11-a/e11-b/e12）、repo、base、target、candidate、fixed_report、expected_output、build_timeout。
- 任务状态：QUEUED、RUNNING、SUCCEEDED、FAILED、TIMED_OUT。

兼容性与测试：
契约测试 `labs/e11e12/test_contract.py` 覆盖 commit/schema/status/kind 拒绝、产物哈希校验、幂等键与越界路径拒绝（原 10 项），另新增 `StudentE11E12B` 3 项（macro/mixed 补丁位置 + STALE_REPORT）。服务器上 `python3 run_e11e12.py test` → `Ran 13 tests / OK`。

补充决策（云服务器网络）：
候选 Dockerfile 的 `apt-get install build-essential` 默认走 `deb.debian.org`，在华为云上首次构建超时（>600s）。决策：候选的 RUN 行改为先 `sed` 切换清华源 `mirrors.tuna.tsinghua.edu.cn` 再安装，保持单条 RUN 行、不改 broken 基线、满足 prepare_candidate 的「只增 RUN 行」约束。验证：切换后构建成功，E11-B/E12 全流程 SUCCEEDED。
