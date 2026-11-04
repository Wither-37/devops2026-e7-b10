"""E6 候选校验与失败分类的单元测试（不依赖 Docker）。"""
import pytest

from draft.autobuild import classify_failure, instructions, prepare_candidate

FROM_PIN = "FROM m.daocloud.io/docker.io/library/python@sha256:" + "f" * 64
BASE = FROM_PIN + '\nWORKDIR /work\nCOPY main.c Makefile ./\nRUN make\nCMD ["./hello"]\n'
REPAIR = "RUN apt-get update && apt-get install -y --no-install-recommends make gcc libc6-dev"
GOOD = BASE.replace("RUN make", REPAIR + "\nRUN make")
MULTILINE = BASE.replace(
    "RUN make",
    "RUN apt-get update \\\n    && apt-get install -y --no-install-recommends make gcc libc6-dev\nRUN make",
)


def test_accepts_minimal_repair():
    assert prepare_candidate(BASE, GOOD) == BASE


def test_accepts_multiline_repair():
    assert prepare_candidate(BASE, MULTILINE) == BASE


def test_rejects_unpinned_candidate():
    candidate = GOOD.replace(FROM_PIN, "FROM m.daocloud.io/docker.io/library/python:3.13-slim")
    with pytest.raises(ValueError, match="digest-pinned"):
        prepare_candidate(BASE, candidate)


def test_rejects_changed_repository():
    candidate = GOOD.replace("m.daocloud.io/docker.io/library/python", "python")
    with pytest.raises(ValueError, match="base image"):
        prepare_candidate(BASE, candidate)


def test_rejects_changed_digest():
    candidate = GOOD.replace("f" * 64, "a" * 64)
    with pytest.raises(ValueError, match="digest"):
        prepare_candidate(BASE, candidate)


def test_rejects_bypassed_build():
    candidate = BASE.replace("RUN make", "RUN true")
    with pytest.raises(ValueError):
        prepare_candidate(BASE, candidate)


def test_rejects_replaced_command():
    candidate = GOOD.replace('CMD ["./hello"]', 'CMD ["echo", "hello E3"]')
    with pytest.raises(ValueError, match="required project/build/runtime instructions"):
        prepare_candidate(BASE, candidate)


def test_rejects_empty_dockerfile():
    with pytest.raises(ValueError, match="Empty Dockerfile"):
        prepare_candidate(BASE, "\n# only a comment\n")


def test_rejects_unfinished_continuation():
    with pytest.raises(ValueError, match="line continuation"):
        instructions("RUN apt-get update \\")


@pytest.mark.parametrize(
    "text",
    [
        "/bin/sh: 1: make: not found",
        "make: command not found",
        '#8 0.309 /bin/sh: 1: make: not found\n#8 ERROR: process "/bin/sh -c make" did not complete',
    ],
)
def test_classifies_missing_make(text):
    assert classify_failure(text) == "MISSING_MAKE"


@pytest.mark.parametrize(
    "text",
    [
        "failed to resolve source metadata: EOF",
        "failed to do request: connection reset by peer",
        "dial tcp: no such host",
    ],
)
def test_classifies_infrastructure(text):
    assert classify_failure(text) == "INFRASTRUCTURE"


def test_classifies_other_build_error():
    assert classify_failure("cc: error: invalid source") == "OTHER_BUILD_ERROR"
    assert classify_failure("") == "OTHER_BUILD_ERROR"