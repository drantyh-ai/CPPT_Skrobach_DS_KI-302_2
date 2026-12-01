"""Читання, перетворення та перевірка записів CSV спортивної ліги."""

import csv
from datetime import date
from pathlib import Path
from typing import TypedDict

from .errors import DataError

REQUIRED_FIELDS = (
    "home",
    "away",
    "date",
    "home_score",
    "away_score",
    "round",
)


class MatchRecord(TypedDict):
    """Типізований запис матчу спортивної ліги."""

    home: str
    away: str
    date: date
    home_score: int
    away_score: int
    round: int


def _text_field(row: dict[str, str | None], field: str, row_number: int) -> str:
    """Повертає непорожнє текстове поле або помилку з номером рядка."""
    value = row.get(field)
    if value is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}.")
    normalized = value.strip()
    if not normalized:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути порожнім.")
    return normalized


def _integer_field(
    row: dict[str, str | None],
    field: str,
    row_number: int,
) -> int:
    """Перетворює невід'ємне ціле поле та зберігає причину помилки."""
    text = _text_field(row, field, row_number)
    try:
        value = int(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути цілим числом.") from error
    if value < 0:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути від'ємним.")
    return value


def _date_field(row: dict[str, str | None], field: str, row_number: int) -> date:
    """Перетворює дату ISO та зберігає причину помилки."""
    text = _text_field(row, field, row_number)
    try:
        value = date.fromisoformat(text)
        if value.isoformat() != text:
            raise ValueError("Очікується канонічний формат YYYY-MM-DD.")
        return value
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: поле {field} має бути датою у форматі YYYY-MM-DD."
        ) from error


def load_records(path: Path) -> list[MatchRecord]:
    """Читає CSV UTF-8 через DictReader та повертає перевірені записи.

    Порожній файл і файл лише із заголовком повертають порожній список.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            if reader.fieldnames is None:
                return []
            if tuple(reader.fieldnames) != REQUIRED_FIELDS:
                expected = ", ".join(REQUIRED_FIELDS)
                raise DataError(f"Некоректний заголовок CSV. Очікується: {expected}.")

            records: list[MatchRecord] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(
                        f"Рядок {row_number}: кількість значень не відповідає заголовку."
                    )

                records.append(
                    {
                        "home": _text_field(row, "home", row_number),
                        "away": _text_field(row, "away", row_number),
                        "date": _date_field(row, "date", row_number),
                        "home_score": _integer_field(row, "home_score", row_number),
                        "away_score": _integer_field(row, "away_score", row_number),
                        "round": _integer_field(row, "round", row_number),
                    }
                )
            return records
    except (OSError, UnicodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл {path}: {error}") from error
