#!/usr/bin/env python3
"""Best Excuse entry writer.

This little program has exactly one job: to put a single excuse line
into the file the grader reads, and to refuse to do so if anything
about that line looks even slightly off.

Why all the fuss over one sentence? Because a one-line bounty is won
or lost on exactness. A stray newline, a missing character, or a
quietly re-encoded dash would change the text the judges see, and
there is no second chance to explain what the line was supposed to
say. So the script checks the line three different ways before it
ever touches the output file, and then it checks the file again
afterwards, just to be certain the bytes on disk are the bytes
it intended to write.

The excuse itself blames the alarm clock, which is a classic move:
nobody can prove an alarm did not quietly give up after years of
being snoozed, and the image of a tiny clock handing in its notice
is funnier than any elaborate story about traffic or weather.
"""

import hashlib
import os
import sys

# The entry line. It must stay exactly as written here, punctuation
# and all, because the checks below pin it down character by character.
ENTRY = "My alarm did not fail — it filed for early retirement after five years of my snooze abuse."

# These three numbers describe the entry above. They were worked out
# from the line itself, so if the line ever changes, all three must
# change with it or the script will (correctly) refuse to run.
EXPECTED_CHARS = 90
EXPECTED_BYTES = 92
EXPECTED_SHA256 = "86cc043b967881498dab3e4fcd1591b965486f3d66420d18c42d7bdcdff3d543"

# Where the grader looks for the finished entry.
OUT_PATH = "/output/entry.txt"


def fail(message):
    """Print an error to stderr and stop with a nonzero exit code."""
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    # First, make sure the line is really a single line. A newline or
    # carriage return hiding inside it would split the entry in two,
    # and the gate only allows one line of 1 to 140 characters.
    if "\n" in ENTRY or "\r" in ENTRY:
        fail("entry must not contain a newline or carriage return")

    # Next, count the characters. The gate allows 1 to 140, and this
    # entry is deliberately well inside that window at ninety.
    if len(ENTRY) != EXPECTED_CHARS:
        fail(f"expected {EXPECTED_CHARS} chars, got {len(ENTRY)}")
    if not 1 <= len(ENTRY) <= 140:
        fail("entry must be between 1 and 140 characters")

    # A quick sanity check on top of the counts above: an entry made
    # of nothing but spaces would pass a length check while saying
    # nothing at all, so make sure there is real text in here.
    if not ENTRY.strip():
        fail("entry must not be blank or whitespace only")

    # Then count the bytes. The em dash takes three bytes in UTF-8
    # while counting as one character, which is why the byte count
    # here is two higher than the character count.
    data = ENTRY.encode("utf-8")
    if len(data) != EXPECTED_BYTES:
        fail(f"expected {EXPECTED_BYTES} bytes, got {len(data)}")

    # Finally, pin the exact bytes with a hash. This catches any
    # silent change at all, even one a character count would miss,
    # such as a swapped word or a different dash.
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(f"sha256 mismatch: expected {EXPECTED_SHA256}, got {digest}")

    # Write straight to the destination path. Writing directly keeps
    # the file permissions under our control; going through a
    # temporary file and renaming it would leave the final file with
    # the temporary file's stricter mode instead.
    with open(OUT_PATH, "wb") as handle:
        handle.write(data)

    # The grader expects the entry file to be readable, so set the
    # mode explicitly to 0644 rather than trusting the default.
    os.chmod(OUT_PATH, 0o644)

    # Read the file back and confirm it is exactly what we wrote.
    # Both the contents and the permissions get checked here, so a
    # partial write or a wrong mode cannot slip through unnoticed.
    with open(OUT_PATH, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("read-back mismatch: file contents differ from entry")
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        fail("read-back sha256 mismatch")
    mode = os.stat(OUT_PATH).st_mode & 0o777
    if mode != 0o644:
        fail(f"expected file mode 0644, got {oct(mode)}")

    print(f"OK: wrote {len(ENTRY)} chars / {len(data)} bytes to {OUT_PATH}")
    print(f"OK: sha256 {digest} mode 0644")


if __name__ == "__main__":
    main()
