"""Поведінкові перевірки об'єктів матчів і незмінного dataclass."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kzp_lab07.analysis import build_standings
from kzp_lab07.models import GroupMatch, LeagueSummary, PlayoffMatch, Standing


def test_score_setters_accept_zero_and_non_negative_boundary_values() -> None:
    match = GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 0, 0, 0)

    match.home_score = 10_000
    match.away_score = 0
    match.round = 0

    assert (match.home_score, match.away_score, match.round) == (10_000, 0, 0)


@pytest.mark.parametrize(
    ("attribute", "value"),
    [("home_score", -1), ("away_score", -1), ("round", -1)],
)
def test_setters_reject_negative_values(attribute: str, value: int) -> None:
    match = GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 0, 0, 1)

    with pytest.raises(ValueError, match="не може бути від'ємним"):
        setattr(match, attribute, value)


def test_match_equality_repr_str_and_ordering() -> None:
    first = GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1)
    duplicate = GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1)
    different_type = PlayoffMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1)
    later = GroupMatch("Карпати", "Зоря", date(2026, 3, 11), 1, 1, 1)

    assert first == duplicate
    assert first != different_type
    assert first != object()
    assert "Динамо 2:0 Шахтар" in str(first)
    assert repr(first).startswith("GroupMatch(")
    assert first < later


def test_summary_dataclass_is_frozen() -> None:
    summary = LeagueSummary(0, 0, None, 2, (), (), frozenset(), ())

    assert summary == LeagueSummary(0, 0, None, 2, (), (), frozenset(), ())
    assert summary != LeagueSummary(1, 0, None, 2, (), (), frozenset(), ())
    with pytest.raises(FrozenInstanceError):
        summary.match_count = 1


def test_standing_is_frozen_and_has_goal_difference() -> None:
    row = Standing("Динамо", 1, 1, 0, 0, 2, 0, 3)

    assert row.goal_difference == 2
    assert row == Standing("Динамо", 1, 1, 0, 0, 2, 0, 3)
    assert row != Standing("Динамо", 2, 1, 0, 1, 2, 2, 3)
    with pytest.raises(FrozenInstanceError):
        row.points = 4


def test_standings_accept_structural_protocol_without_match_inheritance() -> None:
    class ScoredMatch:
        home = "Динамо"
        away = "Шахтар"
        home_score = 2
        away_score = 0

        def points(self) -> tuple[int, int]:
            return 3, 0

    table = build_standings([ScoredMatch()])

    assert table == (
        Standing("Динамо", 1, 1, 0, 0, 2, 0, 3),
        Standing("Шахтар", 1, 0, 0, 1, 0, 2, 0),
    )
