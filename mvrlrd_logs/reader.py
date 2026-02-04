"""File reading utilities including tail -f functionality."""

import os
import time
from typing import Iterator


def read_file(path: str) -> Iterator[str]:
    """
    Read file line by line.

    Args:
        path: Path to the file

    Yields:
        Lines from the file (with newline characters preserved)

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            yield line


def tail_file(path: str, interval: float = 0.1) -> Iterator[str]:
    """
    Follow file like tail -f.

    Reads existing content first, then watches for new lines.

    Args:
        path: Path to the file
        interval: Polling interval in seconds

    Yields:
        Lines from the file (with newline characters preserved)

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        # Read existing content
        for line in f:
            yield line

        # Watch for new content
        while True:
            line = f.readline()
            if line:
                yield line
            else:
                # Check if file was truncated (log rotation)
                try:
                    current_pos = f.tell()
                    file_size = os.fstat(f.fileno()).st_size
                    if current_pos > file_size:
                        # File was truncated, seek to beginning
                        f.seek(0)
                except OSError:
                    pass

                time.sleep(interval)
