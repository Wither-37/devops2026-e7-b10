"""E5 DRAFT reproduction: preserve a real failed build and prepare two prompts."""

import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


KEYWORDS = (
    "error",
    "unknown",
    "missing",
    "no such file or directory",
    "failed to execute",
    "execution failed",
    "file not found",
    "not specified",
    "unable to locate package",
    "no matching distribution found for",
)


def _write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _prepare_prompts(iteration, project, log, build_exit_code):
    lines = log.splitlines()
    localization = {
        "provenance": "SCRIPT_FROM_ACTUAL_BUILD_LOG",
        "build_exit_code": build_exit_code,
        "build_log": "build-retry.log",
        "keyword_matches": [
            {
                "line": number,
                "text": line,
                "keywords": [keyword for keyword in KEYWORDS if keyword in line.lower()],
            }
            for number, line in enumerate(lines, 1)
            if any(keyword in line.lower() for keyword in KEYWORDS)
        ],
        "root_cause_lines": [
            {"line": number, "text": line}
            for number, line in enumerate(lines, 1)
            if "make: not found" in line
        ],
        "note": (
            "The root-cause rule is specific to this teaching fixture. "
            "The prompts are teaching adaptations, not verbatim paper templates."
        ),
    }
    _write_json(iteration / "error-localization.json", localization)

    dockerfile = (iteration / "Dockerfile").read_text(encoding="utf-8").rstrip()
    readme = (project / "README.md").read_text(encoding="utf-8").rstrip()
    instruction = (
        "Repair the failed Dockerfile using the actual build evidence.\n"
        "Preserve the exact pinned FROM image and digest, project files, WORKDIR, "
        "build command and final program command. Install necessary build dependencies.\n"
        "Do not bypass the build, suppress failure, or replace the program with a printed answer.\n"
        "Return only one complete Dockerfile in a fenced Dockerfile code block.\n"
        "The candidate will undergo a real build and program verification.\n"
    )
    inputs = (
        "\nFailed Dockerfile:\n```dockerfile\n"
        + dockerfile
        + "\n```\n\nLast up to 50 lines of the actual build log:\n```text\n"
        + "\n".join(lines[-50:])
        + "\n```\n"
    )
    (iteration / "prompt-error-driven.txt").write_text(instruction + inputs, encoding="utf-8")
    (iteration / "prompt-context-driven.txt").write_text(
        instruction + "\nProject README context:\n```text\n" + readme + "\n```\n" + inputs,
        encoding="utf-8",
    )


def reproduce(fixture, output, tag, build_timeout=600):
    fixture = Path(fixture)
    output = Path(output)
    project = output / "project"
    iteration = output / "iter-01"
    project.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(fixture, project, ignore=shutil.ignore_patterns("Dockerfile.reference"))
    iteration.mkdir()
    shutil.copyfile(project / "Dockerfile.broken", iteration / "Dockerfile")

    command = [
        "docker",
        "build",
        "--progress=plain",
        "-f",
        str(iteration / "Dockerfile"),
        "-t",
        tag,
        str(project),
    ]
    started_at = datetime.now(timezone.utc).isoformat()
    try:
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=build_timeout,
        )
        build_exit_code = completed.returncode
        log = completed.stdout
    except subprocess.TimeoutExpired as exc:
        build_exit_code = 124
        log = exc.stdout or ""
        if isinstance(log, bytes):
            log = log.decode("utf-8", errors="replace")

    (iteration / "build-retry.log").write_text(log, encoding="utf-8")
    passed = build_exit_code not in (0, 124) and "make: not found" in log
    result = {
        "stage": "E5",
        "track": "B",
        "method": "DRAFT",
        "started_at": started_at,
        "command": command,
        "build_exit_code": build_exit_code,
        "expected_failure": "make: not found",
        "passed": passed,
    }
    _write_json(iteration / "result-retry.json", result)
    if passed:
        _prepare_prompts(iteration, project, log, build_exit_code)
    return result
