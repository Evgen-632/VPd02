"""Клиент Open Access API для получения курсов валют."""

from typing import Any

import requests


class ApiClientError(Exception):
    """Понятная ошибка сетевого запроса или ответа API."""


def get_currency_rates_from_api(base: str, timeout: int = 10) -> dict:
    """Получить исходный ответ API для указанной базовой валюты."""
    base = base.strip().upper()
    if not base:
        raise ApiClientError("Базовая валюта не может быть пустой.")

    url = f"https://open.er-api.com/v6/latest/{base}"
    try:
        response = requests.get(url, timeout=timeout)
    except requests.exceptions.Timeout as error:
        raise ApiClientError("Истекло время ожидания ответа API.") from error
    except requests.exceptions.ConnectionError as error:
        raise ApiClientError("Не удалось подключиться к API.") from error
    except requests.exceptions.RequestException as error:
        raise ApiClientError(f"Ошибка сетевого запроса: {error}") from error

    if response.status_code != 200:
        raise ApiClientError(f"API вернул HTTP-статус {response.status_code}.")

    try:
        data: Any = response.json()
    except (ValueError, requests.exceptions.JSONDecodeError) as error:
        raise ApiClientError("API вернул некорректный JSON.") from error

    if not isinstance(data, dict):
        raise ApiClientError("Ответ API должен быть словарём.")
    if "result" in data and data["result"] not in ("success", True):
        raise ApiClientError(f"API сообщило об ошибке: {data['result']}.")
    if not (data.get("rates") or data.get("conversion_rates")):
        raise ApiClientError("В ответе API не найден объект курсов валют.")
    return data
