import json
import logging
import os
from datetime import datetime
from typing import Any, TypedDict

import requests

logger = logging.getLogger(__name__)


# --- Типы для mypy ---
class StockPrice(TypedDict):
    stock: str
    price: float


class CurrencyRate(TypedDict):
    currency: str
    rate: float


def get_greeting() -> str:
    """
    Возвращает приветствие в зависимости от текущего времени суток.
    """
    hour = datetime.now().hour

    if 5 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def get_user_settings() -> dict[str, list[str]]:
    """
    Загружает пользовательские настройки из JSON-файла.
    """
    path = os.path.join(os.path.dirname(__file__), "..", "user_settings.json")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data: Any = json.load(f)

        # явное приведение для mypy
        return {
            "user_currencies": list(data.get("user_currencies", [])),
            "user_stocks": list(data.get("user_stocks", [])),
        }

    except FileNotFoundError:
        return {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL"]}


def get_stock_prices(stocks: list[str]) -> list[StockPrice]:
    """
    Возвращает цены акций (mock данные).
    """
    mock_prices = {
        "AAPL": 150.12,
        "AMZN": 3173.18,
        "GOOGL": 2742.39,
        "MSFT": 296.71,
        "TSLA": 1007.08,
    }

    result: list[StockPrice] = []

    for stock in stocks:
        price = mock_prices.get(stock)
        if price is not None:
            result.append({"stock": stock, "price": float(price)})

    return result


def get_currency_rates(currencies: list[str]) -> list[CurrencyRate]:
    """
    Получает курсы валют через внешний API.
    """
    try:
        url = "https://cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url, timeout=5)
        data: dict[str, Any] = response.json()

        rates: list[CurrencyRate] = []

        for curr in currencies:
            if "Valute" in data and curr in data["Valute"]:
                rates.append(
                    {
                        "currency": curr,
                        "rate": float(data["Valute"][curr]["Value"]),
                    }
                )

        return rates

    except Exception as e:
        logger.error(f"Ошибка при получении курсов валют: {e}")

        fallback = {"USD": 73.21, "EUR": 87.08}

        return [{"currency": curr, "rate": float(fallback.get(curr, 0))} for curr in currencies]
