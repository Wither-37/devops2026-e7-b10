# E4–E7 一键命令（draft）。每次执行 make 生成一个新的证据目录 work/<时间>/，不覆盖旧记录。
#   make all     = doctor + build + test + smoke + scan
#   make doctor  服务器与 Git 身份自检           → env.json
#   make build   构建服务镜像                    → build.log、image.json、toolchain.lock
#   make test    在容器里运行本组单元测试        → test.log
#   make smoke   用 E3 样例做冒烟测试            → smoke.json
#   make e5      复现 DRAFT 失败并保存完整日志、退出码和两份提示词
#   make e6      校验候选、两轮构建并用同一镜像运行验证 → iter-01/iter-02/result.json
#   make e7      五个真实场景 + 服务测试的质量门禁 → gate-result.json、results.csv
#   make scan    检查工作区、Git 历史、镜像中的密钥 → secret-scan.txt
#   make shell   进入服务容器，work/ 挂到 /app/work
#   make lock    修改 requirements-dev.in 后重新生成带哈希的锁文件
#   make clean   删除自己构建的镜像
# 镜像名带学号（取自本仓库的 git config user.name），同一台服务器上组员互不覆盖。

SHELL      := /bin/bash
SERVICE    := draft
STUDENT_ID := $(or $(shell git config user.name 2>/dev/null),local)
IMAGE      := e4-$(SERVICE):$(STUDENT_ID)
STAMP      := $(shell date +%Y%m%d-%H%M%S)
RUN        := work/$(STAMP)
TIMEOUT    := 600
BASE_IMAGE := $(shell sed -n 's/^ARG BASE_IMAGE=//p' services/$(SERVICE)/Dockerfile)
# docker.sock 所属的用户组号；容器内的 app 用户需要加入这个组才能使用宿主机 Docker
DOCKER_GID := $(shell stat -c %g /var/run/docker.sock 2>/dev/null)
# E6/E7 使用的候选：默认取 E5 选定的 candidate-01，可 make e6 CANDIDATE=<路径> 覆盖
CANDIDATE      ?= devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-01.Dockerfile
CANDIDATE_DIR  := $(dir $(CANDIDATE))
CANDIDATE_FILE := $(notdir $(CANDIDATE))
export DOCKER_GID
export STUDENT_ID
COMPOSE    := docker compose -p e4-$(SERVICE)-$(shell echo $(STUDENT_ID) | tr A-Z a-z)

.PHONY: all doctor build test smoke e5 e6 e7 scan shell lock clean

all: doctor build test smoke scan
	@echo "证据目录：$(RUN)"

$(RUN):
	@mkdir -p $(RUN)

.env:
	cp .env.example .env && chmod 600 .env
	@echo "已从 .env.example 生成 .env（权限 600），需要时再填写。"

doctor: | $(RUN)
	python3 scripts/doctor.py --out $(RUN)/env.json

build: .env | $(RUN)
	$(COMPOSE) build --progress=plain 2>&1 | tee $(RUN)/build.log; test $${PIPESTATUS[0]} -eq 0
	docker image inspect $(IMAGE) --format '{"image":"$(IMAGE)","id":"{{.Id}}","arch":"{{.Architecture}}","created":"{{.Created}}"}' | tee $(RUN)/image.json
	$(COMPOSE) run --rm --no-deps $(SERVICE) cat /opt/toolchain.lock | tee $(RUN)/toolchain.lock

test: .env | $(RUN)
	timeout $(TIMEOUT) $(COMPOSE) run --rm -T --interactive=false $(SERVICE) pytest 2>&1 | tee $(RUN)/test.log; test $${PIPESTATUS[0]} -eq 0

smoke: .env | $(RUN)
	timeout $(TIMEOUT) $(COMPOSE) run --rm -T --interactive=false $(SERVICE) python3 -m $(SERVICE) smoke | tee $(RUN)/smoke.json; test $${PIPESTATUS[0]} -eq 0

e5: .env | $(RUN)
	$(COMPOSE) build --progress=plain
	timeout $$(( $(TIMEOUT) + 60 )) $(COMPOSE) run --rm -T --interactive=false --user $$(id -u):$$(id -g) -e HOME=/tmp -v "$$PWD/work:/app/work" $(SERVICE) python3 -m $(SERVICE) e5 --out /app/$(RUN)/e5 --tag e5-draft-broken:$(STUDENT_ID) --build-timeout $(TIMEOUT) | tee $(RUN)/e5-console.log; test $${PIPESTATUS[0]} -eq 0
	@echo "E5 证据目录：$(RUN)/e5"

e6: .env | $(RUN)
	@test -f "$(CANDIDATE)" || { echo "候选不存在：$(CANDIDATE)"; exit 1; }
	$(COMPOSE) build --progress=plain > /dev/null
	timeout $$(( $(TIMEOUT) * 2 + 120 )) $(COMPOSE) run --rm -T --interactive=false --user $$(id -u):$$(id -g) -e HOME=/tmp \
	  -v "$$PWD/work:/app/work" -v "$$PWD/$(CANDIDATE_DIR):/app/candidate:ro" \
	  $(SERVICE) python3 -m $(SERVICE) e6 \
	    --candidate /app/candidate/$(CANDIDATE_FILE) --out /app/$(RUN)/e6 \
	    --expected-output "hello E3" --build-timeout $(TIMEOUT) --tag-prefix e6-draft-$(STUDENT_ID) \
	  | tee $(RUN)/e6-console.log; test $${PIPESTATUS[0]} -eq 0
	python3 scripts/verify_e6_b_evidence.py --run-dir $(RUN)/e6 | tee $(RUN)/e6-verify.json
	@echo "E6 证据目录：$(RUN)/e6"

e7: .env | $(RUN)
	@test -f "$(CANDIDATE)" || { echo "候选不存在：$(CANDIDATE)"; exit 1; }
	$(COMPOSE) build --progress=plain > /dev/null
	python3 scripts/run_e7_b_gate.py --image $(IMAGE) --candidate $(CANDIDATE) --out $(RUN)/e7 --build-timeout $(TIMEOUT) | tee $(RUN)/e7-console.log; test $${PIPESTATUS[0]} -eq 0
	@echo "E7 证据目录：$(RUN)/e7"

scan: | $(RUN)
	python3 scripts/secret_scan.py . --history --image $(IMAGE) | tee $(RUN)/secret-scan.txt; test $${PIPESTATUS[0]} -eq 0

# 以本机账号身份进入容器，并把仓库的 work/ 挂到容器的 /app/work：
# E5/E6/E7 在容器里做的构建、运行记录保存在 /app/work 下，退出容器后仍在 work/ 中
shell: .env
	@mkdir -p work
	$(COMPOSE) run --rm --user $$(id -u):$$(id -g) -e HOME=/tmp -v "$$PWD/work:/app/work" $(SERVICE) bash

# 在固定版本的基础镜像里生成锁文件，不依赖本机是否安装 uv
lock:
	docker run --rm --user $$(id -u):$$(id -g) -e HOME=/tmp -v "$$PWD":/src -w /src $(BASE_IMAGE) sh -c '\
	  python3 -m venv /tmp/v && /tmp/v/bin/pip install -q uv==0.12.19 && \
	  /tmp/v/bin/uv pip compile requirements-dev.in --generate-hashes --python-version 3.13 --python-platform linux -o requirements-dev.lock'

clean:
	-docker image rm $(IMAGE) e4-smoke-broken:latest