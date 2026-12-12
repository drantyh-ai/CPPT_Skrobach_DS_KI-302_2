"""Командний інтерфейс пакета лабораторної роботи №7."""

import argparse
import sys
from pathlib import Path

from .analysis import DEFAULT_ROUND, make_summary
from .errors import DataError
from .loader import load_matches
from .reporting import format_report, format_standings, write_report


def _print_error(message: str) -> None:
    """Виводить повідомлення про помилку в UTF-8 у стандартний потік помилок."""
    reconfigure = getattr(sys.stderr, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")
    print(message, file=sys.stderr)


def _non_negative_round(value: str) -> int:
    """Перетворює аргумент туру та відхиляє від'ємне значення."""
    try:
        round_number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("тур має бути цілим числом") from error
    if round_number < 0:
        raise argparse.ArgumentTypeError("тур не може бути від'ємним")
    return round_number


def main(argv: list[str] | None = None) -> int:
    """Обробляє аргументи, аналізує CSV і записує звіт."""
    parser = argparse.ArgumentParser(description="Звіт за матчами спортивної ліги.")
    parser.add_argument("input_csv", type=Path, help="шлях до вхідного CSV")
    parser.add_argument("output_report", type=Path, help="шлях до текстового звіту")
    parser.add_argument(
        "--round",
        type=_non_negative_round,
        default=DEFAULT_ROUND,
        dest="selected_round",
        help=f"номер туру для відбору (типово: {DEFAULT_ROUND})",
    )
    parser.add_argument(
        "--standings-report",
        type=Path,
        help="необов'язковий шлях до окремого звіту з турнірною таблицею",
    )
    args = parser.parse_args(argv)

    try:
        summary = make_summary(load_matches(args.input_csv), args.selected_round)
        write_report(args.output_report, format_report(summary))
        if args.standings_report is not None:
            write_report(args.standings_report, format_standings(summary))
    except DataError as error:
        _print_error(f"Помилка даних: {error}")
        return 2
    except OSError as error:
        _print_error(f"Помилка запису звіту: {error}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
