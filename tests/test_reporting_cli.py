"""Перевірки сумісного звіту, турнірної таблиці та CLI."""

from datetime import date
from pathlib import Path

from kzp_lab07.analysis import make_summary
from kzp_lab07.cli import main
from kzp_lab07.loader import load_matches
from kzp_lab07.models import GroupMatch
from kzp_lab07.reporting import format_report, format_standings, write_report


def test_report_preserves_previous_format_for_variant_data() -> None:
    source = Path(__file__).parents[1] / "data" / "lab07_input.csv"
    expected = (Path(__file__).parents[1] / "reports" / "lab07_summary.txt").read_text(
        encoding="utf-8"
    )

    assert format_report(make_summary(load_matches(source))) == expected


def test_standings_report_is_stable() -> None:
    summary = make_summary(
        [
            GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1),
            GroupMatch("Шахтар", "Динамо", date(2026, 3, 20), 0, 2, 2),
        ]
    )

    assert format_standings(summary) == (
        "ТУРНІРНА ТАБЛИЦЯ\n"
        "Команда | І | В | Н | П | ЗМ | ПМ | Різн. | Очки\n"
        "Динамо | 2 | 2 | 0 | 0 | 4 | 0 | 4 | 6\n"
        "Шахтар | 2 | 0 | 0 | 2 | 0 | 4 | -4 | 0\n"
    )


def test_report_writer_creates_parent_and_writes_utf8_lf(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "report.txt"

    write_report(output, "Звіт\n")

    assert output.read_bytes() == "Звіт\n".encode()


def test_report_describes_empty_round_selection() -> None:
    report = format_report(make_summary([], selected_round=99))

    assert "Матчів у турі 99: 0\n" in report
    assert "Немає матчів для заданого туру.\n" in report


def test_cli_writes_compatible_and_optional_standings_reports(tmp_path: Path) -> None:
    source = tmp_path / "matches.csv"
    source.write_text(
        "home,away,date,home_score,away_score,round\nДинамо,Шахтар,2026-03-10,2,0,1\n",
        encoding="utf-8",
    )
    output = tmp_path / "reports" / "summary.txt"
    standings = tmp_path / "reports" / "standings.txt"

    assert main([str(source), str(output), "--standings-report", str(standings)]) == 0
    assert "Загальна кількість голів: 2\n" in output.read_text(encoding="utf-8")
    assert "ТУРНІРНА ТАБЛИЦЯ\n" in standings.read_text(encoding="utf-8")


def test_cli_returns_nonzero_and_reports_invalid_csv(
    tmp_path: Path,
    capsys,
) -> None:
    source = tmp_path / "invalid.csv"
    source.write_text(
        "home,away,date,home_score,away_score,round\nДинамо,Шахтар,2026-03-10,wrong,0,2\n",
        encoding="utf-8",
    )
    output = tmp_path / "summary.txt"

    assert main([str(source), str(output)]) == 2
    assert "Рядок 2: поле home_score" in capsys.readouterr().err
    assert not output.exists()
