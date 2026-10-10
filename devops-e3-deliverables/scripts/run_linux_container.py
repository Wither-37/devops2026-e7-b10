#!/usr/bin/env python3
"""Build a local Linux lab, execute checks without network, and retain all logs."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    run_id = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y%m%d-%H%M%S-%f")
    evidence = ROOT / "evidence" / f"docker-{run_id}"
    evidence.mkdir(parents=True)
    name = f"e3-a10-zengyy-{run_id}"
    image = f"nju-e3-a10:{run_id}"
    commands = []
    created, copied = False, False
    status = dict(status="RUNNING", container=name, image=image, evidence_dir=str(evidence))

    def run(argv, log_name, required=True):
        print(f"RUN {log_name}: {' '.join(argv)}", flush=True)
        with (evidence / log_name).open("w") as stream:
            p = subprocess.run(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, text=True)
        commands.append(dict(argv=argv, cwd=str(ROOT), exit_code=p.returncode, log=log_name))
        (evidence / "commands.json").write_text(json.dumps(commands, ensure_ascii=False, indent=2) + "\n")
        if required and p.returncode:
            raise RuntimeError(f"{log_name}: exited {p.returncode}; see retained log")
        return p.returncode

    try:
        run(["docker", "version"], "docker-version.log")
        run(["docker", "build", "--progress=plain", "-f", "Dockerfile.lab", "-t", image, "."], "image-build.log")
        run(["docker", "image", "inspect", image], "image-inspect.json")
        run(["docker", "create", "--name", name, "--network", "none", "--cpus", "2", "--memory", "1g", image], "container-create.log")
        created = True
        execution_exit = run(["docker", "start", "-a", name], "container-run.log", required=False)
        run(["docker", "inspect", name], "container-inspect.json")
        # Copy before reporting execution failure so partial Linux evidence survives.
        run(["docker", "cp", f"{name}:/lab/evidence", str(evidence / "linux-evidence")], "copy-evidence.log")
        copied = True
        if execution_exit:
            raise RuntimeError(f"Linux checks exited {execution_exit}")
        inner = list((evidence / "linux-evidence").glob("*/status.json"))
        states = [json.loads(p.read_text()) for p in inner]
        if len(states) != 3 or sorted(s["status"] for s in states) != ["CAPTURED", "PASSED", "PASSED"]:
            raise RuntimeError(f"Unexpected inner results: {states}")
        status.update(status="PASSED", linux_results=[str(p.relative_to(evidence)) for p in inner])
    except Exception as exc:
        status.update(status="FAILED", error=str(exc))
    finally:
        # Only remove this script's completed container after evidence has been copied.
        if created and copied:
            run(["docker", "rm", name], "container-remove.log", required=False)
        status.update(evidence_copied=copied)
        (evidence / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n")
        print(f"EVIDENCE_DIR={evidence}\nSTATUS={status['status']}", flush=True)
    return 0 if status["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
