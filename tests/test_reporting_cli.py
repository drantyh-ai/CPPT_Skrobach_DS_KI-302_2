"""Перевірки формування звіту та командного інтерфейсу."""

from datetime import date
from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.cli import main
from kzp_lab06.loader import MatchRecord
from kzp_lab06.reporting import format_report, write_report


def sample_records() -> list[MatchRecord]:
    """Повертає записи для перевірки звіту."""
    return [
        {
            "home": "Динамо, ветерани",
            "away": "Шахтар",
            "date": date(2026, 3, 10),
            "home_score": 0,
            "away_score": 0,
            "round": 2,
        },
        {
            "home": "Полісся",
            "away": "Верес",
            "date": date(2026, 3, 11),
            "home_score": 4,
            "away_score": 0,
            "round": 2,
        },
    ]


def test_report_is_stable_and_includes_required_statistics() -> None:
    summary = make_summary(sample_records())

    assert format_report(summary) == (
        "ЗВІТ: СПОРТИВНА ЛІГА\n"
        "Матчів у файлі: 2\n"
        "Матчів у турі 2: 2\n"
        "Матчі за турами:\n"
        "  Тур 2: 2\n"
        "Унікальних команд: 4\n"
        "Команди: Верес, Динамо, ветерани, Полісся, Шахтар\n"
        "Загальна кількість голів: 4\n"
        "Найбільша різниця рахунку: 4\n"
        "Матчі вибраного туру:\n"
        "  2026-03-10: Динамо, ветерани 0:0 Шахтар\n"
        "  2026-03-11: Полісся 4:0 Верес\n"
    )


def test_report_writer_creates_parent_and_writes_utf8_lf(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "report.txt"

    write_report(output, "Звіт\n")

    assert output.read_bytes() == "Звіт\n".encode()


def test_report_describes_empty_round_selection() -> None:
    report = format_report(make_summary([], selected_round=99))

    assert "Матчів у турі 99: 0\n" in report
    assert "Немає матчів для заданого туру.\n" in report


def test_cli_writes_report_for_valid_input(tmp_path: Path) -> None:
    source = tmp_path / "matches.csv"
    source.write_text(
        "home,away,date,home_score,away_score,round\nДинамо,Шахтар,2026-03-10,2,0,2\n",
        encoding="utf-8",
    )
    output = tmp_path / "reports" / "summary.txt"

    assert main([str(source), str(output)]) == 0
    assert "Загальна кількість голів: 2\n" in output.read_text(encoding="utf-8")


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
