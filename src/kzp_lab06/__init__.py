"""Обробка CSV-даних спортивної ліги для лабораторної роботи №6."""

from .errors import DataError
from .loader import MatchRecord, load_records

__all__ = ["DataError", "MatchRecord", "load_records"]
