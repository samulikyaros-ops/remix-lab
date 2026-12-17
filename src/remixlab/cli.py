"""Command-line interface: `remixlab analyze | speed | compat`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .errors import RemixLabError


def _cmd_analyze(args: argparse.Namespace) -> int:
    from .analyze import analyze_file, format_card

    card = analyze_file(args.file)
    print(json.dumps(card.to_dict(), indent=2) if args.json else format_card(card))
    return 0


def _cmd_speed(args: argparse.Namespace) -> int:
    from .audio import load, save
    from .transform import change_speed, factor_for_semitones

    factor = factor_for_semitones(args.semitones) if args.semitones is not None else args.factor
    audio = load(args.file, sr=None)
    out = args.output or Path(args.file).with_name(f"{Path(args.file).stem}_x{factor:.3f}.wav")
    path = save(change_speed(audio, factor), out, overwrite=args.force)
    print(f"Wrote {path} (x{factor:.4f})")
    return 0


def _cmd_compat(args: argparse.Namespace) -> int:
    from .camelot import best_shift, compatible_keys, is_compatible, parse_key

    a, b = parse_key(args.key_a), parse_key(args.key_b)
    print(f"{a} mixes with: {', '.join(str(k) for k in compatible_keys(a))}")
    if is_compatible(a, b):
        print(f"{b} is already compatible with {a}.")
        return 0
    result = best_shift(b, a)
    if result is None:
        print(f"No shift within 6 semitones makes {b} fit {a}.")
        return 1
    shift, new_key = result
    print(f"Shift {b} by {shift:+d} semitones -> {new_key}.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="remixlab", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", help="BPM, key, Camelot and speed options for a track")
    a.add_argument("file")
    a.add_argument("--json", action="store_true", help="print JSON instead of text")
    a.set_defaults(func=_cmd_analyze)

    s = sub.add_parser("speed", help="render a sped-up / slowed version (tempo and pitch together)")
    s.add_argument("file")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--factor", type=float, help="e.g. 1.25 = 25%% faster")
    g.add_argument("--semitones", type=float, help="e.g. 3 = 3 semitones higher and faster")
    s.add_argument("-o", "--output", type=Path)
    s.add_argument("--force", action="store_true", help="overwrite the output file")
    s.set_defaults(func=_cmd_speed)

    c = sub.add_parser("compat", help="are two keys mashup-compatible? e.g. `compat Am 8B`")
    c.add_argument("key_a")
    c.add_argument("key_b")
    c.set_defaults(func=_cmd_compat)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (RemixLabError, ValueError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
