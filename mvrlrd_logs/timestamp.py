"""Timestamp parsing for log lines."""

import re
from datetime import datetime
from typing import Optional, Tuple

# Common timestamp patterns
# Each pattern returns: (month, day, hour, minute, second, millisecond)
TIMESTAMP_PATTERNS = [
    # Android logcat: 12-25 10:19:03.226
    (r"(\d{2})-(\d{2})\s+(\d{2}):(\d{2}):(\d{2})\.(\d{3})",
     lambda m: (int(m[0]), int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5]))),

    # ISO format: 2024-01-15 10:00:01 or 2024-01-15T10:00:01
    (r"(\d{4})-(\d{2})-(\d{2})[T\s](\d{2}):(\d{2}):(\d{2})",
     lambda m: (int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5]), 0)),

    # Time only: 10:00:01.123 or 10:00:01
    (r"(\d{2}):(\d{2}):(\d{2})(?:\.(\d{3}))?",
     lambda m: (1, 1, int(m[0]), int(m[1]), int(m[2]), int(m[3]) if m[3] else 0)),
]


class TimestampParser:
    """Parse timestamps from log lines."""

    def __init__(self):
        self._compiled_patterns = [
            (re.compile(pattern), extractor)
            for pattern, extractor in TIMESTAMP_PATTERNS
        ]

    def parse(self, line: str) -> Optional[Tuple[int, int, int, int, int, int]]:
        """
        Extract timestamp from log line.

        Returns:
            Tuple of (month, day, hour, minute, second, millisecond) or None
        """
        for pattern, extractor in self._compiled_patterns:
            match = pattern.search(line)
            if match:
                try:
                    return extractor(match.groups())
                except (ValueError, IndexError):
                    continue
        return None

    def to_milliseconds(self, ts: Tuple[int, int, int, int, int, int]) -> int:
        """Convert timestamp tuple to milliseconds for comparison."""
        month, day, hour, minute, second, ms = ts
        # Simplified: just use day + time for comparison within same year
        return (
            day * 24 * 60 * 60 * 1000 +
            hour * 60 * 60 * 1000 +
            minute * 60 * 1000 +
            second * 1000 +
            ms
        )

    def get_gap_seconds(self, ts1: Tuple[int, int, int, int, int, int],
                        ts2: Tuple[int, int, int, int, int, int]) -> float:
        """Get time gap between two timestamps in seconds."""
        ms1 = self.to_milliseconds(ts1)
        ms2 = self.to_milliseconds(ts2)
        return abs(ms2 - ms1) / 1000.0

    def format_gap(self, seconds: float) -> str:
        """Format gap duration for display."""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = seconds % 60
            return f"{minutes}m {secs:.0f}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
