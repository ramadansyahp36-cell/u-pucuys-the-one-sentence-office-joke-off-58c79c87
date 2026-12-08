#!/usr/bin/env python3
"""The One-Sentence Office Joke-Off.

Writes one single sentence -- an original joke about office life --
to /output/entry.txt.

The program holds one fixed joke, checks it against the bounty gate
(UTF-8, 1-199 characters, not only whitespace) plus on-task guards,
writes it exactly (no trailing newline), then reads it back and
prints its sha256. Offline, no randomness, no clock: two runs write
byte-identical output.
"""

import hashlib
import sys
from pathlib import Path

JOKE = (
    "The 'quick sync' has a recurring invite, a slide deck, and a "
    "pre-read, which is how you know it's neither quick nor in sync."
)


def check(joke: str) -> None:
    """Raise ValueError unless the joke passes the gate and the guards."""
    if not joke or not joke.strip():
        raise ValueError("joke is empty or only whitespace")
    if not (1 <= len(joke) <= 199):
        raise ValueError(f"joke is {len(joke)} characters, gate is 1-199")
    if joke != joke.strip():
        raise ValueError("joke has leading or trailing whitespace")
    if "  " in joke:
        raise ValueError("joke has a double space")
    if any(ord(c) < 32 or ord(c) == 127 for c in joke):
        raise ValueError("joke has a control character")
    joke.encode("utf-8")
    # Exactly one sentence: one sentence-ending period, at the end.
    if joke.count(".") != 1 or not joke.endswith("."):
        raise ValueError("joke is not exactly one sentence")
    if "!" in joke or "?" in joke:
        raise ValueError("joke has extra sentence-ending punctuation")
    # One plain sentence, no smuggled second clause: a semicolon or
    # colon can hide a second independent clause inside one sentence.
    if ";" in joke or ":" in joke:
        raise ValueError("joke has a semicolon or colon")
    # On-task guards: plainly about office life, in one office scene.
    lowered = joke.lower()
    if "sync" not in lowered and "meeting" not in lowered:
        raise ValueError("joke is not about office life")
    if "quick" not in lowered:
        raise ValueError("joke lost its setup word")


def main(argv: list[str]) -> int:
    check(JOKE)
    out = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    data = JOKE.encode("utf-8")
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise ValueError("read-back differs from what was written")
    print(out)
    print(hashlib.sha256(back).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
