# E3-01：首个 C/Make 实验项目候选调研（初稿）

- 整理：陆俊达（A10），2026-09-22
- 状态：初稿，待 A10/B10 确认后填入 `experiment/commits.md` 并固定 C0/C1/C2
- 验证方式说明：候选仓库已于 2026-09-22 通过 gitee 镜像 `--depth 5` 克隆核对内部结构（GitHub 直连不可用）

## 选择标准

1. 纯 C + 手写 Makefile（不用 CMake/autoconf 生成依赖，MD/RD 才有真实土壤）
2. 多个编译单元 + 项目内头文件
3. 小型，clone 后可离线构建
4. 许可证宽松，允许镜像到组内 GitLab 固定提交
5. 国内网络可达（gitee 镜像）

## 候选 A（推荐）：hiredis（gitee.com/mirrors/hiredis，BSD）

- 实测：24 个 `.c/.h` 文件；`Makefile` 第 166–174 行为手写的 per-object 依赖行。
- **已核对的真实现象，E3 可直接使用：**
  - `read.c` 实际 include `ffc.h`，但依赖行 `read.o: read.c fmacros.h alloc.h read.h sds.h win32.h` 未声明 `ffc.h` → 上游真实 **MD 候选**（ffc.h 变更不会触发 read.o 重建）。
  - `async.o` 声明了 `hiredis.h`，而 `async.c` 未直接 include（可能经 `async.h` 传递包含）→ **RD 讨论素材**，结论取决于 ACTUAL_GRAPH 口径（见 reviews/chenxiazhen-review.md 第 2 条）。
- 构建建议：`make static`（避开 `ssl.o` 的 OpenSSL 依赖）。
- 风险：规模中等；构建在 E3-02 的 DRAFT Docker 环境进行，本机无 make/docker 不影响选型。

## 候选 B：sds（gitee.com/mirrors/sds）

- 实测：8 个文件；本机 `gcc -c sds.c` 编译通过；Makefile 单目标、依赖手写。
- 优点：极小，半天可读完；缺点：单编译单元，依赖图仅 1–2 条边，MD/RD 演示空间弱。

## 方案 C（兜底）：组内自建 demo 项目

在组内 GitLab 新建 `devops2026/e3-demo-project`，自写 3–4 个 `.c/.h` + 手写 Makefile，C1/C2 由组内提交精确制造 MD/RD 场景。可控性最高，但"真实项目"说服力弱于候选 A。

## C0/C1/C2 固定方案（以候选 A 为例）

- C0：上游稳定提交（可检出、`make static` 成功）→ FULL_CHECK 生成基线图；
- C1：组内提交制造 MD（可直接采用上游 `read.o`/`ffc.h` 现象，或新增一个未声明头文件的 include）；
- C2：组内提交制造 RD 或消除已有 MD；
- 三个完整 SHA 登记到 `experiment/commits.md`，仓库镜像到组内 GitLab 保证可检出。

## 待验证项

- hiredis 在 gcc 容器内 `make static` 是否一次通过（E3-02 验证）；
- ACTUAL_GRAPH 口径确定后，复核 `async.o`/`hiredis.h` 是否构成 RD。
