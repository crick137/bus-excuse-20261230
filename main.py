#!/usr/bin/env python3
"""Write the bus's one-sentence excuse to /output/entry.txt."""

import os
import stat
import tempfile
from pathlib import Path

ENTRY = (
    "I saw you waving, but a standing passenger was holding a coffee, "
    "his phone, and the rail with only two hands, and I was not ready "
    "to find out which one he loved least."
)


def validate(entry: str) -> None:
    if not entry:
        raise ValueError("entry must be non-empty")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if not 1 <= len(entry) <= 280:
        raise ValueError(f"entry must be 1-280 characters, got {len(entry)}")


def main() -> None:
    validate(ENTRY)
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"
    data = ENTRY.encode("utf-8")

    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise

    os.chmod(target, 0o644)
    if stat.S_IMODE(target.stat().st_mode) != 0o644:
        raise RuntimeError("entry.txt permissions are not 0644")
    if target.read_bytes() != data:
        raise RuntimeError("read-back verification failed")


if __name__ == "__main__":
    main()
