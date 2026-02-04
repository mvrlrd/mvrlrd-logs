"""Output formatting with color support."""

import os
import re
import sys
from typing import List, Optional, Tuple

from mvrlrd_logs.timestamp import TimestampParser


class Colors:
    """ANSI color codes."""
    RESET = "\033[0m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BOLD = "\033[1m"

    # Background colors for highlighting
    BG_YELLOW = "\033[43m"
    BG_RED = "\033[41m"

    # Bright/bold variants
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"


class Formatter:
    """Format log lines with highlighting and line numbers."""

    # Rotate through these colors for different patterns
    HIGHLIGHT_COLORS = [
        Colors.BG_YELLOW + Colors.BOLD,
        Colors.BRIGHT_RED + Colors.BOLD,
        Colors.BRIGHT_GREEN + Colors.BOLD,
        Colors.CYAN + Colors.BOLD,
        Colors.MAGENTA + Colors.BOLD,
    ]

    def __init__(
        self,
        show_line_numbers: bool = False,
        highlight_patterns: Optional[List[str]] = None,
        no_color: bool = False,
        gap_threshold: Optional[float] = None,
    ):
        """
        Initialize formatter.

        Args:
            show_line_numbers: Whether to show line numbers
            highlight_patterns: Patterns to highlight in output
            no_color: Force disable color output
            gap_threshold: Show separator when time gap exceeds this (seconds)
        """
        self.show_line_numbers = show_line_numbers
        self.highlight_patterns = highlight_patterns or []
        self.use_color = self._should_use_color(no_color)
        self.gap_threshold = gap_threshold
        self.timestamp_parser = TimestampParser() if gap_threshold else None
        self._last_timestamp: Optional[Tuple[int, int, int, int, int, int]] = None

    def _should_use_color(self, no_color: bool) -> bool:
        """Determine if color output should be used."""
        if no_color:
            return False

        # Check NO_COLOR environment variable (standard)
        if os.environ.get("NO_COLOR"):
            return False

        # Check if stdout is a terminal
        if not sys.stdout.isatty():
            return False

        # Check TERM environment variable
        term = os.environ.get("TERM", "")
        if term == "dumb":
            return False

        return True

    def _highlight_pattern(self, line: str, pattern: str, color: str) -> str:
        """Highlight occurrences of pattern in line."""
        if not self.use_color:
            return line

        # Escape special regex characters in pattern for literal matching
        escaped = re.escape(pattern)

        def replacer(match):
            return f"{color}{match.group(0)}{Colors.RESET}"

        return re.sub(escaped, replacer, line, flags=re.IGNORECASE)

    def _make_gap_separator(self, gap_seconds: float) -> str:
        """Create a visual separator showing time gap."""
        gap_str = self.timestamp_parser.format_gap(gap_seconds)
        separator = f"─── {gap_str} ───"

        if self.use_color:
            return f"{Colors.YELLOW}{Colors.BOLD}{'─' * 20} ⏱ {gap_str} {'─' * 20}{Colors.RESET}\n"
        else:
            return f"{'─' * 20} [{gap_str}] {'─' * 20}\n"

    def format_line(self, line: str, line_number: int) -> str:
        """
        Format a log line for output.

        Args:
            line: The log line (may or may not end with newline)
            line_number: Line number in the file

        Returns:
            Formatted line ready for output (may include gap separator)
        """
        prefix_output = ""

        # Check for time gap
        if self.gap_threshold and self.timestamp_parser:
            current_ts = self.timestamp_parser.parse(line)
            if current_ts and self._last_timestamp:
                gap = self.timestamp_parser.get_gap_seconds(self._last_timestamp, current_ts)
                if gap >= self.gap_threshold:
                    prefix_output = self._make_gap_separator(gap)
            if current_ts:
                self._last_timestamp = current_ts

        result = line

        # Apply highlighting for each pattern
        for i, pattern in enumerate(self.highlight_patterns):
            if pattern:  # Skip empty patterns
                color_idx = i % len(self.HIGHLIGHT_COLORS)
                color = self.HIGHLIGHT_COLORS[color_idx]
                result = self._highlight_pattern(result, pattern, color)

        # Add line number prefix
        if self.show_line_numbers:
            # Strip trailing newline temporarily
            has_newline = result.endswith("\n")
            if has_newline:
                result = result[:-1]

            if self.use_color:
                prefix = f"{Colors.CYAN}{line_number:6d}{Colors.RESET}: "
            else:
                prefix = f"{line_number:6d}: "

            result = prefix + result

            if has_newline:
                result += "\n"

        # Ensure line ends with newline
        if not result.endswith("\n"):
            result += "\n"

        return prefix_output + result
