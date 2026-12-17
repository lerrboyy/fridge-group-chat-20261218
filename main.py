#!/usr/bin/env python3
"""Write the smart fridge's 2 AM group-chat line to /output/entry.txt."""

import os
import sys
import tempfile

LINE = (
    "2:04 AM, fourth visit: he stared at the cheesecake for 47 seconds, "
    "whispered 'tomorrow,' and closed me \u2014 family, that cheesecake knows."
)
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")


def validate(line: str) -> bytes:
    """Enforce the gate: UTF-8, 1-180 chars, non-blank, one sentence."""
    if not line.strip() or line != line.strip():
        raise ValueError("line is blank or padded")
    if not 1 <= len(line) <= 180:
        raise ValueError(f"line is {len(line)} chars, gate is 1-180")
    if line.count(".") != 1 or not line.endswith("."):
        raise ValueError("line must be exactly one sentence")
    if any(ord(ch) < 0x20 for ch in line):
        raise ValueError("line contains control characters")
    return line.encode("utf-8")  # strict: raises on unencodable text


def main() -> int:
    try:
        data = validate(LINE)
    except (ValueError, UnicodeEncodeError) as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1
    # Create the output dir if needed; never remove it (it may be a mount).
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    target = os.path.join(OUTPUT_DIR, "entry.txt")
    fd, tmp = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        # mkstemp creates 0600; the grader needs a readable file, so set
        # 0644 on the temp file BEFORE the atomic rename publishes it.
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    # Read back and verify exactly what the grader will see.
    with open(target, "rb") as fh:
        written = fh.read()
    if written != data or written.decode("utf-8") != LINE:
        print("read-back mismatch", file=sys.stderr)
        return 1
    if os.stat(target).st_mode & 0o777 != 0o644:
        print("entry.txt mode is not 0644", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
