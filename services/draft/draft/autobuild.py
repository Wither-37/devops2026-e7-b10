"""E6：候选约束校验、两次构建与同镜像运行验证（B 组 DRAFT MVP）。

流程：
  1. 用 fixtures/draft/Dockerfile.broken 做第一次构建，必须真实失败于 make 缺失；
  2. 校验候选 Dockerfile：FROM 仍按 digest 固定、镜像仓库与标签不变、原有指令顺序不变、只新增 RUN；
  3. 用候选做第二次构建，成功则取镜像 ID；
  4. 用同一镜像 ID 在 --network none 下运行，校验退出码与输出；
  5. 保存两轮日志、镜像 inspect、运行输出、清理记录和 result.json。

本模块只做“构建—验证”，不调用模型，也不自动生成新候选。
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time
import uuid

FROM_PIN = re.compile(r"FROM \S+@sha256:[0-9a-f]{64}")
MAKE_MISSING = re.compile(r"(?:/bin/(?:sh|bash|dash):.*)?\bmake: (?:not found|command not found)")
INFRASTRUCTURE_TERMS = (
    "failed to resolve source metadata",
    "failed to do request",
    "connection reset",
    "no such host",
    "i/o timeout",
    "tls handshake",
)


def instructions(text):
    """把 Dockerfile 折成逻辑指令（合并反斜杠续行，去掉空行和注释）。"""
    result, pending = [], ""
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            pending += stripped[:-1].strip() + " "
        else:
            result.append(" ".join((pending + stripped).split()))
            pending = ""
    if pending:
        raise ValueError("Incomplete line continuation")
    return result


def prepare_candidate(broken, candidate):
    """校验候选只新增 RUN，其余指令与 digest 固定不变；返回第一轮应构建的基线。"""
    original, proposed = instructions(broken), instructions(candidate)
    if not original or not proposed:
        raise ValueError("Empty Dockerfile")
    base, head = original[0], proposed[0]
    if not FROM_PIN.fullmatch(head):
        raise ValueError("Candidate must start with a digest-pinned FROM")
    if head.split("@", 1)[0] != base.split("@", 1)[0]:
        raise ValueError("Candidate changed the original base image")
    if "@sha256:" in base and head.split("@", 1)[1] != base.split("@", 1)[1]:
        raise ValueError("Candidate changed the pinned digest")
    if sum(line.upper().startswith("FROM ") for line in proposed) != 1:
        raise ValueError("Only single-stage candidates are supported")
    baseline = [head, *original[1:]]
    cursor, added = 0, []
    for line in proposed:
        if cursor < len(baseline) and line == baseline[cursor]:
            cursor += 1
        elif line.startswith("RUN "):
            added.append(line)
        else:
            raise ValueError("Candidate changed required project/build/runtime instructions")
    if cursor != len(baseline) or not added:
        raise ValueError("Candidate omitted instructions or supplied no repair")
    return "\n".join(baseline) + "\n"


def execute(argv, stdout, stderr, timeout):
    """运行一条外部命令，stdout/stderr 直接落文件，超时整组杀掉。"""
    with Path(stdout).open("w", encoding="utf-8") as out, Path(stderr).open("w", encoding="utf-8") as err:
        proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True)
        try:
            return proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            raise TimeoutError(f"Docker client command exceeded {timeout}s")


def classify_failure(text):
    """把第一次构建失败归类；只有 MISSING_MAKE 才算复现成功。"""
    if MAKE_MISSING.search(text):
        return "MISSING_MAKE"
    if any(term in text.lower() for term in INFRASTRUCTURE_TERMS):
        return "INFRASTRUCTURE"
    return "OTHER_BUILD_ERROR"


def auto_build(fixture, candidate, output, expected_output="hello E3",
               build_timeout=300, verify_timeout=30, tag_prefix="e6-draft"):
    """两轮构建 + 同镜像运行验证，返回并落盘 result.json。"""
    if os.name != "posix":
        raise ValueError("Run inside the Linux service container")
    fixture, candidate, output = Path(fixture).resolve(), Path(candidate).resolve(), Path(output).resolve()
    if build_timeout <= 0 or verify_timeout <= 0:
        raise ValueError("Timeouts must be positive")
    if not fixture.is_dir() or not candidate.is_file():
        raise ValueError("Fixture or candidate does not exist")
    if output == fixture or fixture in output.parents:
        raise ValueError("Output must be outside fixture")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Use a fresh empty output directory")
    if any(p.is_symlink() for p in fixture.rglob("*")):
        raise ValueError("Symlink fixtures are unsupported")

    text = candidate.read_text(encoding="utf-8")
    baseline = prepare_candidate((fixture / "Dockerfile.broken").read_text(encoding="utf-8"), text)

    output.mkdir(parents=True, exist_ok=True)
    run_id = uuid.uuid4().hex
    report = {
        "status": "RUNNING",
        "detector": "DRAFT_E6_AUTOBUILD",
        "trace_id": f"e6-b-{run_id}",
        "candidate_source": "Manual model response replayed from E5; no model/API call in this command",
        "candidate_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "attempts": [],
    }
    started = time.monotonic()
    cid_path = output / "verify-container-id.txt"

    try:
        project = output / "project"
        shutil.copytree(
            fixture,
            project,
            ignore=shutil.ignore_patterns(".git", ".env", ".env.*", "work", "__pycache__", "Dockerfile.reference"),
        )
        report["input_sha256"] = {
            p.relative_to(project).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(project.rglob("*")) if p.is_file()
        }

        for number, dockerfile in ((1, baseline), (2, text)):
            iteration = output / f"iter-{number:02d}"
            iteration.mkdir()
            path = iteration / "Dockerfile"
            path.write_text(dockerfile, encoding="utf-8")
            tag = f"{tag_prefix}:{run_id}-{number}"
            command = ["docker", "build", "--progress=plain", "-f", str(path), "-t", tag, str(project)]
            attempt = {"iteration": number, "tag": tag, "command": command, "dockerfile_sha256": hashlib.sha256(dockerfile.encode("utf-8")).hexdigest()}
            report["attempts"].append(attempt)
            code = execute(command, iteration / "build-stdout.log", iteration / "build-stderr.log", build_timeout)
            attempt["build_exit_code"] = code
            if number == 1:
                logs = (iteration / "build-stdout.log").read_text() + (iteration / "build-stderr.log").read_text()
                attempt["failure_class"] = classify_failure(logs)
                if code == 0 or attempt["failure_class"] != "MISSING_MAKE":
                    raise ValueError("Baseline did not reproduce missing make; infrastructure errors do not count")
                continue
            if code != 0:
                raise ValueError("Repair candidate build failed; inspect iter-02 logs")
            inspect_path = iteration / "image-inspect.json"
            code = execute(["docker", "image", "inspect", tag], inspect_path, iteration / "inspect-stderr.log", 30)
            if code != 0:
                raise ValueError("Cannot inspect built image")
            image_id = json.loads(inspect_path.read_text(encoding="utf-8"))[0]["Id"]
            attempt["image_id"] = image_id
            verify = [
                "docker", "run", "--rm", "--network", "none", "--cpus", "1", "--memory", "128m",
                "--pids-limit", "64", "--cidfile", str(cid_path), image_id,
            ]
            code = execute(verify, output / "verify.log", output / "verify-stderr.log", verify_timeout)
            actual = (output / "verify.log").read_text(encoding="utf-8")
            report["verification"] = {
                "command": verify,
                "exit_code": code,
                "expected_output": expected_output,
                "actual_output": actual,
                "output_matches": actual.rstrip("\r\n") == expected_output,
            }
            if code != 0 or not report["verification"]["output_matches"]:
                raise ValueError("Program verification failed: nonzero exit or unexpected output")

        report["status"] = "SUCCEEDED"
    except TimeoutError as exc:
        report.update(status="TIMED_OUT", error=str(exc))
    except (ValueError, OSError, KeyError, IndexError) as exc:
        report.update(status="FAILED", error=str(exc))
    finally:
        if cid_path.exists():
            cid = cid_path.read_text(encoding="utf-8").strip()
            if re.fullmatch(r"[0-9a-f]{64}", cid):
                try:
                    execute(["docker", "rm", "-f", cid], output / "cleanup.log", output / "cleanup-stderr.log", 15)
                except (OSError, TimeoutError):
                    report["cleanup_warning"] = "Container cleanup did not finish; check saved container ID"
        report["elapsed_ms"] = round((time.monotonic() - started) * 1000)
        (output / "result.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report