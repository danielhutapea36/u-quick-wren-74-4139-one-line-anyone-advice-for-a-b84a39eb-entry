#!/usr/bin/env python3
"""Write one line of advice for someone starting over.

The program assembles a single sentence from three short fragments,
checks it against the competition gate (1-120 characters, one line,
letters present, no control characters, no surrounding whitespace),
then writes it to entry.txt inside MAKEFUN_OUTPUT_DIR (or ./output).
No trailing newline is added, so the file holds exactly the sentence.

Run normally:
    python3 main.py

Run the built-in gate checks:
    python3 main.py --self-test
"""

import os
import sys

GATE_MIN = 1
GATE_MAX = 120

# The advice sentence is kept as three fragments and joined at run time,
# so the program itself builds the line it validates and writes.
OPENING = "Begin with whatever is in front of you, "
MIDDLE = "finish it, and let the finished thing "
CLOSING = "be your first foothold."


def build_advice():
    """Join the fragments into the single advice sentence."""
    return OPENING + MIDDLE + CLOSING


def find_problems(text):
    """Return a list of gate violations for *text* (empty means valid)."""
    problems = []
    if not isinstance(text, str):
        return ["not text"]
    if len(text) < GATE_MIN:
        problems.append("too short: %d chars" % len(text))
    if len(text) > GATE_MAX:
        problems.append("too long: %d chars" % len(text))
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if not text.strip():
        problems.append("only whitespace")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        problems.append("control character present")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    return problems


def emit(text):
    """Write *text* to entry.txt and verify the bytes round-trip."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    payload = text.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        back = handle.read()
    if back != payload:
        raise SystemExit("read-back mismatch: wrote %d bytes, read %d"
                         % (len(payload), len(back)))
    return target


def run_self_checks():
    """Exercise the gate on edge cases; exit non-zero on any surprise."""
    cases = [
        ("empty string", "", False),
        ("whitespace only", "   ", False),
        ("exactly 120 chars", "x" * 120, True),
        ("121 chars", "x" * 121, False),
        ("two lines", "one\ntwo", False),
        ("carriage return", "one\rtwo", False),
        ("control character", "abc\x01def", False),
        ("digits only", "123456", False),
        ("leading space", " advice", False),
        ("trailing space", "advice ", False),
        ("one word", "Begin.", True),
        ("the advice sentence", build_advice(), True),
    ]
    failures = 0
    for label, sample, should_pass in cases:
        problems = find_problems(sample)
        passed = not problems
        ok = passed == should_pass
        print("%-24s expected=%-5s got=%-5s %s"
              % (label, should_pass, passed,
                 "OK" if ok else "FAIL (%s)" % "; ".join(problems)))
        failures += 0 if ok else 1
    print("%d/%d self-checks as expected" % (len(cases) - failures, len(cases)))
    return failures


def entry_point(argv):
    if "--self-test" in argv[1:]:
        sys.exit(1 if run_self_checks() else 0)
    advice = build_advice()
    problems = find_problems(advice)
    if problems:
        print("gate failed: %s" % "; ".join(problems), file=sys.stderr)
        sys.exit(1)
    target = emit(advice)
    print("wrote %d chars to %s" % (len(advice), target))


if __name__ == "__main__":
    entry_point(sys.argv)
