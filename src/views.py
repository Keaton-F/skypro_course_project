import os
import json
import logging
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import requests

logger = logging.getLogger(__name__)

# Константы
MOCK_STOCK_PRICES: Dict[str, float] = {
    "AAPL": 150.12,
    "AMZN": 3173.18,
    "GOOGL": 2742.39,
    "MSFT": 296.71,
    "TSLA": 1007.08,
}

FALLBACK_CURRENCY_RATES: Dict[str, float] = {
    "USD": 73.21,
    "EUR": 87.08,
}


def get_greeting() -> str:
    """
    Возвращает приветствие в зависимости от текущего времени суток.

    :return: Строка с приветствием.
    """
    hour: int = datetime.now().hour

    if 5 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def get_stock_prices(stocks: List[str]) -> List[Dict[str, Any]]:
    """
    Возвращает список цен акций.

    В текущей реализации используются mock-данные.
    При необходимости можно заменить на реальный API.

    :param stocks: Список тикеров акций.
    :return: Список словарей с ценами акций.
    """
    return [
        {"stock": stock, "price": MOCK_STOCK_PRICES[stock]}
        for stock in stocks
        if stock in MOCK_STOCK_PRICES
    ]


def get_user_settings() -> Dict[str, List[str]]:
    """
    Загружает пользовательские настройки из JSON-файла.

    Если файл не найден, возвращаются значения по умолчанию.

    :return: Словарь с ключами:
             - user_currencies: список валют
             - user_stocks: список акций
    """
    path: str = os.path.join(
        os.path.dirname(__file__), "..", "user_settings.json"
    )

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL"],
        }


def get_currency_rates(currencies: List[str]) -> List[Dict[str, Any]]:
    """
    Получает курсы валют через внешний API.

    При ошибке запроса используются fallback-значения.

    :param currencies: Список кодов валют (например, USD, EUR).
    :return: Список словарей с курсами валют.
    """
    try:
        response = requests.get("https://cbr-xml-daily.ru", timeout=5)
        data: Dict[str, Any] = response.json()

        return [
            {
                "currency": curr,
                "rate": round(float(data["Valute"][curr]["Value"]), 2),
            }
            for curr in currencies
            if curr in data.get("Valute", {})
        ]

    except Exception:
        return [
            {
                "currency": curr,
                "rate": FALLBACK_CURRENCY_RATES.get(curr, 0),
            }
            for curr in currencies
        ]


def main_page(transactions: pd.DataFrame, date_str: str) -> str:
    """
    Формирует JSON-ответ для главной страницы.

    Включает:
    - приветствие
    - список карт с расходами
    - топ-5 транзакций
    - курсы валют
    - цены акций

    :param transactions: DataFrame с транзакциями.
    :param date_str: Дата в формате '%Y-%m-%d %H:%M:%S'.
    :return: JSON-строка с результатом.
    """
    logger.info("Формирование главной страницы для даты: %s", date_str)

    target_date: datetime = datetime.strptime(
        date_str, "%Y-%m-%d %H:%M:%S"
    )
    start_date: datetime = target_date.replace(
        day=1, hour=0, minute=0, second=0
    )

    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"], dayfirst=True
    )

    month_data: pd.DataFrame = transactions[
        (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= target_date)
        ]

    # Расходы по картам
    expenses: pd.DataFrame = month_data[
        month_data["Сумма операции"] < 0
        ]

    cards: List[Dict[str, Any]] = []

    for card_number in expenses["Номер карты"].dropna().unique():
        card_expenses = expenses[
            expenses["Номер карты"] == card_number
            ]

        total_spent: float = abs(card_expenses["Сумма операции"].sum())

        cards.append(
            {
                "last_digits": str(card_number)[-4:],
                "total_spent": round(total_spent, 2),
                "cashback": round(total_spent / 100, 2),
            }
        )

    # Топ-5 транзакций
    top_5_raw: pd.DataFrame = (
        month_data.reindex(
            month_data["Сумма операции"]
            .abs()
            .sort_values(ascending=False)
            .index
        )
        .head(5)
    )

    top_transactions: List[Dict[str, Any]] = [
        {
            "date": row["Дата операции"].strftime("%d.%m.%Y"),
            "amount": round(row["Сумма операции"], 2),
            "category": row["Категория"],
            "description": row["Описание"],
        }
        for _, row in top_5_raw.iterrows()
    ]

    settings: Dict[str, List[str]] = get_user_settings()

    response: Dict[str, Any] = {
        "greeting": get_greeting(),
        "cards": cards,
        "top_transactions": top_transactions,
        "currency_rates": get_currency_rates(
            settings.get("user_currencies", [])
        ),
        "stock_prices": get_stock_prices(
            settings.get("user_stocks", [])
        ),
    }

    return json.dumps(response, ensure_ascii=False, indent=4)
