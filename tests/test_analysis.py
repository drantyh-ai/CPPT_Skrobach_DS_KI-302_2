"""Перевірки відбору та статистики матчів."""

from datetime import date

import pytest

from kzp_lab06.analysis import filter_by_round, make_summary, matches_by_round
from kzp_lab06.loader import MatchRecord


def records() -> list[MatchRecord]:
    """Повертає набір із дублями, граничним рахунком і кількома турами."""
    return [
        {
            "home": "Динамо",
            "away": "Шахтар",
            "date": date(2026, 3, 10),
            "home_score": 2,
            "away_score": 0,
            "round": 1,
        },
        {
            "home": "Полісся",
            "away": "Верес",
            "date": date(2026, 3, 12),
            "home_score": 4,
            "away_score": 0,
            "round": 2,
        },
        {
            "home": "Динамо",
            "away": "Шахтар",
            "date": date(2026, 3, 20),
            "home_score": 0,
            "away_score": 2,
            "round": 3,
        },
    ]


def test_filter_and_round_counts_preserve_input() -> None:
    matches = records()

    selected = filter_by_round(matches, 2)

    assert [match["home"] for match in selected] == ["Полісся"]
    assert matches_by_round(matches) == {1: 1, 2: 1, 3: 1}
    assert len(matches) == 3


def test_summary_uses_default_round_and_distinct_team_set() -> None:
    summary = make_summary(records())

    assert summary["selected_round"] == 2
    assert [match["home"] for match in summary["selected_matches"]] == ["Полісся"]
    assert summary["teams"] == {"Динамо", "Шахтар", "Полісся", "Верес"}
    assert summary["total_goals"] == 8
    assert summary["max_goal_difference"] == 4


def test_varargs_default_and_kwargs_metrics_are_supported() -> None:
    summary = make_summary(
        records(),
        "home_score",
        "away_score",
        home_score="Голи господарів",
        away_score="Голи гостей",
    )

    assert summary["metrics"] == {"Голи господарів": 4, "Голи гостей": 0}


def test_empty_selection_and_empty_input_are_explicit() -> None:
    summary = make_summary(records(), selected_round=99)

    assert summary["selected_matches"] == []
    assert summary["metrics"] == {}
    assert make_summary([])["max_goal_difference"] is None
    assert make_summary([])["matches_by_round"] == {}


def test_rejects_unknown_metric_and_label() -> None:
    with pytest.raises(ValueError, match="Невідомі числові метрики"):
        make_summary(records(), "visitors")
    with pytest.raises(ValueError, match="Мітка задана"):
        make_summary(records(), away_score="Голи гостей")


def test_rejects_negative_round() -> None:
    with pytest.raises(ValueError, match="не може бути від'ємним"):
        filter_by_round(records(), -1)
