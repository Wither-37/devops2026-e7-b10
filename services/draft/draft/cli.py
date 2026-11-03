"""命令行入口。

  python3 -m draft version
  python3 -m draft smoke [--fixture fixtures/draft]
  python3 -m draft e5 --out work/e5-01

E5 加入真实失败复现与提示词准备；E6 再加入自动修复循环。
"""
import argparse
import json

from . import __version__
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
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "version":
        print(f"draft {__version__}")
        return 0
    if args.cmd == "smoke":
        result = run_smoke(args.fixture, args.tag)
    else:
        result = reproduce(args.fixture, args.out, args.tag, args.build_timeout)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1
