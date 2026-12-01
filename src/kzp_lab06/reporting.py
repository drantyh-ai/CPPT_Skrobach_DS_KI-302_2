"""Формування та запис стабільного текстового звіту."""

from pathlib import Path

from .analysis import MatchSummary


def format_report(summary: MatchSummary) -> str:
    """Форматує підсумок ліги з детермінованим порядком рядків."""
    difference = summary["max_goal_difference"]
    difference_text = "немає даних" if difference is None else str(difference)
    lines = [
        "ЗВІТ: СПОРТИВНА ЛІГА",
        f"Матчів у файлі: {summary['match_count']}",
        (f"Матчів у турі {summary['selected_round']}: {len(summary['selected_matches'])}"),
        "Матчі за турами:",
    ]
    lines.extend(
        f"  Тур {round_number}: {count}"
        for round_number, count in summary["matches_by_round"].items()
    )
    lines.extend(
        [
            f"Унікальних команд: {len(summary['teams'])}",
            f"Команди: {', '.join(sorted(summary['teams']))}",
            f"Загальна кількість голів: {summary['total_goals']}",
            f"Найбільша різниця рахунку: {difference_text}",
            "Матчі вибраного туру:",
        ]
    )
    lines.extend(
        "  "
        f"{match['date'].isoformat()}: {match['home']} "
        f"{match['home_score']}:{match['away_score']} {match['away']}"
        for match in summary["selected_matches"]
    )
    if not summary["selected_matches"]:
        lines.append("  Немає матчів для заданого туру.")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює батьківський каталог і записує звіт у UTF-8 з LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
