"""E7 质量门禁的判定逻辑。

这里只做纯判定，不访问 Docker，便于在容器内做单元测试；真实构建、故障注入和
证据收集由 scripts/run_e7_b_gate.py 在宿主机执行。
"""

CASES = ("success", "wrong-output", "invalid-candidate", "build-failed", "runtime-timeout")


def evaluate(name, code, report):
    """按场景判定一次真实工作流的退出码与报告是否符合预期；不符抛 ValueError。"""
    if name == "invalid-candidate":
        if code != 1 or report.get("status") != "FAILED" or "required project/build/runtime" not in report.get("error", "") or report.get("attempts"):
            raise ValueError("Changed CMD candidate was not rejected before building")
        return
    if not report.get("trace_id"):
        raise ValueError("Missing trace_id")
    attempts = report.get("attempts", [])
    if len(attempts) != 2 or [a.get("iteration") for a in attempts] != [1, 2]:
        detail = report.get("error", "No workflow error supplied")
        classification = attempts[0].get("failure_class", "UNKNOWN") if attempts else "NOT_STARTED"
        raise ValueError(f"Workflow stopped before two ordered attempts ({classification}): {detail}")
    if attempts[0].get("build_exit_code") != 1 or attempts[0].get("failure_class") != "MISSING_MAKE":
        raise ValueError("Baseline did not reach missing make; inspect network/build logs")
    if name == "build-failed":
        if code != 1 or report.get("status") != "FAILED" or attempts[1].get("build_exit_code") != 1 or "Repair candidate build failed" not in report.get("error", "") or "verification" in report:
            raise ValueError("Failed repair build did not stop verification")
        return
    if attempts[1].get("build_exit_code") != 0:
        if report.get("status") == "TIMED_OUT":
            raise ValueError("Candidate BUILD timed out before runtime fault could be tested; inspect downloads and build budget")
        raise ValueError("Candidate build failed before runtime fault could be tested")
    if name == "runtime-timeout":
        if code != 1 or report.get("status") != "TIMED_OUT" or "Docker client command exceeded" not in report.get("error", ""):
            raise ValueError("Runtime timeout did not produce the expected terminal state")
        return
    verification = report.get("verification", {})
    if verification.get("exit_code") != 0 or verification.get("actual_output") != "hello E3\n":
        raise ValueError("Unexpected program exit/output")
    if verification.get("command", [None])[-1] != attempts[1].get("image_id"):
        raise ValueError("Verified image differs from built image")
    if name == "success":
        if code != 0 or report.get("status") != "SUCCEEDED" or verification.get("output_matches") is not True or verification.get("expected_output") != "hello E3":
            raise ValueError("Success workflow did not pass verification")
    elif name == "wrong-output":
        if code != 1 or report.get("status") != "FAILED" or verification.get("output_matches") is not False or verification.get("expected_output") != "intentionally wrong output":
            raise ValueError("Output mismatch was not rejected")
    else:
        raise ValueError(f"Unknown oracle: {name}")