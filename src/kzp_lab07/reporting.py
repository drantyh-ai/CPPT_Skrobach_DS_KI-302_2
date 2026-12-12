"""Форматування та запис сумісного звіту і турнірної таблиці."""

from pathlib import Path

from .models import LeagueSummary


def format_report(summary: LeagueSummary) -> str:
    """Форматує звіт у початковому детермінованому форматі."""
    difference = summary.max_goal_difference
    difference_text = "немає даних" if difference is None else str(difference)
    lines = [
        "ЗВІТ: СПОРТИВНА ЛІГА",
        f"Матчів у файлі: {summary.match_count}",
        f"Матчів у турі {summary.selected_round}: {len(summary.selected_matches)}",
        "Матчі за турами:",
    ]
    lines.extend(
        f"  Тур {round_number}: {count}" for round_number, count in summary.matches_by_round
    )
    lines.extend(
        [
            f"Унікальних команд: {len(summary.teams)}",
            f"Команди: {', '.join(sorted(summary.teams))}",
            f"Загальна кількість голів: {summary.total_goals}",
            f"Найбільша різниця рахунку: {difference_text}",
            "Матчі вибраного туру:",
        ]
    )
    lines.extend(f"  {match}" for match in summary.selected_matches)
    if not summary.selected_matches:
        lines.append("  Немає матчів для заданого туру.")
    return "\n".join(lines) + "\n"


def format_standings(summary: LeagueSummary) -> str:
    """Форматує турнірну таблицю у стабільному порядку."""
    lines = [
        "ТУРНІРНА ТАБЛИЦЯ",
        "Команда | І | В | Н | П | ЗМ | ПМ | Різн. | Очки",
    ]
    lines.extend(
        f"{row.team} | {row.played} | {row.wins} | {row.draws} | {row.losses} "
        f"| {row.goals_for} | {row.goals_against} | {row.goal_difference} | {row.points}"
        for row in summary.standings
    )
    if not summary.standings:
        lines.append("Немає даних для турнірної таблиці.")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює батьківський каталог і записує звіт у UTF-8 з LF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
