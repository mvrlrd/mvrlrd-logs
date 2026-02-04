"""CLI argument parsing and main entry point."""

import argparse
import sys
from typing import List, Optional

from mvrlrd_logs.filter import FilterEngine
from mvrlrd_logs.reader import read_file, tail_file
from mvrlrd_logs.formatter import Formatter


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="logview",
        description="Утилита для просмотра и фильтрации логов с поддержкой AND/OR фильтров",
        epilog="""
Примеры:
  logview app.log --filter "ERROR"
  logview app.log --filter "ERROR" --filter "database"   # AND логика
  logview app.log --or "ERROR" --or "WARNING"            # OR логика
  logview app.log --or "ERROR" --or "WARNING" --filter "user_id"
  logview app.log --follow                               # Live tail
  logview app.log --filter "ERROR" --exclude "DEBUG"
  logview app.log --regex "user_\\d+"
  logview app.log --filter "ERROR" --gap 1               # Разделитель при паузе >1сек
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "file",
        help="Путь к лог файлу",
    )

    parser.add_argument(
        "--filter", "-f",
        action="append",
        dest="and_filters",
        metavar="PATTERN",
        default=[],
        help="Фильтр (AND логика - все условия должны совпасть). Можно указать несколько раз.",
    )

    parser.add_argument(
        "--or", "-o",
        action="append",
        dest="or_filters",
        metavar="PATTERN",
        default=[],
        help="Фильтр (OR логика - любое из условий). Можно указать несколько раз.",
    )

    parser.add_argument(
        "--exclude", "-e",
        action="append",
        dest="excludes",
        metavar="PATTERN",
        default=[],
        help="Исключить строки содержащие паттерн. Можно указать несколько раз.",
    )

    parser.add_argument(
        "--regex", "-r",
        action="append",
        dest="regex_patterns",
        metavar="REGEX",
        default=[],
        help="Regex паттерн для фильтрации. Можно указать несколько раз.",
    )

    parser.add_argument(
        "--follow", "-F",
        action="store_true",
        help="Следить за файлом (как tail -f)",
    )

    parser.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Игнорировать регистр при фильтрации",
    )

    parser.add_argument(
        "-n", "--line-numbers",
        action="store_true",
        help="Показывать номера строк",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Отключить цветной вывод",
    )

    parser.add_argument(
        "--gap", "-g",
        type=float,
        metavar="SECONDS",
        help="Показывать разделитель если между строками прошло больше N секунд",
    )

    return parser


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI."""
    parser = create_parser()
    parsed = parser.parse_args(args)

    # Create filter engine
    filter_engine = FilterEngine(
        and_filters=parsed.and_filters or [],
        or_filters=parsed.or_filters or [],
        excludes=parsed.excludes or [],
        regex_patterns=parsed.regex_patterns or [],
        case_insensitive=parsed.ignore_case,
    )

    # Create formatter
    formatter = Formatter(
        show_line_numbers=parsed.line_numbers,
        highlight_patterns=filter_engine.get_highlight_patterns(),
        no_color=parsed.no_color,
        gap_threshold=parsed.gap,
    )

    # Choose reader
    if parsed.follow:
        reader = tail_file(parsed.file)
    else:
        reader = read_file(parsed.file)

    try:
        line_number = 0
        for line in reader:
            line_number += 1
            if filter_engine.matches(line):
                output = formatter.format_line(line, line_number)
                print(output, end="")
                sys.stdout.flush()
    except FileNotFoundError:
        print(f"Ошибка: файл '{parsed.file}' не найден", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        # Graceful exit on Ctrl+C
        print()
        return 0
    except BrokenPipeError:
        # Handle pipe closed (e.g., piping to head)
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
