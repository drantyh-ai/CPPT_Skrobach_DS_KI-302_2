"""Відбір матчів і обчислення статистики спортивної ліги."""

from collections.abc import Sequence
from typing import TypedDict

from .loader import MatchRecord

DEFAULT_ROUND = 2
NUMERIC_METRICS = frozenset({"home_score", "away_score"})


class MatchSummary(TypedDict):
    """Результат аналізу всіх матчів і заданого туру."""

    match_count: int
    total_goals: int
    max_goal_difference: int | None
    selected_round: int
    selected_matches: list[MatchRecord]
    matches_by_round: dict[int, int]
    teams: set[str]
    metrics: dict[str, int]


def filter_by_round(
    records: Sequence[MatchRecord],
    round_number: int = DEFAULT_ROUND,
) -> list[MatchRecord]:
    """Повертає матчі заданого туру, не змінюючи початкову послідовність."""
    if round_number < 0:
        raise ValueError("Номер туру не може бути від'ємним.")
    return [record for record in records if record["round"] == round_number]


def matches_by_round(records: Sequence[MatchRecord]) -> dict[int, int]:
    """Підраховує кількість матчів у кожному турі у стабільному порядку."""
    rounds = {record["round"] for record in records}
    return {
        round_number: sum(record["round"] == round_number for record in records)
        for round_number in sorted(rounds)
    }


def make_summary(
    records: Sequence[MatchRecord],
    *metrics: str,
    selected_round: int = DEFAULT_ROUND,
    **labels: str,
) -> MatchSummary:
    """Обчислює статистику ліги та довільні суми для вибраного туру.

    Метрики ``home_score`` і ``away_score`` підсумовуються лише для матчів
    вибраного туру. Назви у ``labels`` мають відповідати переданим метрикам.
    """
    unknown_metrics = set(metrics) - NUMERIC_METRICS
    if unknown_metrics:
        raise ValueError(f"Невідомі числові метрики: {', '.join(sorted(unknown_metrics))}.")
    unknown_labels = set(labels) - set(metrics)
    if unknown_labels:
        raise ValueError(
            f"Мітка задана для невідомої метрики: {', '.join(sorted(unknown_labels))}."
        )

    selected = filter_by_round(records, selected_round)
    rounds = matches_by_round(records)
    teams = {team for record in records for team in (record["home"], record["away"])}
    goal_differences = [abs(record["home_score"] - record["away_score"]) for record in records]
    metric_totals = {
        labels.get(metric, metric): sum(record[metric] for record in selected) for metric in metrics
    }

    return {
        "match_count": len(records),
        "total_goals": sum(record["home_score"] + record["away_score"] for record in records),
        "max_goal_difference": max(goal_differences, default=None),
        "selected_round": selected_round,
        "selected_matches": selected,
        "matches_by_round": rounds,
        "teams": teams,
        "metrics": metric_totals,
    }
