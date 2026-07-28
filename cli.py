"""Русскоязычный интерфейс конвертера валют."""

from api_client import ApiClientError
from currency import CurrencyError, _get_currency_rates_with_source, convert_currency, get_available_currencies
from storage import CacheError


def _show_rates() -> None:
    base = input("Введите базовую валюту: ").strip().upper()
    data, source = _get_currency_rates_with_source(base)
    rates = data.get("rates") or data.get("conversion_rates")
    print(f"Базовая валюта: {data.get('base_code', base)}")
    print(f"Последнее обновление: {data.get('time_last_update_utc', 'не указано')}")
    print(f"Следующее обновление: {data.get('time_next_update_utc', 'не указано')}")
    for code in ("RUB", "EUR", "GBP"):
        print(f"{code}: {rates.get(code, 'нет данных')}")
    print(f"Источник данных: {source}")


def _convert() -> None:
    from_currency = input("Исходная валюта: ")
    to_currency = input("Целевая валюта: ")
    amount_text = input("Сумма: ").strip().replace(",", ".")
    if not amount_text:
        raise CurrencyError("Сумма не может быть пустой.")
    try:
        amount = float(amount_text)
    except ValueError as error:
        raise CurrencyError("Сумма должна быть числом.") from error
    result = convert_currency(from_currency, to_currency, amount)
    print(f"{amount:.4f} {from_currency.strip().upper()} = {result:.4f} {to_currency.strip().upper()}")


def _show_available() -> None:
    base = input("Введите базовую валюту (Enter — USD): ").strip() or "USD"
    data, _ = _get_currency_rates_with_source(base)
    codes = get_available_currencies(data)
    print("Поддерживаемые валюты:")
    for position in range(0, len(codes), 10):
        print("  " + "  ".join(codes[position:position + 10]))


def main() -> None:
    """Запустить меню конвертера."""
    while True:
        print("\n=== Конвертер валют ===")
        print("1. Показать курсы RUB, EUR и GBP")
        print("2. Конвертировать сумму")
        print("3. Показать доступные валюты")
        print("4. Принудительно обновить курсы")
        print("5. Выход")
        choice = input("Выберите пункт: ").strip()
        try:
            if choice == "1":
                _show_rates()
            elif choice == "2":
                _convert()
            elif choice == "3":
                _show_available()
            elif choice == "4":
                base = input("Введите базовую валюту: ")
                data, _ = _get_currency_rates_with_source(base, force_refresh=True)
                print(f"Курсы для {data.get('base_code', base.strip().upper())} обновлены через API.")
            elif choice == "5":
                print("До свидания!")
                return
            else:
                print("Ошибка: неверный пункт меню.")
        except (ApiClientError, CurrencyError, CacheError) as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
