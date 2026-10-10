#!/usr/bin/env python3
"""Validate independent evidence, oracle consistency, and retained checksums."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    checks = 0

    def check(condition, message):
        nonlocal checks
        if not condition:
            raise AssertionError(message)
        checks += 1

    def read(path):
        return json.loads(path.read_text())

    try:
        graphs = read(ROOT / "fixtures/expected-graphs.json")
        oracle = read(ROOT / "fixtures/oracle.json")
        changes = read(ROOT / "fixtures/expected-changes.json")
        for doc in (graphs, oracle, changes):
            check(doc["provenance"] == "INSTRUCTOR_ORACLE", "Manual provenance missing")
        for label in ("md-rd", "C0", "C1", "C2"):
            actual = {tuple(e) for e in graphs[label]["actual_edges"]}
            declared = {tuple(e) for e in graphs[label]["declared_edges"]}
            findings = oracle["md_rd"] if label == "md-rd" else oracle["commits"][label]["findings"]
            expected = {(f["type"], f["target"], f["dependency"]) for f in findings}
            derived = {("MISSING", *e) for e in actual - declared} | {("REDUNDANT", *e) for e in declared - actual}
            check(derived == expected, f"{label}: oracle/graph mismatch")
        for old, new in (("C0", "C1"), ("C1", "C2")):
            delta = changes[f"{old}_to_{new}"]
            old_edges = {tuple(e) for e in graphs[old]["actual_edges"]}
            new_edges = {tuple(e) for e in graphs[new]["actual_edges"]}
            check(new_edges - old_edges == {tuple(e) for e in delta["actual_edges_added"]}, "Added graph edges mismatch")
            check(old_edges - new_edges == {tuple(e) for e in delta["actual_edges_removed"]}, "Removed graph edges mismatch")
            old_findings = {(f["type"], f["target"], f["dependency"]) for f in oracle["commits"][old]["findings"]}
            new_findings = {(f["type"], f["target"], f["dependency"]) for f in oracle["commits"][new]["findings"]}
            for field, expected in (("findings_added", new_findings - old_findings), ("findings_removed", old_findings - new_findings)):
                check({(f["type"], f["target"], f["dependency"]) for f in delta[field]} == expected, field)
        canonical = read(ROOT / "evidence/20261009-175307-177907/commits.json")
        check(canonical["C1"]["parent"] == canonical["C0"]["sha"], "C1 parent mismatch")
        check(canonical["C2"]["parent"] == canonical["C1"]["sha"], "C2 parent mismatch")
        for label in canonical:
            sha = canonical[label]["sha"]
            check(len(sha) == 40 and all(c in "0123456789abcdef" for c in sha), "Invalid SHA")
        passed_baselines, linux_traces, linux_docker = 0, 0, 0
        for path in sorted((ROOT / "evidence").rglob("status.json")):
            result = read(path)
            if result["status"] == "FAILED":
                print(f"Retained failure: {path.relative_to(ROOT)}", file=sys.stderr)
                continue
            observations = path.parent / "observations.json"
            if observations.exists():
                records = read(observations)
                check(all(r["passed"] for r in records), f"Failed observation in {path}")
                check(result.get("checks_passed") == len(records), f"Incorrect count in {path}")
                if len(records) == 18:
                    passed_baselines += 1
                if "commits" in result:
                    check(result["commits"] == {k: v["sha"] for k, v in canonical.items()}, "Replayed SHA differs from canonical history")
            if result["status"] == "CAPTURED":
                check(result["provenance"] == "RAW_LINUX_TRACE", "Trace provenance mismatch")
                check(bool(list(path.parent.glob("trace.log*"))), "Missing raw trace")
                check((path.parent / "config-h-access.txt").stat().st_size > 0, "Missing config.h access")
                linux_traces += 1
            if "linux_results" in result:
                check(result["status"] == "PASSED" and result["evidence_copied"], "Container checks incomplete")
                linux_docker += 1
        check(passed_baselines >= 1, "No passing baseline retained")
        check(linux_traces >= 1 and linux_docker >= 1, "Linux evidence not yet complete")
        for manifest in (ROOT / "evidence").rglob("sha256.json"):
            for file, digest in read(manifest).items():
                target = (manifest.parent / file).resolve()
                check(target.is_relative_to(manifest.parent.resolve()), "Invalid manifest path")
                check(hashlib.sha256(target.read_bytes()).hexdigest() == digest, f"Digest mismatch: {target}")
        print(f"PASS {checks} checks; baselines={passed_baselines}; linux_traces={linux_traces}; linux_containers={linux_docker}")
        return 0
    except Exception as exc:
        print(f"FAIL after {checks} checks: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
