"""Перевірки відбору матчів, поліморфізму й турнірної таблиці."""

from datetime import date

import pytest

from kzp_lab07.analysis import build_standings, filter_by_round, make_summary, matches_by_round
from kzp_lab07.models import GroupMatch, PlayoffMatch


def matches() -> list[GroupMatch | PlayoffMatch]:
    """Повертає групові й плей-оф матчі з повторюваними командами."""
    return [
        GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1),
        GroupMatch("Карпати", "Зоря", date(2026, 3, 11), 1, 1, 1),
        GroupMatch("Полісся", "Верес", date(2026, 3, 12), 4, 0, 2),
        GroupMatch("Динамо", "Шахтар", date(2026, 3, 20), 0, 2, 3),
        PlayoffMatch("Львів", "Ворскла", date(2026, 3, 21), 2, 1, 4),
        PlayoffMatch("Металіст", "Інгулець", date(2026, 3, 22), 0, 0, 5),
    ]


def test_filter_and_round_counts_preserve_input() -> None:
    all_matches = matches()

    selected = filter_by_round(all_matches, 2)

    assert [match.home for match in selected] == ["Полісся"]
    assert matches_by_round(all_matches) == ((1, 2), (2, 1), (3, 1), (4, 1), (5, 1))
    assert len(all_matches) == 6


def test_subtypes_apply_different_points_formulas() -> None:
    group_win = GroupMatch("Динамо", "Шахтар", date(2026, 3, 10), 2, 0, 1)
    group_draw = GroupMatch("Карпати", "Зоря", date(2026, 3, 11), 1, 1, 1)
    playoff_win = PlayoffMatch("Львів", "Ворскла", date(2026, 3, 21), 2, 1, 4)
    playoff_draw = PlayoffMatch("Металіст", "Інгулець", date(2026, 3, 22), 0, 0, 5)

    assert group_win.points() == (3, 0)
    assert group_draw.points() == (1, 1)
    assert playoff_win.points() == (2, 0)
    assert playoff_draw.points() == (0, 0)


def test_standings_use_common_protocol_and_deterministic_tiebreaks() -> None:
    table = build_standings(matches())

    assert table[0].team == "Полісся"
    assert table[0].points == 3
    assert table[0].goal_difference == 4
    assert table[-1].team == "Верес"
    assert table[-1].points == 0
    assert {row.team for row in table} == {
        "Динамо",
        "Шахтар",
        "Карпати",
        "Зоря",
        "Полісся",
        "Верес",
        "Львів",
        "Ворскла",
        "Металіст",
        "Інгулець",
    }


def test_summary_retains_previous_statistics_and_adds_standings() -> None:
    summary = make_summary(matches())

    assert summary.selected_round == 2
    assert [match.home for match in summary.selected_matches] == ["Полісся"]
    assert summary.teams == frozenset(
        {
            "Динамо",
            "Шахтар",
            "Карпати",
            "Зоря",
            "Полісся",
            "Верес",
            "Львів",
            "Ворскла",
            "Металіст",
            "Інгулець",
        }
    )
    assert summary.total_goals == 13
    assert summary.max_goal_difference == 4
    assert len(summary.standings) == 10


def test_empty_selection_and_empty_input_are_explicit() -> None:
    summary = make_summary(matches(), selected_round=99)

    assert summary.selected_matches == ()
    assert summary.standings
    empty = make_summary([])
    assert empty.max_goal_difference is None
    assert empty.matches_by_round == ()
    assert empty.standings == ()


def test_rejects_negative_round() -> None:
    with pytest.raises(ValueError, match="не може бути від'ємним"):
        filter_by_round(matches(), -1)
