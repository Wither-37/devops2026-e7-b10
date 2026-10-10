#!/usr/bin/env python3
"""Independently rebuild the exact archived C0/C1/C2 history."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    bundle = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "evidence/20261009-175307-177907/baseline.bundle"
    run_id = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y%m%d-%H%M%S-%f")
    evidence = ROOT / "evidence" / f"replay-{run_id}"
    repo = ROOT / "work" / f"replay-{run_id}"
    evidence.mkdir(parents=True)
    repo.parent.mkdir(parents=True, exist_ok=True)
    commands, checks, commits = [], [], {}

    def run(argv, cwd=ROOT):
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
        commands.append(dict(argv=argv, cwd=str(cwd), exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr))
        (evidence / "commands.json").write_text(json.dumps(commands, ensure_ascii=False, indent=2) + "\n")
        if p.returncode:
            raise RuntimeError(f"{argv} exited {p.returncode}: {p.stderr}")
        return p.stdout.strip()

    def check(name, actual, expected):
        checks.append(dict(name=name, actual=actual, expected=expected, passed=actual == expected))
        if actual != expected:
            raise AssertionError(f"{name}: {actual!r} != {expected!r}")

    status = {"status": "RUNNING", "source_bundle": str(bundle), "detector_executed": False}
    try:
        run(["git", "clone", str(bundle), str(repo)])
        for label, output in (("C0", "10"), ("C1", "12")):
            run(["git", "switch", "--detach", label], repo)
            commits[label] = run(["git", "rev-parse", "HEAD"], repo)
            run(["make", "clean"], repo)
            run(["make"], repo)
            check(f"{label} clean output", run(["./app"], repo), output)
        run(["git", "switch", "--detach", "C2"], repo)
        commits["C2"] = run(["git", "rev-parse", "HEAD"], repo)
        check("C2 changed files", run(["git", "diff", "--name-only", "C1", "C2"], repo), "Makefile")
        run(["make"], repo)
        check("C2 incremental output", run(["./app"], repo), "12")
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C2 clean output", run(["./app"], repo), "19")
        check("working tree", run(["git", "status", "--porcelain"], repo), "")
        status.update(status="PASSED", checks_passed=len(checks), commits=commits)
    except Exception as exc:
        status.update(status="FAILED", error=str(exc))
    (evidence / "observations.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n")
    (evidence / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n")
    print(f"EVIDENCE_DIR={evidence}\nSTATUS={status['status']}")
    return 0 if status["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
