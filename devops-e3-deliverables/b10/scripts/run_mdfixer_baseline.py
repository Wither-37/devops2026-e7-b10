from __future__ import annotations

import json
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path


B10_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = B10_ROOT.parents[1]
FIXTURE = B10_ROOT / "fixtures" / "mdfixer"
IMAGE = "nju-e3-b10-draft-reference:local"


def run(command: list[str], cwd: Path, log_path: Path) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    output = result.stdout + result.stderr
    log_path.write_text(output, encoding="utf-8")
    return result


def last_line(output: str) -> str:
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    return lines[-1] if lines else ""


def docker_run(work_dir: Path, shell_command: str, log_path: Path) -> subprocess.CompletedProcess[str]:
    mount = f"{work_dir.resolve()}:/work"
    return run(
        ["docker", "run", "--rm", "-v", mount, "-w", "/work", IMAGE, "sh", "-lc", shell_command],
        B10_ROOT,
        log_path,
    )


def prepare_work(destination: Path) -> None:
    destination.mkdir(parents=True)
    for name in ["main.c", "config.h", "unused.h"]:
        shutil.copy2(FIXTURE / name, destination / name)
    shutil.copy2(FIXTURE / "Makefile.before", destination / "Makefile")


def git_apply(work_dir: Path, patch: Path, check: bool, log_path: Path) -> subprocess.CompletedProcess[str]:
    directory = work_dir.relative_to(REPO_ROOT).as_posix()
    command = ["git", "apply"]
    if check:
        command.append("--check")
    command.extend([f"--directory={directory}", str(patch)])
    return run(command, REPO_ROOT, log_path)


def verify_additional_style(
    style: str,
    work_root: Path,
    evidence: Path,
    commands: list[dict[str, object]],
) -> None:
    style_fixture = FIXTURE / "styles" / style
    style_work = work_root / f"style-{style}"
    prepare_work(style_work)
    shutil.copy2(style_fixture / "Makefile.before", style_work / "Makefile")

    before_clean = docker_run(
        style_work,
        "make clean && make && ./app",
        evidence / f"style-{style}-before-clean.log",
    )
    commands.append({"name": f"style-{style}-before-clean", "exit_code": before_clean.returncode})
    if before_clean.returncode != 0 or last_line(before_clean.stdout + before_clean.stderr) != "1":
        raise RuntimeError(f"{style} 风格修复前完整构建没有输出 1")

    time.sleep(1.1)
    (style_work / "config.h").write_text("#define VALUE 2\n", encoding="utf-8")
    before_incremental = docker_run(
        style_work,
        "make && ./app",
        evidence / f"style-{style}-before-incremental.log",
    )
    commands.append({"name": f"style-{style}-before-incremental", "exit_code": before_incremental.returncode})
    if before_incremental.returncode != 0 or last_line(before_incremental.stdout + before_incremental.stderr) != "1":
        raise RuntimeError(f"{style} 风格修复前增量构建没有保留旧值 1")

    patch_apply = git_apply(
        style_work,
        style_fixture / "reference.patch",
        False,
        evidence / f"style-{style}-patch-apply.log",
    )
    commands.append({"name": f"style-{style}-patch-apply", "exit_code": patch_apply.returncode})
    if patch_apply.returncode != 0:
        raise RuntimeError(f"{style} 风格参考 Patch 应用失败")

    after_clean = docker_run(
        style_work,
        "make clean && make && ./app",
        evidence / f"style-{style}-after-clean.log",
    )
    commands.append({"name": f"style-{style}-after-clean", "exit_code": after_clean.returncode})
    if after_clean.returncode != 0 or last_line(after_clean.stdout + after_clean.stderr) != "2":
        raise RuntimeError(f"{style} 风格修复后完整构建没有输出 2")

    time.sleep(1.1)
    (style_work / "config.h").write_text("#define VALUE 3\n", encoding="utf-8")
    after_incremental = docker_run(
        style_work,
        "make && ./app",
        evidence / f"style-{style}-after-incremental.log",
    )
    commands.append({"name": f"style-{style}-after-incremental", "exit_code": after_incremental.returncode})
    if after_incremental.returncode != 0 or last_line(after_incremental.stdout + after_incremental.stderr) != "3":
        raise RuntimeError(f"{style} 风格修复后增量构建没有输出新值 3")

    shutil.copytree(style_work, evidence / f"style-{style}-final")


