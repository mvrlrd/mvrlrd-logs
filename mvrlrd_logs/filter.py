"""Filter engine with AND/OR logic support."""

import re
from typing import List, Optional, Pattern


class FilterEngine:
    """Engine for filtering log lines with AND/OR logic."""

    def __init__(
        self,
        and_filters: Optional[List[str]] = None,
        or_filters: Optional[List[str]] = None,
        excludes: Optional[List[str]] = None,
        regex_patterns: Optional[List[str]] = None,
        case_insensitive: bool = False,
    ):
        """
        Initialize filter engine.

        Args:
            and_filters: Patterns that ALL must match (AND logic)
            or_filters: Patterns where ANY must match (OR logic)
            excludes: Patterns to exclude (if any matches, line is excluded)
            regex_patterns: Regex patterns for filtering
            case_insensitive: Whether to ignore case in matching
        """
        self.and_filters = and_filters or []
        self.or_filters = or_filters or []
        self.excludes = excludes or []
        self.case_insensitive = case_insensitive

        # Compile regex patterns
        flags = re.IGNORECASE if case_insensitive else 0
        self.compiled_regex: List[Pattern] = []
        for pattern in (regex_patterns or []):
            try:
                self.compiled_regex.append(re.compile(pattern, flags))
            except re.error as e:
                raise ValueError(f"Invalid regex pattern '{pattern}': {e}")

    def _contains(self, line: str, pattern: str) -> bool:
        """Check if line contains pattern (respecting case sensitivity)."""
        if self.case_insensitive:
            return pattern.lower() in line.lower()
        return pattern in line

    def matches(self, line: str) -> bool:
        """
        Check if line matches all filter criteria.

        Logic:
        1. If any exclude pattern matches -> False
        2. If or_filters exist, at least one must match
        3. All and_filters must match
        4. All regex patterns must match

        Returns:
            True if line passes all filters, False otherwise
        """
        # Step 1: Check excludes (if any matches, return False)
        for exclude in self.excludes:
            if self._contains(line, exclude):
                return False

        # Step 2: Check OR filters (if any exist, at least one must match)
        if self.or_filters:
            or_matched = any(self._contains(line, pattern) for pattern in self.or_filters)
            if not or_matched:
                return False

        # Step 3: Check AND filters (all must match)
        for pattern in self.and_filters:
            if not self._contains(line, pattern):
                return False

        # Step 4: Check regex patterns (all must match)
        for regex in self.compiled_regex:
            if not regex.search(line):
                return False

        return True

    def get_highlight_patterns(self) -> List[str]:
        """Get list of patterns to highlight in output."""
        patterns = []
        patterns.extend(self.and_filters)
        patterns.extend(self.or_filters)
        # Note: regex patterns handled separately by formatter
        return patterns

    def has_filters(self) -> bool:
        """Check if any filters are configured."""
        return bool(
            self.and_filters
            or self.or_filters
            or self.excludes
            or self.compiled_regex
        )
