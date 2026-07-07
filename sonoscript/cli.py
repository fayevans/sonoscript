"""Command-line interface for sonoscript."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from . import palette
from ._version import __version__
from .clip import AudioClip
from .detection import detect_events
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

    render_p = sub.add_parser("render", help="synthesise a palette voice to a WAV file")
    render_p.add_argument("voice")
    render_p.add_argument("-d", "--duration", type=float, default=0.5)
    render_p.add_argument("-r", "--rate", type=int, default=16000)
    render_p.add_argument("-o", "--output", required=True)
    render_p.set_defaults(func=_cmd_render)

    detect_p = sub.add_parser("detect", help="list detected sound events in a WAV file")
    detect_p.add_argument("input")
    detect_p.add_argument("-t", "--threshold", type=float, default=None)
    detect_p.set_defaults(func=_cmd_detect)

    eval_p = sub.add_parser(
        "evaluate", help="apply a script and print quality metrics as JSON"
    )
    eval_p.add_argument("input")
    eval_p.add_argument("-s", "--script")
    eval_p.add_argument("-e", "--edit", action="append")
    eval_p.set_defaults(func=_cmd_evaluate)

    info_p = sub.add_parser("info", help="print basic facts about a WAV file")
    info_p.add_argument("input")
    info_p.set_defaults(func=_cmd_info)

    voices_p = sub.add_parser("list-voices", help="list the built-in palette voices")
    voices_p.set_defaults(func=_cmd_list_voices)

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


def _cmd_render(args: argparse.Namespace) -> int:
    audio = palette.render(args.voice, args.duration, args.rate)
    write_wav(args.output, AudioClip(audio, args.rate))
    print(f"wrote {args.output} ({args.duration:.2f}s of {args.voice})")
    return 0


def _cmd_detect(args: argparse.Namespace) -> int:
    clip = load_wav(args.input)
    events = detect_events(clip, threshold=args.threshold)
    if not events:
        print("(no events detected)")
        return 0
    for event in events:
        print(f"{event.onset:8.3f}  {event.offset:8.3f}  {event.label}  ({event.score:.3f})")
    return 0


def _cmd_evaluate(args: argparse.Namespace) -> int:
    from . import evaluate as evaluation

    clip = load_wav(args.input)
    report = evaluation.evaluate_edit(clip, _read_script(args))
    print(json.dumps(report.to_dict(), indent=2))
    return 0


def _cmd_info(args: argparse.Namespace) -> int:
    clip = load_wav(args.input)
    peak = float(np.max(np.abs(clip.samples))) if clip.num_samples else 0.0
    print(f"sample_rate : {clip.sample_rate} Hz")
    print(f"duration    : {clip.duration_seconds:.3f} s")
    print(f"samples     : {clip.num_samples}")
    print(f"peak        : {peak:.4f}")
    return 0


def _cmd_list_voices(args: argparse.Namespace) -> int:
    for name in palette.available():
        print(name)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return 1
    return int(func(args))
