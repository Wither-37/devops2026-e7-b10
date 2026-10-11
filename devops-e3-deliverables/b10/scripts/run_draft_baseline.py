from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path


B10_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = B10_ROOT / "fixtures" / "draft"
BROKEN_IMAGE = "nju-e3-b10-draft-broken:local"
REFERENCE_IMAGE = "nju-e3-b10-draft-reference:local"


def run(command: list[str], log_path: Path) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, cwd=B10_ROOT, text=True, capture_output=True)
    log_path.write_text(result.stdout + result.stderr, encoding="utf-8")
    return result


def main() -> int:
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    evidence = B10_ROOT / "evidence" / f"draft-{run_id}"
    evidence.mkdir(parents=True)
    commands: list[dict[str, object]] = []

    docker_version = run(["docker", "version"], evidence / "docker-version.log")
    commands.append({"name": "docker-version", "exit_code": docker_version.returncode})
    if docker_version.returncode != 0:
        raise RuntimeError("Docker Engine 不可用")

    broken = run(
        [
            "docker",
            "build",
            "-f",
            str(FIXTURE / "Dockerfile.broken"),
            "-t",
            BROKEN_IMAGE,
            str(FIXTURE),
        ],
        evidence / "broken-build.log",
    )
    commands.append({"name": "broken-build", "exit_code": broken.returncode})
    broken_output = broken.stdout + broken.stderr
    if broken.returncode == 0 or "make: not found" not in broken_output:
        raise RuntimeError("失败候选没有因缺少 make 而失败")

    reference_build = run(
        [
            "docker",
            "build",
            "-f",
            str(FIXTURE / "Dockerfile.reference"),
            "-t",
            REFERENCE_IMAGE,
            str(FIXTURE),
        ],
        evidence / "reference-build.log",
    )
    commands.append({"name": "reference-build", "exit_code": reference_build.returncode})
    if reference_build.returncode != 0:
        raise RuntimeError("参考镜像构建失败")

    reference_run = run(
        ["docker", "run", "--rm", REFERENCE_IMAGE],
        evidence / "reference-run.log",
    )
    commands.append({"name": "reference-run", "exit_code": reference_run.returncode})
    if reference_run.returncode != 0 or reference_run.stdout.strip() != "hello E3":
        raise RuntimeError("参考镜像没有输出 hello E3")

    image_inspect = run(
        ["docker", "image", "inspect", REFERENCE_IMAGE],
        evidence / "reference-image.json",
    )
    commands.append({"name": "reference-image-inspect", "exit_code": image_inspect.returncode})
    if image_inspect.returncode != 0:
        raise RuntimeError("无法读取参考镜像信息")

    (evidence / "commands.json").write_text(
        json.dumps(commands, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (evidence / "status.json").write_text(
        json.dumps(
            {
                "status": "PASSED",
                "broken_build": {"exit_code": broken.returncode, "reason": "make: not found"},
                "reference_build": {"exit_code": reference_build.returncode},
                "reference_run": {"exit_code": reference_run.returncode, "stdout": "hello E3"},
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

