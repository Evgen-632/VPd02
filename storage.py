"""Работа с локальным JSON-кэшем курсов."""

import json
import os
import time
from typing import Any


class CacheError(Exception):
    """Ошибка чтения или записи кэша."""


def save_to_file(data: dict, path: str = "currency_rate.json") -> None:
    """Сохранить словарь в JSON-файл UTF-8."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
    except (OSError, TypeError, ValueError) as error:
        raise CacheError(f"Не удалось сохранить кэш: {error}") from error


def read_from_file(path: str = "currency_rate.json") -> dict | None:
    """Прочитать словарь из кэша или вернуть None, если файла нет."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            data: Any = json.load(file)
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError) as error:
        raise CacheError(f"Не удалось прочитать кэш: {error}") from error
    if not isinstance(data, dict):
        raise CacheError("Файл кэша должен содержать JSON-словарь.")
    return data


def is_cache_fresh(path: str = "currency_rate.json", max_age_hours: int = 24) -> bool:
    """Вернуть True, если файл существует и моложе заданного срока."""
    try:
        age_seconds = max(0.0, time.time() - os.path.getmtime(path))
    except (FileNotFoundError, OSError):
        return False
    return age_seconds < max_age_hours * 60 * 60
