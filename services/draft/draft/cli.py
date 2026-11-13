"""命令行入口。

  python3 -m draft version
  python3 -m draft smoke [--fixture fixtures/draft]
  python3 -m draft e5 --out work/e5-01
  python3 -m draft e6 --candidate work/candidate/candidate-01.Dockerfile --out work/e6-01

E5 复现真实失败并准备提示词；E6 校验候选、执行两轮构建并做同镜像运行验证。
E7 的判定逻辑在 draft.gate，由 scripts/run_e7_b_gate.py 调用。
"""
import argparse
import json

from . import __version__
from .autobuild import auto_build
from .e5 import reproduce
from .smoke import run_smoke


def build_parser():
    ap = argparse.ArgumentParser(prog="draft")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("version", help="打印版本")
    sp = sub.add_parser("smoke", help="E4 冒烟测试：在容器里通过宿主机 Docker 构建 E3 的 Dockerfile.broken")
    sp.add_argument("--fixture", default="fixtures/draft")
    sp.add_argument("--tag", default="e4-smoke-broken:latest")
    e5 = sub.add_parser("e5", help="E5 复现：保存 make 缺失日志并生成两份提示词")
    e5.add_argument("--fixture", default="fixtures/draft")
    e5.add_argument("--out", required=True)
    e5.add_argument("--tag", default="e5-draft-broken:latest")
    e5.add_argument("--build-timeout", type=int, default=600)
    e6 = sub.add_parser("e6", help="E6：候选约束校验、两轮构建与同镜像运行验证")
    e6.add_argument("--fixture", default="fixtures/draft")
    e6.add_argument("--candidate", required=True)
    e6.add_argument("--out", required=True)
    e6.add_argument("--expected-output", default="hello E3")
    e6.add_argument("--build-timeout", type=int, default=600)
    e6.add_argument("--verify-timeout", type=int, default=30)
    e6.add_argument("--tag-prefix", default="e6-draft")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "version":
        print(f"draft {__version__}")
        return 0
    if args.cmd == "smoke":
        result = run_smoke(args.fixture, args.tag)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1
    if args.cmd == "e6":
        try:
            result = auto_build(
                args.fixture,
                args.candidate,
                args.out,
                expected_output=args.expected_output,
                build_timeout=args.build_timeout,
                verify_timeout=args.verify_timeout,
                tag_prefix=args.tag_prefix,
            )
        except ValueError as exc:
            # 候选被拒绝等前置错误：保留 FAILED 语义，便于 E7 门禁按 JSON 判定。
            result = {"status": "FAILED", "error": str(exc)}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "SUCCEEDED" else 1
    result = reproduce(args.fixture, args.out, args.tag, args.build_timeout)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1