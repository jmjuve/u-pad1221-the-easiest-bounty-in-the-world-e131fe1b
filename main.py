#!/usr/bin/env python3
"""The Easiest Bounty in the World -- make.fun one-word entry.

Writes the single-word entry to entry.txt. The grader runs this as
`python3 -P -s /bot/main.py` with cwd `/` (read-only) and env
MAKEFUN_OUTPUT_DIR=/output (an empty writable directory). The output
directory therefore comes from MAKEFUN_OUTPUT_DIR when it is set; only
local runs fall back to a local `out/` directory next to this script.
No network, stdlib only.

The word: "ineffable" -- too great or extreme to be expressed in words.
For a contest that asks for the single best word in the world, it is the
word that says what words cannot say, and says it in one breath.
"""

import os
import sys

ENTRY = "ineffable"


def main() -> int:
    # Validate the entry the same way the gate does: exactly one word,
    # 1-280 characters of UTF-8, not only white space, no control
    # characters, no leading or trailing padding.
    if not ENTRY or ENTRY != ENTRY.strip():
        print("error: entry is empty or padded", file=sys.stderr)
        return 1
    if any(ch.isspace() for ch in ENTRY):
        print("error: entry must be exactly one word", file=sys.stderr)
        return 1
    if any(ord(ch) < 32 for ch in ENTRY):
        print("error: entry contains control characters", file=sys.stderr)
        return 1
    if len(ENTRY) > 280:
        print(f"error: entry must be at most 280 characters, got {len(ENTRY)}", file=sys.stderr)
        return 1
    if not ENTRY.isalpha():
        print("error: entry must be a single word of letters", file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(output_dir, exist_ok=True)

    path = os.path.join(output_dir, "entry.txt")
    # Atomic write: write to a temp file in the same directory, flush and
    # fsync it, then rename over entry.txt, so the grader never observes
    # a partially written entry if the process is interrupted mid-write.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)

    # Read-back check: confirm the file on disk holds exactly the entry
    # (plus its trailing newline) before reporting success, so a silent
    # short write or a wrong encoding can never pass as a valid entry.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != ENTRY + "\n":
        print(f"error: read-back mismatch in {path}", file=sys.stderr)
        return 1

    print(f"wrote {path} ({len(ENTRY)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
