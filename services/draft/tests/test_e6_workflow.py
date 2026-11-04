"""E6 编排流程测试：用桩替代 docker，验证两轮构建、验证、清理与失败分支。"""
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from draft import autobuild as workflow
from draft.autobuild import auto_build

FROM_PIN = "FROM m.daocloud.io/docker.io/library/python@sha256:" + "f" * 64
BASE = FROM_PIN + '\nWORKDIR /work\nCOPY main.c Makefile ./\nRUN make\nCMD ["./hello"]\n'
GOOD = BASE.replace("RUN make", "RUN apt-get install -y --no-install-recommends make gcc libc6-dev\nRUN make")
IMAGE = "sha256:" + "b" * 64


def exercise(root, mode):
    calls = []
    fixture = root / "fixture"
    fixture.mkdir()
    (fixture / "Dockerfile.broken").write_text(BASE)
    (fixture / "Dockerfile.reference").write_text("not a candidate")
    (fixture / "main.c").write_text("source")
    candidate = root / "candidate.Dockerfile"
    candidate.write_text(GOOD)

    def fake_execute(argv, stdout, stderr, timeout):
        calls.append(argv)
        out, err = Path(stdout), Path(stderr)
        out.write_text("")
        err.write_text("")
        if argv[1] == "build":
            if out.parent.name == "iter-01":
                if mode == "build-timeout":
                    raise TimeoutError("stub build timeout")
                if mode == "baseline-success":
                    return 0
                text = {
                    "infrastructure": "failed to resolve source metadata: EOF",
                    "empty": "",
                    "unknown": "compiler crashed",
                }.get(mode, "/bin/sh: 1: make: not found")
                err.write_text(text)
                return 1
            if mode == "repair-failed":
                err.write_text("candidate build failed")
                return 1
            return 0
        if argv[1:3] == ["image", "inspect"]:
            out.write_text(json.dumps([{"Id": IMAGE}]))
            return 0
        if argv[1] == "run":
            Path(argv[argv.index("--cidfile") + 1]).write_text("c" * 64)
            if mode == "verify-timeout":
                raise TimeoutError("stub verify timeout")
            out.write_text("wrong answer\n" if mode == "wrong-output" else "hello E3\n")
            return 7 if mode == "runtime-failed" else 0
        if argv[1] == "rm":
            return 0
        raise AssertionError(f"Unexpected command: {argv}")

    with patch.object(workflow, "os", SimpleNamespace(name="posix")), patch.object(workflow, "execute", fake_execute):
        report = auto_build(fixture, candidate, root / "output")
    saved = json.loads((root / "output/result.json").read_text())
    assert saved == report
    assert not (root / "output/project/Dockerfile.reference").exists()
    assert len(report["attempts"]) <= 2
    return report, calls


def test_success_builds_and_verifies_same_image(tmp_path):
    report, calls = exercise(tmp_path, "success")
    assert report["status"] == "SUCCEEDED"
    assert report["attempts"][0]["failure_class"] == "MISSING_MAKE"
    assert report["verification"]["command"][-1] == IMAGE
    assert report["verification"]["output_matches"] is True
    assert any(argv[1] == "rm" for argv in calls)


def test_network_error_aborts_before_repair(tmp_path):
    report, _ = exercise(tmp_path, "infrastructure")
    assert report["status"] == "FAILED"
    assert report["attempts"][0]["failure_class"] == "INFRASTRUCTURE"
    assert len(report["attempts"]) == 1


def test_empty_log_is_not_reproduction(tmp_path):
    report, _ = exercise(tmp_path, "empty")
    assert report["status"] == "FAILED"
    assert len(report["attempts"]) == 1


def test_unknown_error_is_not_missing_make(tmp_path):
    report, _ = exercise(tmp_path, "unknown")
    assert report["attempts"][0]["failure_class"] == "OTHER_BUILD_ERROR"
    assert report["status"] == "FAILED"


def test_initial_success_is_not_missing_make(tmp_path):
    report, _ = exercise(tmp_path, "baseline-success")
    assert report["status"] == "FAILED"


def test_repair_failure_has_no_verification(tmp_path):
    report, _ = exercise(tmp_path, "repair-failed")
    assert report["status"] == "FAILED"
    assert report["attempts"][1]["build_exit_code"] == 1
    assert "verification" not in report


def test_zero_exit_with_wrong_output_fails(tmp_path):
    report, _ = exercise(tmp_path, "wrong-output")
    assert report["status"] == "FAILED"
    assert report["verification"]["exit_code"] == 0
    assert report["verification"]["output_matches"] is False


def test_correct_output_with_nonzero_exit_fails(tmp_path):
    report, _ = exercise(tmp_path, "runtime-failed")
    assert report["status"] == "FAILED"
    assert report["verification"]["output_matches"] is True


def test_build_timeout_is_terminal(tmp_path):
    report, _ = exercise(tmp_path, "build-timeout")
    assert report["status"] == "TIMED_OUT"


def test_runtime_timeout_cleans_container(tmp_path):
    report, calls = exercise(tmp_path, "verify-timeout")
    assert report["status"] == "TIMED_OUT"
    assert any(argv[1] == "rm" for argv in calls)


def test_rejects_invalid_candidate_before_building(tmp_path):
    fixture = tmp_path / "fixture"
    fixture.mkdir()
    (fixture / "Dockerfile.broken").write_text(BASE)
    (fixture / "main.c").write_text("source")
    candidate = tmp_path / "candidate.Dockerfile"
    candidate.write_text(BASE.replace("RUN make", "RUN true"))
    with patch.object(workflow, "os", SimpleNamespace(name="posix")):
        with pytest.raises(ValueError):
            auto_build(fixture, candidate, tmp_path / "output")
    assert not (tmp_path / "output").exists()


def test_rejects_non_empty_output(tmp_path):
    root = tmp_path
    exercise(root, "success")
    with patch.object(workflow, "os", SimpleNamespace(name="posix")):
        with pytest.raises(ValueError, match="fresh empty output"):
            auto_build(root / "fixture", root / "candidate.Dockerfile", root / "output")


def test_cli_e6_exit_codes():
    from draft.cli import main

    with patch("draft.cli.auto_build", return_value={"status": "SUCCEEDED"}):
        assert main(["e6", "--candidate", "c", "--out", "o"]) == 0
    with patch("draft.cli.auto_build", return_value={"status": "FAILED", "error": "stub"}):
        assert main(["e6", "--candidate", "c", "--out", "o"]) == 1