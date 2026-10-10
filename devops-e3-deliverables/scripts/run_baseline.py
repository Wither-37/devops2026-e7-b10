#!/usr/bin/env python3
"""Run real Make behavior checks and retain local Git history and evidence."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    run_id = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y%m%d-%H%M%S-%f")
    work = ROOT / "work" / run_id
    evidence = ROOT / "evidence" / run_id
    work.mkdir(parents=True)
    evidence.mkdir(parents=True)
    commands, checks, commits = [], [], {}
    # Isolate these samples from user Make flags, compiler overrides and Git worktree overrides.
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("GIT_") or key in {"MAKEFLAGS", "MFLAGS", "MAKELEVEL", "CC", "CFLAGS", "CPPFLAGS", "LDFLAGS"}:
            env.pop(key)
    env.update(LC_ALL="C", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def run(argv, cwd=work):
        started = time.monotonic()
        try:
            p = subprocess.run(argv, cwd=cwd, env=env, text=True, capture_output=True)
            code, stdout, stderr = p.returncode, p.stdout, p.stderr
        except OSError as exc:
            code, stdout, stderr = 127, "", str(exc)
        record = dict(argv=argv, cwd=str(cwd), exit_code=code, stdout=stdout,
                      stderr=stderr, seconds=round(time.monotonic() - started, 6))
        commands.append(record)
        save(evidence / "commands.json", commands)
        if code:
            raise RuntimeError(f"Command failed ({code}): {argv}: {stderr}")
        return stdout

    def check(name, actual, expected):
        ok = actual == expected
        checks.append(dict(name=name, actual=actual, expected=expected, passed=ok))
        save(evidence / "observations.json", checks)
        if not ok:
            raise AssertionError(f"{name}: expected {expected!r}, observed {actual!r}")

    def edit_newer(path, content, target):
        # Make 3.81 uses whole-second timestamps. Wait until a real edit can be later.
        deadline = time.monotonic() + 5
        while int(time.time()) <= int(target.stat().st_mtime):
            if time.monotonic() > deadline:
                raise RuntimeError("Clock did not advance beyond build product timestamp")
            time.sleep(0.1)
        path.write_text(content)
        if int(path.stat().st_mtime) <= int(target.stat().st_mtime):
            raise RuntimeError("Edited file timestamp is not later than main.o")

    status = dict(status="RUNNING", run_id=run_id, work_dir=str(work),
                  evidence_dir=str(evidence), provenance="LOCAL_BUILD_OBSERVATION",
                  detector_executed=False, linux_trace="NOT_RUN")
    save(evidence / "status.json", status)
    try:
        versions = {tool: run([tool, "--version"]) for tool in ("git", "make", "cc", "python3")}
        save(evidence / "environment.json", dict(os=platform.platform(), architecture=platform.machine(),
              versions=versions, build_target="app", locale="C", source="course-derived synthetic fixture"))
        shutil.copy2(ROOT / "fixtures/oracle.json", evidence / "oracle.json")
        md = work / "md-rd"
        shutil.copytree(ROOT / "fixtures/md-rd", md)
        run(["make"], md)
        check("MD initial output", run(["./app"], md).strip(), "1")
        edit_newer(md / "config.h", "#define VALUE 2\n", md / "main.o")
        run(["make"], md)
        check("MD incremental stale output", run(["./app"], md).strip(), "1")
        run(["make", "clean"], md)
        run(["make"], md)
        check("MD clean fresh output", run(["./app"], md).strip(), "2")
        edit_newer(md / "unused.h", "/* still unused; edited for RD verification */\n", md / "main.o")
        rd_log = run(["make"], md)
        check("RD unnecessary compilation", "-c main.c -o main.o" in rd_log, True)
        check("RD unchanged program output", run(["./app"], md).strip(), "2")
        run(["make", "-pn"], md)
        shutil.copytree(md, evidence / "md-rd-source", ignore=shutil.ignore_patterns("app", "main.o"))

        repo = work / "commits"
        shutil.copytree(ROOT / "fixtures/commits/C0", repo)
        (repo / ".gitignore").write_text("app\nmain.o\n")
        run(["git", "init", "-b", "baseline"], repo)
        run(["git", "config", "user.name", "ZengYY1117"], repo)
        run(["git", "config", "user.email", "ZengYY1117@noreply.gitcode.com"], repo)

        def commit(label):
            run(["git", "add", "."], repo)
            run(["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                 "commit", "-m", f"{label}: E3 course baseline"], repo)
            run(["git", "tag", label], repo)
            sha = run(["git", "rev-parse", "HEAD"], repo).strip()
            commits[label] = dict(sha=sha, parent=run(["git", "show", "-s", "--format=%P", "HEAD"], repo).strip())
            save(evidence / "commits.json", commits)
            snapshot = evidence / "snapshots" / label
            snapshot.mkdir(parents=True)
            for file in run(["git", "ls-files"], repo).splitlines():
                shutil.copy2(repo / file, snapshot / file)
            return sha

        commit("C0")
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C0 clean output", run(["./app"], repo).strip(), "10")
        for file in (ROOT / "fixtures/commits/C1").iterdir():
            shutil.copy2(file, repo / file.name)
        commit("C1")
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C1 clean output", run(["./app"], repo).strip(), "12")
        c1_command = run(["make", "-n", "-B", "main.o"], repo).strip()
        edit_newer(repo / "feature.h", "#define FEATURE 3\n", repo / "main.o")
        run(["make"], repo)
        check("C1 changed feature header stale output", run(["./app"], repo).strip(), "12")
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C1 changed feature header clean output", run(["./app"], repo).strip(), "13")
        # Restore C1 source and products before the C2 command-only comparison.
        run(["git", "restore", "feature.h"], repo)
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C1 restored output", run(["./app"], repo).strip(), "12")
        shutil.copy2(ROOT / "fixtures/commits/C2/Makefile", repo / "Makefile")
        commit("C2")
        check("C2 changed files", run(["git", "diff", "--name-only", "C1", "C2"], repo).splitlines(), ["Makefile"])
        c2_command = run(["make", "-n", "-B", "main.o"], repo).strip()
        check("C2 compile flag change", c2_command, c1_command.replace("-O0", "-O0 -DMODE=7"))
        save(evidence / "compile-commands.json", {"C1": c1_command, "C2": c2_command})
        run(["make"], repo)
        check("C2 incremental stale output", run(["./app"], repo).strip(), "12")
        run(["make", "clean"], repo)
        run(["make"], repo)
        check("C2 clean output", run(["./app"], repo).strip(), "19")
        check("sample working tree clean", run(["git", "status", "--porcelain"], repo).strip(), "")
        for label in commits:
            check(f"{label} real commit", run(["git", "cat-file", "-t", commits[label]["sha"]], repo).strip(), "commit")
        run(["git", "bundle", "create", str(evidence / "baseline.bundle"), "--all"], repo)
        run(["git", "bundle", "verify", str(evidence / "baseline.bundle")], repo)
        (evidence / "history.patch").write_text(run(["git", "log", "--reverse", "-p", "--format=fuller"], repo))
        status.update(status="PASSED", checks_passed=len(checks), note="Real local build observations; not detector accuracy or Linux tracing")
    except Exception as exc:
        status.update(status="FAILED", error=str(exc), checks_passed=sum(c["passed"] for c in checks))
    finally:
        save(evidence / "status.json", status)
        files = sorted(p for p in evidence.rglob("*") if p.is_file() and p.name != "sha256.json")
        save(evidence / "sha256.json", {str(p.relative_to(evidence)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
        print(f"EVIDENCE_DIR={evidence}")
        print(f"STATUS={status['status']} CHECKS_PASSED={status['checks_passed']}")
        if status["status"] == "FAILED":
            print(status["error"], file=sys.stderr)
    return 0 if status["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
