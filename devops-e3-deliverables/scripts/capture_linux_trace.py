#!/usr/bin/env python3
"""Capture raw file/process traces on Linux; does not infer dependencies."""
import datetime as dt
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if platform.system() != "Linux":
        print("需要 Linux 环境；macOS 上不生成 Linux 跟踪证据。", file=sys.stderr)
        return 1
    run_id = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y%m%d-%H%M%S-%f")
    evidence = ROOT / "evidence" / f"linux-{run_id}"
    work = ROOT / "work" / f"linux-{run_id}"
    evidence.mkdir(parents=True)
    shutil.copytree(ROOT / "fixtures/md-rd", work)
    commands = []
    status = {"status": "RUNNING", "provenance": "RAW_LINUX_TRACE", "detector_executed": False}
    try:
        for argv in (["uname", "-a"], ["strace", "--version"], ["make", "--version"], ["cc", "--version"],
                     ["make", "clean"], ["strace", "-ff", "-o", str(evidence / "trace.log"),
                     "-e", "trace=%file,%process", "make"], ["./app"], ["make", "-pn"]):
            p = subprocess.run(argv, cwd=work, capture_output=True, text=True)
            commands.append({"argv": argv, "cwd": str(work), "exit_code": p.returncode,
                             "stdout": p.stdout, "stderr": p.stderr})
            (evidence / "commands.json").write_text(json.dumps(commands, ensure_ascii=False, indent=2) + "\n")
            if p.returncode:
                raise RuntimeError(f"{argv} exited {p.returncode}")
            if argv == ["./app"] and p.stdout.strip() != "1":
                raise RuntimeError(f"Unexpected sample output: {p.stdout!r}")
        matches = []
        for path in sorted(evidence.glob("trace.log*")):
            matches.extend(f"{path.name}: {line}" for line in path.read_text().splitlines() if "config.h" in line)
        (evidence / "config-h-access.txt").write_text("\n".join(matches) + "\n")
        if not matches:
            raise RuntimeError("No config.h access found in raw trace")
        shutil.copytree(ROOT / "fixtures/md-rd", evidence / "source")
        status.update(status="CAPTURED", note="Raw accesses only; no dependency inference or MD/RD detection")
    except Exception as exc:
        status.update(status="FAILED", error=str(exc))
    (evidence / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n")
    print(f"EVIDENCE_DIR={evidence}\nSTATUS={status['status']}")
    return 0 if status["status"] == "CAPTURED" else 1


if __name__ == "__main__":
    sys.exit(main())
