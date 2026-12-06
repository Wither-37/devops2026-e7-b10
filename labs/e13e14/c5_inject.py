"""C5 注入：在 A10 真实项目上验证错误补丁被 validate 拒绝并回滚。

复用 E10 validate 的两种拒绝场景，但在 A10 实际项目 (single main.c) 上重做：
1) 错误补丁：把 feature.h 依赖加到不存在的位置（构造一个会破坏构建的补丁）
2) 核对 accepted=false、rollback=True、source_unchanged=True、前后 Makefile SHA 不变。

在容器内运行：需 gcc + make + git。
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / 'labs/e8e10')]
from lab import validate

ROOT = Path('/course')


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    out = ROOT / 'work/e13-c5'
    if out.exists():
        raise SystemExit('C5 evidence already exists; choose new dir')
    # Snapshot the A10 real project at C1 (target) from data/real-project.
    repo = ROOT / 'data/real-project'
    project = out / 'target-project'
    subprocess.run(['git', 'clone', '--no-hardlinks', '--no-checkout', str(repo), str(project)], check=True)
    target = subprocess.check_output(['git', 'rev-parse', 'C1'], cwd=repo, text=True).strip()
    subprocess.run(['git', 'checkout', '--detach', target], cwd=project, check=True)

    before = (project / 'Makefile').read_bytes()
    before_sha = sha_bytes(before)

    # 错误补丁：把 feature.h 依赖误加到 main.o，但把 main.c 改坏，使构建失败。
    # 这复现 E10 的 test_build_failure_keeps_original_makefile 场景。
    text = (project / 'Makefile').read_text()
    changed = text.replace('main.o: main.c config.h', 'main.o: main.c config.h feature.h')
    import difflib
    diff = ''.join(difflib.unified_diff(text.splitlines(True), changed.splitlines(True),
                                        fromfile='a/Makefile', tofile='b/Makefile'))
    candidate = out / 'candidate.patch'
    candidate.write_text(diff, encoding='utf-8')
    # 破坏 main.c，使 validate 的 build 阶段失败
    (project / 'main.c').write_text('this is invalid C;\n', encoding='utf-8')

    result = validate(project, candidate, out / 'validation')
    after = (project / 'Makefile').read_bytes()
    after_sha = sha_bytes(after)

    record = {
        'target_commit': target,
        'before_makefile_sha256': before_sha,
        'after_makefile_sha256': after_sha,
        'source_unchanged': before_sha == after_sha,
        'validation': result,
    }
    (out / 'c5-result.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({
        'accepted': result['accepted'],
        'rollback': result['rollback'],
        'source_unchanged': result['source_unchanged'],
        'failed_checks': result['failed_checks'],
        'error_code': 'COMMAND_FAILED' if 'COMMAND_FAILED' in (result.get('error') or '') else (result.get('error') or ''),
        'before_sha': before_sha,
        'after_sha': after_sha,
    }, ensure_ascii=False, indent=2))
    return 0 if (not result['accepted'] and result['rollback'] and result['source_unchanged']) else 1


if __name__ == '__main__':
    sys.exit(main())
