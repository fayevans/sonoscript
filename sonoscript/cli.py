"""Command-line interface for sonoscript."""

from __future__ import annotations

import argparse
from typing import List, Optional

from ._version import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sonoscript",
        description="Text-guided audio editing.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.set_defaults(func=None)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.func is None:
        parser.print_help()
        return 1
    return int(args.func(args))
