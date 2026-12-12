"""Об'єктна модель матчів спортивної ліги."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Protocol


class PointScorer(Protocol):
    """Спільний контракт матчу, що нараховує очки командам."""

    home: str
    away: str
    home_score: int
    away_score: int

    def points(self) -> tuple[int, int]:
        """Повертає очки господарів і гостей відповідно."""
        ...


def _validate_name(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Поле {field} має бути непорожнім текстом.")
    return value.strip()


def _validate_non_negative_integer(value: int, field: str) -> int:
    if type(value) is not int:
        raise TypeError(f"Поле {field} має бути цілим числом.")
    if value < 0:
        raise ValueError(f"Поле {field} не може бути від'ємним.")
    return value


class Match(ABC):
    """Базовий матч із перевіреними спільними полями."""

    def __init__(
        self,
        home: str,
        away: str,
        match_date: date,
        home_score: int,
        away_score: int,
        round_number: int,
    ) -> None:
        """Створює матч, перевіряючи його спільні дані."""
        self._home = _validate_name(home, "home")
        self._away = _validate_name(away, "away")
        if not isinstance(match_date, date):
            raise TypeError("Поле date має бути датою.")
        self._date = match_date
        self.home_score = home_score
        self.away_score = away_score
        self.round = round_number

    @property
    def home(self) -> str:
        """Повертає назву команди господарів."""
        return self._home

    @property
    def away(self) -> str:
        """Повертає назву команди гостей."""
        return self._away

    @property
    def date(self) -> date:
        """Повертає дату матчу."""
        return self._date

    @property
    def home_score(self) -> int:
        """Повертає рахунок господарів."""
        return self._home_score

    @home_score.setter
    def home_score(self, value: int) -> None:
        """Встановлює невід'ємний рахунок господарів."""
        self._home_score = _validate_non_negative_integer(value, "home_score")

    @property
    def away_score(self) -> int:
        """Повертає рахунок гостей."""
        return self._away_score

    @away_score.setter
    def away_score(self, value: int) -> None:
        """Встановлює невід'ємний рахунок гостей."""
        self._away_score = _validate_non_negative_integer(value, "away_score")

    @property
    def round(self) -> int:
        """Повертає номер туру."""
        return self._round

    @round.setter
    def round(self, value: int) -> None:
        """Встановлює невід'ємний номер туру."""
        self._round = _validate_non_negative_integer(value, "round")

    @abstractmethod
    def points(self) -> tuple[int, int]:
        """Повертає очки господарів і гостей відповідно."""

    def __str__(self) -> str:
        """Повертає коротке подання матчу для читача."""
        return (
            f"{self.date.isoformat()}: {self.home} {self.home_score}:{self.away_score} {self.away}"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання матчу."""
        return (
            f"{type(self).__name__}(home={self.home!r}, away={self.away!r}, "
            f"date={self.date!r}, home_score={self.home_score!r}, "
            f"away_score={self.away_score!r}, round={self.round!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює матчі одного конкретного підтипу за повним станом."""
        if not isinstance(other, Match):
            return NotImplemented
        if type(self) is not type(other):
            return NotImplemented
        return (
            self.home,
            self.away,
            self.date,
            self.home_score,
            self.away_score,
            self.round,
        ) == (
            other.home,
            other.away,
            other.date,
            other.home_score,
            other.away_score,
            other.round,
        )

    def __lt__(self, other: object) -> bool:
        """Упорядковує матчі хронологічно з детермінованим розв'язанням нічиїх."""
        if not isinstance(other, Match):
            return NotImplemented
        return (
            self.date,
            self.round,
            self.home,
            self.away,
            self.home_score,
            self.away_score,
            type(self).__name__,
        ) < (
            other.date,
            other.round,
            other.home,
            other.away,
            other.home_score,
            other.away_score,
            type(other).__name__,
        )


class GroupMatch(Match):
    """Груповий матч зі стандартною системою 3–1–0."""

    def points(self) -> tuple[int, int]:
        """Нараховує 3 очки за перемогу, 1 за нічию та 0 за поразку."""
        if self.home_score > self.away_score:
            return 3, 0
        if self.home_score < self.away_score:
            return 0, 3
        return 1, 1


class PlayoffMatch(Match):
    """Матч плей-оф, у якому переможець отримує 2 очки."""

    def points(self) -> tuple[int, int]:
        """Нараховує 2 очки переможцю; при нічиїй очки не нараховуються."""
        if self.home_score > self.away_score:
            return 2, 0
        if self.home_score < self.away_score:
            return 0, 2
        return 0, 0


@dataclass(frozen=True)
class Standing:
    """Незмінний рядок турнірної таблиці."""

    team: str
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    points: int

    @property
    def goal_difference(self) -> int:
        """Повертає різницю забитих і пропущених голів."""
        return self.goals_for - self.goals_against


@dataclass(frozen=True)
class LeagueSummary:
    """Незмінний результат аналізу матчів і турнірної таблиці."""

    match_count: int
    total_goals: int
    max_goal_difference: int | None
    selected_round: int
    selected_matches: tuple[Match, ...]
    matches_by_round: tuple[tuple[int, int], ...]
    teams: frozenset[str]
    standings: tuple[Standing, ...]