def main() -> int:
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    work_root = B10_ROOT / "work" / run_id
    evidence = B10_ROOT / "evidence" / f"mdfixer-{run_id}"
    evidence.mkdir(parents=True)

    commands: list[dict[str, object]] = []

    reference_work = work_root / "reference"
    prepare_work(reference_work)

    before_clean = docker_run(reference_work, "make clean && make && ./app", evidence / "before-clean.log")
    commands.append({"name": "before-clean", "exit_code": before_clean.returncode})
    if before_clean.returncode != 0 or last_line(before_clean.stdout + before_clean.stderr) != "1":
        raise RuntimeError("修复前完整构建没有输出 1")

    time.sleep(1.1)
    (reference_work / "config.h").write_text("#define VALUE 2\n", encoding="utf-8")
    before_incremental = docker_run(reference_work, "make && ./app", evidence / "before-incremental.log")
    commands.append({"name": "before-incremental", "exit_code": before_incremental.returncode})
    if before_incremental.returncode != 0 or last_line(before_incremental.stdout + before_incremental.stderr) != "1":
        raise RuntimeError("修复前增量构建没有保留旧值 1")

    patch_check = git_apply(
        reference_work,
        FIXTURE / "reference.patch",
        True,
        evidence / "reference-patch-check.log",
    )
    commands.append({"name": "reference-patch-check", "exit_code": patch_check.returncode})
    if patch_check.returncode != 0:
        raise RuntimeError("参考 Patch 无法应用")

    patch_apply = git_apply(
        reference_work,
        FIXTURE / "reference.patch",
        False,
        evidence / "reference-patch-apply.log",
    )
    commands.append({"name": "reference-patch-apply", "exit_code": patch_apply.returncode})
    if patch_apply.returncode != 0:
        raise RuntimeError("参考 Patch 应用失败")

    after_clean = docker_run(reference_work, "make clean && make && ./app", evidence / "after-clean.log")
    commands.append({"name": "after-clean", "exit_code": after_clean.returncode})
    if after_clean.returncode != 0 or last_line(after_clean.stdout + after_clean.stderr) != "2":
        raise RuntimeError("修复后完整构建没有输出 2")

    time.sleep(1.1)
    (reference_work / "config.h").write_text("#define VALUE 3\n", encoding="utf-8")
    after_incremental = docker_run(reference_work, "make && ./app", evidence / "after-incremental.log")
    commands.append({"name": "after-incremental", "exit_code": after_incremental.returncode})
    if after_incremental.returncode != 0 or last_line(after_incremental.stdout + after_incremental.stderr) != "3":
        raise RuntimeError("修复后增量构建没有输出新值 3")

    invalid_work = work_root / "invalid"
    prepare_work(invalid_work)
    invalid_apply = git_apply(
        invalid_work,
        FIXTURE / "invalid.patch",
        False,
        evidence / "invalid-patch-apply.log",
    )
    commands.append({"name": "invalid-patch-apply", "exit_code": invalid_apply.returncode})
    if invalid_apply.returncode != 0:
        raise RuntimeError("无效候选无法进入验证阶段")

    invalid_build = docker_run(invalid_work, "make clean && make", evidence / "invalid-build.log")
    commands.append({"name": "invalid-build", "exit_code": invalid_build.returncode})
    invalid_output = invalid_build.stdout + invalid_build.stderr
    if invalid_build.returncode == 0 or "missing.h" not in invalid_output:
        raise RuntimeError("无效候选没有因 missing.h 被拒绝")

    shutil.copy2(FIXTURE / "Makefile.before", invalid_work / "Makefile")
    restored = docker_run(invalid_work, "make clean && make && ./app", evidence / "restored-build.log")
    commands.append({"name": "restored-build", "exit_code": restored.returncode})
    if restored.returncode != 0 or last_line(restored.stdout + restored.stderr) != "1":
        raise RuntimeError("恢复原 Makefile 后没有输出 1")

    for style in ["macro", "hybrid", "implicit"]:
        verify_additional_style(style, work_root, evidence, commands)

    shutil.copytree(reference_work, evidence / "reference-final")
    shutil.copytree(invalid_work, evidence / "invalid-restored")
    (evidence / "commands.json").write_text(
        json.dumps(commands, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence / "status.json").write_text(
        json.dumps(
            {
                "status": "PASSED",
                "image": IMAGE,
                "observations": {
                    "before_incremental": "1",
                    "after_clean": "2",
                    "after_incremental": "3",
                    "invalid_candidate": "REJECTED",
                    "restored_output": "1",
                    "declaration_styles": {
                        "target": "PASSED",
                        "macro": "PASSED",
                        "hybrid": "PASSED",
                        "implicit": "PASSED"
                    },
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"EVIDENCE_DIR={evidence}")
    print("STATUS=PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
