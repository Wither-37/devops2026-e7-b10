#!/usr/bin/env python3
"""Verify, archive, and prove the extracted delivery can replay its Git history."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "A10-E3-local.zip"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selected():
    return sorted(p for p in ROOT.rglob("*") if p.is_file() and not p.is_symlink()
                  and "work" not in p.relative_to(ROOT).parts
                  and "__pycache__" not in p.parts and p.suffix not in {".zip", ".pyc"}
                  and p.name != ".DS_Store")


def main():
    validation = ROOT / "validation"
    validation.mkdir(exist_ok=True)
    # Create missing manifests; existing manifests remain immutable and are verified.
    for directory in sorted((ROOT / "evidence").iterdir()):
        if directory.is_dir() and not (directory / "sha256.json").exists():
            files = sorted(p for p in directory.rglob("*") if p.is_file())
            (directory / "sha256.json").write_text(json.dumps({str(p.relative_to(directory)): digest(p) for p in files}, indent=2) + "\n")
    p = subprocess.run([sys.executable, str(ROOT / "scripts/verify_delivery.py")], text=True, capture_output=True)
    (validation / "delivery-check.txt").write_text(p.stdout + p.stderr)
    print(p.stdout + p.stderr, end="")
    if p.returncode:
        return p.returncode

    def pack():
        manifest = ROOT / "FILES.sha256.json"
        manifest.write_text(json.dumps({str(p.relative_to(ROOT)): digest(p) for p in selected() if p != manifest}, ensure_ascii=False, indent=2) + "\n")
        with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as z:
            for path in selected():
                z.write(path, str(Path(ROOT.name) / path.relative_to(ROOT)))
        with zipfile.ZipFile(OUTPUT) as z:
            if z.testzip() is not None:
                raise RuntimeError("ZIP CRC verification failed")
            return len(z.namelist())

    file_count = pack()
    with tempfile.TemporaryDirectory(prefix="e3-a10-archive-") as temp:
        with zipfile.ZipFile(OUTPUT) as z:
            z.extractall(temp)
        extracted = Path(temp) / ROOT.name
        for file, expected in json.loads((extracted / "FILES.sha256.json").read_text()).items():
            if digest(extracted / file) != expected:
                raise RuntimeError(f"Extracted checksum mismatch: {file}")
        runs = []
        for script in ("verify_delivery.py", "replay_bundle.py"):
            args = [sys.executable, str(extracted / "scripts" / script)]
            p = subprocess.run(args, cwd=temp, text=True, capture_output=True)
            runs.append(dict(argv=args, exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr))
            if p.returncode:
                (validation / "archive-replay.json").write_text(json.dumps(runs, ensure_ascii=False, indent=2) + "\n")
                raise RuntimeError(f"Extracted replay failed: {script}: {p.stderr}")
        (validation / "archive-replay.json").write_text(json.dumps(dict(status="PASSED", files_verified=file_count,
              checks="ZIP CRC, extracted SHA-256, evidence verification, original Git bundle replay", runs=runs), ensure_ascii=False, indent=2) + "\n")
    # Include the independently obtained archive test record in the final delivery.
    file_count = pack()
    print(f"OUTPUT={OUTPUT}\nSTATUS=PASSED FILES={file_count} BYTES={OUTPUT.stat().st_size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
