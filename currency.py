"""Бизнес-логика получения и конвертации курсов валют."""

from api_client import ApiClientError, get_currency_rates_from_api
from storage import CacheError, is_cache_fresh, read_from_file, save_to_file


class CurrencyError(Exception):
    """Ожидаемая ошибка работы конвертера."""


def extract_rates(data: dict) -> dict:
    """Извлечь rates или conversion_rates из ответа API/кэша."""
    if not isinstance(data, dict):
        raise CurrencyError("Данные курсов должны быть словарём.")
    rates = data.get("rates") or data.get("conversion_rates")
    if not isinstance(rates, dict):
        raise CurrencyError("В данных не найден объект курсов валют.")
    return rates


def _normalise_code(code: str) -> str:
    if not isinstance(code, str):
        raise CurrencyError("Код валюты должен быть текстом.")
    code = code.strip().upper()
    if not code:
        raise CurrencyError("Код валюты не может быть пустым.")
    return code


def _get_currency_rates_with_source(base: str, force_refresh: bool = False) -> tuple[dict, str]:
    base = _normalise_code(base)
    if not force_refresh and is_cache_fresh():
        try:
            cache_data = read_from_file()
            if cache_data and cache_data.get("base_code") == base:
                extract_rates(cache_data)
                return cache_data, "кэш"
        except (CacheError, CurrencyError):
            pass

    fresh_data = get_currency_rates_from_api(base)
    extract_rates(fresh_data)
    save_to_file(fresh_data)
    return fresh_data, "API"


def get_currency_rates(base: str, force_refresh: bool = False) -> dict:
    """Получить курсы из свежего кэша или API и сохранить ответ API."""
    return _get_currency_rates_with_source(base, force_refresh)[0]


def get_available_currencies(data: dict) -> list[str]:
    """Вернуть отсортированный список поддерживаемых кодов валют."""
    return sorted(extract_rates(data).keys())


def validate_currency_code(code: str, available_codes: list[str]) -> str:
    """Нормализовать код и проверить его наличие в списке."""
    normalised = _normalise_code(code)
    normalised_codes = {item.upper() for item in available_codes}
    if normalised not in normalised_codes:
        raise CurrencyError(f"Неизвестная валюта: {normalised}.")
    return normalised


def convert_currency(from_currency: str, to_currency: str, amount: float) -> float:
    """Конвертировать неотрицательную сумму из одной валюты в другую."""
    from_currency = _normalise_code(from_currency)
    to_currency = _normalise_code(to_currency)
    try:
        amount = float(amount)
    except (TypeError, ValueError) as error:
        raise CurrencyError("Сумма должна быть числом.") from error
    if amount < 0:
        raise CurrencyError("Сумма не может быть отрицательной.")

    data = get_currency_rates(from_currency)
    rates = extract_rates(data)
    validate_currency_code(from_currency, list(rates))
    to_currency = validate_currency_code(to_currency, list(rates))
    try:
        return float(amount * rates[to_currency])
    except (KeyError, TypeError, ValueError) as error:
        raise CurrencyError("Курс целевой валюты имеет некорректное значение.") from error


def _print_minimal(data: dict) -> None:
    rates = extract_rates(data)
    print(f"Базовая валюта: {data.get('base_code', 'не указана')}")
    print(f"Последнее обновление: {data.get('time_last_update_utc', 'не указано')}")
    print(f"Следующее обновление: {data.get('time_next_update_utc', 'не указано')}")
    for code in ("RUB", "EUR", "GBP"):
        print(f"Курс {code}: {rates.get(code, 'нет данных')}")


if __name__ == "__main__":
    try:
        base = input("Введите базовую валюту: ")
        _print_minimal(get_currency_rates(base))
    except (ApiClientError, CurrencyError, CacheError) as error:
        print(f"Ошибка: {error}")
