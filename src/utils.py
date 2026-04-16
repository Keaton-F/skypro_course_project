import os
import json
import requests
import logging
from datetime import datetime
from typing import List, Dict

logger = logging.getLogger(__name__)


def get_greeting() -> str:
    """
    Возвращает приветствие в зависимости от текущего времени суток.

    :return: Строка с приветствием.
    """
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def get_user_settings() -> Dict[str, list]:
    """
    Загружает пользовательские настройки из JSON-файла.

    Если файл не найден, возвращаются значения по умолчанию.

    :return: Словарь с ключами:
             - user_currencies: список валют
             - user_stocks: список акций
    """
    path = os.path.join(os.path.dirname(__file__), '..', 'user_settings.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL"]}


def get_stock_prices(stocks: List[str]) -> List[Dict[str, float]]:
    """Псевдо-API получения цен акций."""
    mock_prices = {
        "AAPL": 150.12,
        "AMZN": 3173.18,
        "GOOGL": 2742.39,
        "MSFT": 296.71,
        "TSLA": 1007.08
    }

    return [
        {"stock": stock, "price": mock_prices.get(stock)}
        for stock in stocks if stock in mock_prices
    ]


def get_currency_rates(currencies: List[str]) -> List[Dict[str, float]]:
    """
    Получает курсы валют через внешний API.

    При ошибке запроса используются fallback-значения.

    :param currencies: Список кодов валют (например, USD, EUR).
    :return: Список словарей с курсами валют.
    """
    try:
        url = "https://cbr-xml-daily.ru"
        response = requests.get(url, timeout=5)
        data = response.json()

        rates = []
        for curr in currencies:
            if 'Valute' in data and curr in data['Valute']:
                rates.append({
                    "currency": curr,
                    "rate": round(float(data['Valute'][curr]['Value']), 2)
                })
        return rates

    except Exception as e:
        logger.error(f"Ошибка при получении курсов валют: {e}")

        fallback = {"USD": 73.21, "EUR": 87.08}
        return [{"currency": curr, "rate": fallback.get(curr, 0)} for curr in currencies]

