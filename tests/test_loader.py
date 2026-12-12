"""Перевірки читання CSV та створення об'єктів спортивної ліги."""

import csv
from datetime import date
from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import REQUIRED_FIELDS, load_matches
from kzp_lab07.models import GroupMatch, PlayoffMatch


def write_csv(path: Path, rows: list[str]) -> Path:
    """Створює CSV із заданими рядками для тесту."""
    path.write_text(",".join(REQUIRED_FIELDS) + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("round_number", "match_type"),
    [(0, PlayoffMatch), (1, GroupMatch), (3, GroupMatch), (4, PlayoffMatch)],
)
def test_classifies_round_boundaries(
    tmp_path: Path,
    round_number: int,
    match_type: type[GroupMatch] | type[PlayoffMatch],
) -> None:
    path = write_csv(
        tmp_path / "matches.csv",
        [f'"Динамо, ветерани",Шахтар,2026-03-10,0,0,{round_number}'],
    )

    loaded = load_matches(path)

    assert loaded == [
        match_type("Динамо, ветерани", "Шахтар", date(2026, 3, 10), 0, 0, round_number)
    ]


@pytest.mark.parametrize("contents", ["", ",".join(REQUIRED_FIELDS) + "\n"])
def test_empty_csv_and_header_only_return_empty_list(
    tmp_path: Path,
    contents: str,
) -> None:
    path = tmp_path / "empty.csv"
    path.write_text(contents, encoding="utf-8")

    assert load_matches(path) == []


def test_rejects_missing_header_column(tmp_path: Path) -> None:
    path = tmp_path / "missing-column.csv"
    path.write_text("home,away,date,home_score,round\n", encoding="utf-8")

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_matches(path)


def test_invalid_number_has_row_field_and_cause(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path / "invalid-number.csv",
        ["Динамо,Шахтар,2026-03-10,not-a-score,0,1"],
    )

    with pytest.raises(DataError, match="Рядок 2: поле home_score") as error:
        load_matches(path)

    assert isinstance(error.value.__cause__, ValueError)


def test_invalid_date_has_row_field_and_cause(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path / "invalid-date.csv",
        ["Динамо,Шахтар,20260310,2,0,1"],
    )

    with pytest.raises(DataError, match="Рядок 2: поле date") as error:
        load_matches(path)

    assert isinstance(error.value.__cause__, ValueError)


def test_malformed_csv_retains_csv_error_cause(tmp_path: Path) -> None:
    path = tmp_path / "malformed.csv"
    path.write_text(
        ",".join(REQUIRED_FIELDS) + '\n"Динамо,Шахтар,2026-03-10,2,0,1\n',
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Не вдалося прочитати CSV-файл") as error:
        load_matches(path)

    assert isinstance(error.value.__cause__, csv.Error)


def test_missing_value_has_row_and_field(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path / "missing-value.csv",
        ["Динамо,Шахтар,2026-03-10,2,,1"],
    )

    with pytest.raises(DataError, match="Рядок 2: поле away_score"):
        load_matches(path)


@pytest.mark.parametrize(
    ("row", "field"),
    [
        ("Динамо,Шахтар,2026-03-10,-1,0,1", "home_score"),
        ("Динамо,Шахтар,2026-03-10,1,0,-1", "round"),
    ],
)
def test_rejects_negative_scores_and_round(
    tmp_path: Path,
    row: str,
    field: str,
) -> None:
    path = write_csv(tmp_path / "negative.csv", [row])

    with pytest.raises(DataError, match=field):
        load_matches(path)


def test_rejects_extra_csv_value(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path / "extra-value.csv",
        ["Динамо,Шахтар,2026-03-10,2,0,1,unexpected"],
    )

    with pytest.raises(DataError, match="кількість значень"):
        load_matches(path)


def test_missing_file_retains_os_error_cause(tmp_path: Path) -> None:
    with pytest.raises(DataError, match="Не вдалося прочитати CSV-файл") as error:
        load_matches(tmp_path / "missing.csv")

    assert isinstance(error.value.__cause__, OSError)
