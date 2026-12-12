"""Читання CSV, валідація та створення об'єктів матчів."""

import csv
from datetime import date
from pathlib import Path

from .errors import DataError
from .models import GroupMatch, Match, PlayoffMatch

REQUIRED_FIELDS = (
    "home",
    "away",
    "date",
    "home_score",
    "away_score",
    "round",
)
GROUP_ROUND_MIN = 1
GROUP_ROUND_MAX = 3


def _text_field(row: dict[str, str | None], field: str, row_number: int) -> str:
    """Повертає непорожнє текстове поле або помилку з номером рядка."""
    value = row.get(field)
    if value is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}.")
    normalized = value.strip()
    if not normalized:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути порожнім.")
    return normalized


def _integer_field(row: dict[str, str | None], field: str, row_number: int) -> int:
    """Перетворює невід'ємне ціле поле та зберігає причину помилки."""
    text = _text_field(row, field, row_number)
    try:
        value = int(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути цілим числом.") from error
    if value < 0:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути від'ємним.")
    return value


def _date_field(row: dict[str, str | None], row_number: int) -> date:
    """Перетворює дату ISO та зберігає причину помилки."""
    text = _text_field(row, "date", row_number)
    try:
        value = date.fromisoformat(text)
        if value.isoformat() != text:
            raise ValueError("Очікується канонічний формат YYYY-MM-DD.")
        return value
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: поле date має бути датою у форматі YYYY-MM-DD."
        ) from error


def _build_match(row: dict[str, str | None], row_number: int) -> Match:
    """Перетворює перевірений CSV-рядок на об'єкт потрібного підтипу."""
    home = _text_field(row, "home", row_number)
    away = _text_field(row, "away", row_number)
    match_date = _date_field(row, row_number)
    home_score = _integer_field(row, "home_score", row_number)
    away_score = _integer_field(row, "away_score", row_number)
    round_number = _integer_field(row, "round", row_number)
    is_group_round = GROUP_ROUND_MIN <= round_number <= GROUP_ROUND_MAX
    match_type = GroupMatch if is_group_round else PlayoffMatch
    return match_type(home, away, match_date, home_score, away_score, round_number)


def load_matches(path: Path) -> list[Match]:
    """Читає CSV UTF-8 і повертає перевірені об'єкти матчів.

    Тури 1–3 класифікуються як групові; інші невід'ємні номери турів
    класифікуються як плей-оф.
    Порожній файл і файл лише з правильним заголовком повертають порожній список.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            if reader.fieldnames is None:
                return []
            if tuple(reader.fieldnames) != REQUIRED_FIELDS:
                expected = ", ".join(REQUIRED_FIELDS)
                raise DataError(f"Некоректний заголовок CSV. Очікується: {expected}.")

            matches: list[Match] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(
                        f"Рядок {row_number}: кількість значень не відповідає заголовку."
                    )
                matches.append(_build_match(row, row_number))
            return matches
    except (OSError, UnicodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл {path}: {error}") from error
