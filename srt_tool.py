#!/usr/bin/env python3
"""
srt-toolkit — small, dependency-free tools for working with .srt subtitle files.

Usage:
    python srt_tool.py shift   input.srt +1500        -> shift all cues by +1500 ms (use -500 to go back)
    python srt_tool.py to-vtt  input.srt              -> convert to WebVTT (.vtt)
    python srt_tool.py clean   input.srt              -> trim spaces, drop empty cues, renumber
    python srt_tool.py stats   input.srt              -> cue count, duration, words, avg CPS

Output is written next to the input file with a suffix, e.g. input.shifted.srt
Only Python's standard library is used. Python 3.8+.
"""

import re
import sys
from pathlib import Path

TS = re.compile(
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})"
)


def to_ms(h, m, s, ms):
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def to_ts(ms, sep=","):
    ms = max(0, ms)
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{milli:03d}"


def parse_blocks(text):
    """Split SRT text into (start_ms, end_ms, [text lines]) blocks."""
    blocks = []
    for chunk in re.split(r"\r?\n\r?\n", text.strip()):
        lines = [ln for ln in chunk.splitlines() if ln.strip() != ""]
        if not lines:
            continue
        match_idx = next((i for i, ln in enumerate(lines) if TS.search(ln)), None)
        if match_idx is None:
            continue
        m = TS.search(lines[match_idx])
        start = to_ms(*m.groups()[:4])
        end = to_ms(*m.groups()[4:])
        blocks.append((start, end, lines[match_idx + 1:]))
    return blocks


def render(blocks, vtt=False):
    out = ["WEBVTT", ""] if vtt else []
    for i, (start, end, lines) in enumerate(blocks, 1):
        if not vtt:
            out.append(str(i))
        sep = "." if vtt else ","
        out.append(f"{to_ts(start, sep)} --> {to_ts(end, sep)}")
        out.extend(lines)
        out.append("")
    return "\n".join(out)


def load(path):
    return parse_blocks(Path(path).read_text(encoding="utf-8-sig"))


def save(path, blocks, vtt=False):
    Path(path).write_text(render(blocks, vtt), encoding="utf-8")
    print(f"Wrote {path} ({len(blocks)} cues)")


def cmd_shift(path, delta):
    blocks = [(s + delta, e + delta, t) for s, e, t in load(path)]
    save(Path(path).with_suffix(".shifted.srt"), blocks)


def cmd_to_vtt(path):
    save(Path(path).with_suffix(".vtt"), load(path), vtt=True)


def cmd_clean(path):
    blocks = []
    for s, e, lines in load(path):
        lines = [ln.strip() for ln in lines if ln.strip()]
        if lines:
            blocks.append((s, e, lines))
    save(Path(path).with_suffix(".clean.srt"), blocks)


def cmd_stats(path):
    blocks = load(path)
    if not blocks:
        print("No cues found.")
        return
    words = sum(len(" ".join(t).split()) for _, _, t in blocks)
    duration_s = (blocks[-1][1] - blocks[0][0]) / 1000
    cps = [
        len(" ".join(t)) / max((e - s) / 1000, 0.1) for s, e, t in blocks
    ]
    print(f"Cues:            {len(blocks)}")
    print(f"Total duration:  {duration_s:.1f} s")
    print(f"Words:           {words}")
    print(f"Avg chars/sec:   {sum(cps) / len(cps):.1f}")
    print(f"Max chars/sec:   {max(cps):.1f}  (over ~20 CPS is hard to read)")
    print(f"Cues over 20 CPS: {sum(1 for c in cps if c > 20)}")


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    cmd, path = argv[1], argv[2]
    if cmd == "shift":
        if len(argv) < 4:
            print("shift needs a millisecond offset, e.g. +1500 or -500")
            return 1
        cmd_shift(path, int(argv[3]))
    elif cmd == "to-vtt":
        cmd_to_vtt(path)
    elif cmd == "clean":
        cmd_clean(path)
    elif cmd == "stats":
        cmd_stats(path)
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
