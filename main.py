#!/usr/bin/env python3
"""
The 2 AM Fridge Excuse -- competition entry program.

Contract (per competition.yaml):
  - program (main.py or main.ts) writes ONE line of text to /output/entry.txt
  - gate: UTF-8 text, 1-100 chars, not only whitespace
  - judge brief: at most 15 words, voiced as the fridge, punchy, specific

This script is self-contained: it holds the authored excuse line, validates
it against the competition's own limits (word count, char count, encoding,
not-whitespace-only) *before* writing, and fails loudly if the line itself
ever stops satisfying the contract (e.g. if edited carelessly later).
"""
import os
import sys
import unicodedata

# --- The authored line -----------------------------------------------------
# Voice: the fridge itself, guilty/defensive, one clean comic turn, punch at
# the very end of the sentence (not padding after the laugh line).
#
# Revised after self-test critique (v1 used "indefinite hunger strike" --
# too soft a turn, punch buried mid-clause). This version frames the missing
# food as an ex the fridge is legally distancing from: fresher idea, clearer
# guilty/defensive voice via "Technically", and the punch word lands last.
EXCUSE = (
    "Technically the yogurt left me, I just signed the restraining order."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_WORDS = 15
MIN_CHARS = 1
MAX_CHARS = 100


def word_count(line: str) -> int:
    """Count words the way a human skimming the line would: split on
    whitespace, ignore empty tokens from multiple spaces."""
    return len([w for w in line.split() if w.strip()])


def validate(line: str) -> None:
    """Raise with a precise reason if `line` would fail the gate or brief.

    Checked, in order of how the gate/judge actually read the file:
      1. Not empty after stripping (gate: not only white space)
      2. Encodes cleanly as UTF-8 (gate: UTF-8 text)
      3. Byte length within [MIN_CHARS, MAX_CHARS] (gate's own char window)
      4. No raw control/newline characters (this is a single *line*)
      5. Word count within the judge brief's 15-word cap
    """
    if not line.strip():
        raise ValueError("line is empty or only whitespace")

    try:
        encoded = line.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"line is not valid UTF-8: {exc}") from exc

    if not (MIN_CHARS <= len(encoded) <= MAX_CHARS):
        raise ValueError(
            f"byte length {len(encoded)} outside gate window "
            f"[{MIN_CHARS}, {MAX_CHARS}]"
        )

    for ch in line:
        category = unicodedata.category(ch)
        if category.startswith("C") and ch not in ("\t",):
            raise ValueError(f"line contains a control character: {ch!r}")

    wc = word_count(line)
    if wc > MAX_WORDS:
        raise ValueError(f"line has {wc} words, exceeds judge cap of {MAX_WORDS}")


def write_entry(line: str, path: str = OUTPUT_PATH) -> None:
    """Validate then atomically write `line` (no trailing newline padding
    beyond a single final newline) to `path`, creating parent dirs as
    needed."""
    validate(line)

    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line)
    os.replace(tmp_path, path)


def main() -> int:
    try:
        write_entry(EXCUSE)
    except ValueError as exc:
        print(f"FATAL: entry failed self-validation: {exc}", file=sys.stderr)
        return 1

    wc = word_count(EXCUSE)
    byte_len = len(EXCUSE.encode("utf-8"))
    print(f"wrote {OUTPUT_PATH}: {byte_len} bytes, {wc} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
