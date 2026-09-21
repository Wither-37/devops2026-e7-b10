"""Validate the E2 job creation examples against the shared JSON Schema."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
    print("Missing dependency: install it with 'python -m pip install jsonschema'.")
    raise SystemExit(2)


ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "schema" / "task.schema.json"
VALID_DIR = ROOT / "examples" / "valid"
INVALID_DIR = ROOT / "examples" / "invalid"


def load_json(path: Path) -> object:
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def semantic_errors(document: dict) -> list[str]:
    errors: list[str] = []
    if document.get("job_type") == "INCREMENTAL_CHECK":
        job_input = document.get("input", {})
        baseline = job_input.get("baseline", {})
        environment = job_input.get("environment", {})
        if baseline and baseline.get("commit") != job_input.get("base_commit"):
            errors.append("baseline.commit must equal base_commit")
        if baseline and baseline.get("configuration_id") != environment.get("configuration_id"):
            errors.append("baseline.configuration_id must equal environment.configuration_id")
    return errors


def main() -> int:
    schema = load_json(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    passed = 0
    total = 0

    for path in sorted(VALID_DIR.glob("*.json")):
        total += 1
        document = load_json(path)
        errors = sorted(validator.iter_errors(document), key=lambda e: list(e.path))
        semantic = semantic_errors(document)
        if errors or semantic:
            message = errors[0].message if errors else semantic[0]
            print(f"FAIL valid/{path.name}: {message}")
        else:
            passed += 1
            print(f"PASS valid/{path.name}")

    for path in sorted(INVALID_DIR.glob("*.json")):
        total += 1
        document = load_json(path)
        errors = list(validator.iter_errors(document))
        semantic = semantic_errors(document)
        if errors or semantic:
            passed += 1
            print(f"PASS invalid/{path.name}: rejected as expected")
        else:
            print(f"FAIL invalid/{path.name}: unexpectedly accepted")

    print(f"\n{passed}/{total} checks passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
