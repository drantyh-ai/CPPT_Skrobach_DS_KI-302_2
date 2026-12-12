"""Аналіз матчів і турнірна таблиця через спільний протокол."""

from collections.abc import Sequence
from dataclasses import dataclass

from .models import LeagueSummary, Match, PointScorer, Standing

DEFAULT_ROUND = 2


@dataclass
class _StandingTotals:
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    points: int = 0


def filter_by_round(
    matches: Sequence[Match],
    round_number: int = DEFAULT_ROUND,
) -> list[Match]:
    """Повертає матчі заданого туру, не змінюючи початкову послідовність."""
    if round_number < 0:
        raise ValueError("Номер туру не може бути від'ємним.")
    return [match for match in matches if match.round == round_number]


def matches_by_round(matches: Sequence[Match]) -> tuple[tuple[int, int], ...]:
    """Підраховує кількість матчів у кожному турі у стабільному порядку."""
    rounds = {match.round for match in matches}
    return tuple(
        (round_number, sum(match.round == round_number for match in matches))
        for round_number in sorted(rounds)
    )


def build_standings(matches: Sequence[PointScorer]) -> tuple[Standing, ...]:
    """Будує таблицю за спільним протоколом без перевірок конкретних підтипів."""
    totals: dict[str, _StandingTotals] = {}
    for match in matches:
        home = totals.setdefault(match.home, _StandingTotals())
        away = totals.setdefault(match.away, _StandingTotals())
        home_points, away_points = match.points()

        home.played += 1
        away.played += 1
        home.goals_for += match.home_score
        home.goals_against += match.away_score
        away.goals_for += match.away_score
        away.goals_against += match.home_score
        home.points += home_points
        away.points += away_points

        if match.home_score > match.away_score:
            home.wins += 1
            away.losses += 1
        elif match.home_score < match.away_score:
            away.wins += 1
            home.losses += 1
        else:
            home.draws += 1
            away.draws += 1

    standings = [
        Standing(
            team=team,
            played=result.played,
            wins=result.wins,
            draws=result.draws,
            losses=result.losses,
            goals_for=result.goals_for,
            goals_against=result.goals_against,
            points=result.points,
        )
        for team, result in totals.items()
    ]
    return tuple(
        sorted(
            standings,
            key=lambda row: (
                -row.points,
                -row.goal_difference,
                -row.goals_for,
                row.team,
            ),
        )
    )


def make_summary(
    matches: Sequence[Match],
    selected_round: int = DEFAULT_ROUND,
) -> LeagueSummary:
    """Обчислює статистику ліги та турнірну таблицю."""
    selected = filter_by_round(matches, selected_round)
    goal_differences = [abs(match.home_score - match.away_score) for match in matches]
    teams = {team for match in matches for team in (match.home, match.away)}
    return LeagueSummary(
        match_count=len(matches),
        total_goals=sum(match.home_score + match.away_score for match in matches),
        max_goal_difference=max(goal_differences, default=None),
        selected_round=selected_round,
        selected_matches=tuple(selected),
        matches_by_round=matches_by_round(matches),
        teams=frozenset(teams),
        standings=build_standings(matches),
    )
