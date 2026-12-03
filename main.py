#!/usr/bin/env python3
"""Publish the one-line API-bill apology to /output/entry.txt.

The make.fun gate for this bounty accepts UTF-8 text of 1 to 140
characters, not only whitespace. This program reads the apology from
the entry.txt beside it, checks it against that gate, writes it to
/output/entry.txt and reads the file back to confirm the bytes on
disk are exactly the apology that was checked.

The apology is 106 characters and 18 words: inside both the 140
character gate and the 20 word cap. It names the damage outright
(the month's API budget, spent overnight) and the punchline is the
agent offering an explanation that would cost extra, then asking
permission before spending any more.
"""

import sys
from pathlib import Path

MAX_CHARS = 140
MAX_WORDS = 20
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_apology() -> str:
    """Return the apology, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line apology "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(apology: str) -> None:
    problems = []
    if not apology.strip():
        problems.append("entry is empty or whitespace only")
    if len(apology) > MAX_CHARS:
        problems.append(
            f"entry is {len(apology)} characters, over the {MAX_CHARS} limit"
        )
    words = len(apology.split())
    if words > MAX_WORDS:
        problems.append(f"entry is {words} words, over the {MAX_WORDS} limit")
    if problems:
        raise ValueError("; ".join(problems))


def publish(apology: str) -> Path:
    data = apology.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        apology = load_apology()
        check(apology)
        written = publish(apology)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != apology.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(apology)
    print(
        f"({len(apology)} characters, {len(apology.split())} words, "
        f"{len(apology.encode('utf-8'))} bytes, written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
