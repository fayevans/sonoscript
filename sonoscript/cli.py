"""Command-line interface for sonoscript."""

from __future__ import annotations

import argparse
from pathlib import Path

from ._version import __version__
from .editor import apply_script
from .io_wav import load_wav, write_wav


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sonoscript",
        description="Text-guided audio editing.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command")

    apply_p = sub.add_parser("apply", help="apply an edit script to a WAV file")
    apply_p.add_argument("input", help="input WAV file")
    apply_p.add_argument("-s", "--script", help="path to an instruction script")
    apply_p.add_argument(
        "-e", "--edit", action="append", help="an inline instruction (repeatable)"
    )
    apply_p.add_argument("-o", "--output", help="output WAV path")
    apply_p.set_defaults(func=_cmd_apply)

    return parser


def _read_script(args: argparse.Namespace) -> str:
    if args.script:
        return Path(args.script).read_text(encoding="utf-8")
    if args.edit:
        return "\n".join(args.edit)
    raise SystemExit("apply: provide --script FILE or --edit 'instruction'")


def _edited_name(path: str) -> str:
    p = Path(path)
    return str(p.with_name(f"{p.stem}.edited.wav"))


def _cmd_apply(args: argparse.Namespace) -> int:
    clip = load_wav(args.input)
    edited = apply_script(clip, _read_script(args))
    out = args.output or _edited_name(args.input)
    write_wav(out, edited)
    print(f"wrote {out} ({edited.duration_seconds:.2f}s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return 1
    return int(func(args))
