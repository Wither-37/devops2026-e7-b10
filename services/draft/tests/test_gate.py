"""E7 门禁判定逻辑的单元测试（纯逻辑，不依赖 Docker）。"""
import pytest

from draft.gate import evaluate

IMAGE = "sha256:" + "a" * 64


def make_report(**overrides):
    report = {
        "status": "SUCCEEDED",
        "trace_id": "e7-b-test",
        "attempts": [
            {"iteration": 1, "build_exit_code": 1, "failure_class": "MISSING_MAKE"},
            {"iteration": 2, "build_exit_code": 0, "image_id": IMAGE},
        ],
        "verification": {
            "command": ["docker", "run", IMAGE],
            "exit_code": 0,
            "expected_output": "hello E3",
            "actual_output": "hello E3\n",
            "output_matches": True,
        },
    }
    report.update(overrides)
    return report


def test_success_requires_matching_output():
    evaluate("success", 0, make_report())


def test_success_rejects_wrong_expected_output():
    report = make_report()
    report["verification"]["expected_output"] = "intentionally wrong output"
    with pytest.raises(ValueError, match="Success workflow did not pass verification"):
        evaluate("success", 0, report)


def test_wrong_output_must_be_rejected():
    report = make_report(
        status="FAILED",
        verification={
            "command": ["docker", "run", IMAGE],
            "exit_code": 0,
            "expected_output": "intentionally wrong output",
            "actual_output": "hello E3\n",
            "output_matches": False,
        },
        error="Program verification failed",
    )
    evaluate("wrong-output", 1, report)


def test_verified_image_must_equal_built_image():
    report = make_report()
    report["verification"]["command"] = ["docker", "run", "sha256:" + "b" * 64]
    with pytest.raises(ValueError, match="Verified image differs"):
        evaluate("success", 0, report)


def test_invalid_candidate_must_be_rejected_before_build():
    evaluate("invalid-candidate", 1, {"status": "FAILED", "error": "Candidate changed required project/build/runtime instructions"})
    with pytest.raises(ValueError):
        evaluate("invalid-candidate", 1, {"status": "FAILED", "error": "Candidate changed required project/build/runtime instructions", "attempts": [{"iteration": 1}]})


def test_build_failed_must_stop_before_verification():
    report = make_report(
        status="FAILED",
        attempts=[
            {"iteration": 1, "build_exit_code": 1, "failure_class": "MISSING_MAKE"},
            {"iteration": 2, "build_exit_code": 1},
        ],
        error="Repair candidate build failed; inspect iter-02 logs",
    )
    report.pop("verification", None)
    evaluate("build-failed", 1, report)
    report["verification"] = {"exit_code": 0}
    with pytest.raises(ValueError, match="did not stop verification"):
        evaluate("build-failed", 1, report)


def test_runtime_timeout_needs_terminal_state():
    report = make_report(status="TIMED_OUT", error="Docker client command exceeded 1s")
    evaluate("runtime-timeout", 1, report)
    with pytest.raises(ValueError, match="expected terminal state"):
        evaluate("runtime-timeout", 1, make_report(status="FAILED", error="other"))


def test_missing_trace_id_is_rejected():
    report = make_report()
    report.pop("trace_id")
    with pytest.raises(ValueError, match="trace_id"):
        evaluate("success", 0, report)