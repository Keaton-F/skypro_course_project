import os
import requests
import json
import logging
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


def get_greeting():
    """Возвращает приветствие в зависимости от текущего времени"""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_stock_prices(stocks):
    """Имитирует получение цен акций (или использует API, если есть ключ)"""
    # requests.get(url_with_api_key)
    prices = []
    mock_prices = {"AAPL": 150.12, "AMZN": 3173.18, "GOOGL": 2742.39, "MSFT": 296.71, "TSLA": 1007.08}
    for stock in stocks:
        if stock in mock_prices:
            prices.append({"stock": stock, "price": mock_prices[stock]})
    return prices


def get_user_settings():
    """Читает настройки валют и акций из json-файла"""
    path = os.path.join(os.path.dirname(__file__), '..', 'user_settings.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL"]}


def get_currency_rates(currencies):
    """Пытается получить курсы через API, при ошибке выдает заглушку"""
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
    except Exception:
        fallback = {"USD": 73.21, "EUR": 87.08}
        return [{"currency": c, "rate": fallback.get(c, 0)} for c in currencies]


def main_page(transactions: pd.DataFrame, date_str: str) -> str:
    """Основная функция для генерации JSON-ответа Главной страницы"""

    logger.info(f"Формирование главной страницы для даты: {date_str}")
    target_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')

    start_date = target_date.replace(day=1, hour=0, minute=0, second=0)

    transactions['Дата операции'] = pd.to_datetime(transactions['Дата операции'], dayfirst=True)

    month_data = transactions[
        (transactions['Дата операции'] >= start_date) &
        (transactions['Дата операции'] <= target_date)
        ]

    cards_list = []
    expenses = month_data[month_data['Сумма операции'] < 0]

    for card_number in expenses['Номер карты'].unique():
        if pd.isna(card_number):  # Пропускаем, если номер карты пуст
            continue

        card_expenses = expenses[expenses['Номер карты'] == card_number]
        total_spent = abs(card_expenses['Сумма операции'].sum())

        cards_list.append({
            "last_digits": str(card_number)[-4:],  # Берем последние 4 цифры
            "total_spent": round(total_spent, 2),
            "cashback": round(total_spent / 100, 2)
        })

    top_5_raw = month_data.reindex(
        month_data['Сумма операции'].abs().sort_values(ascending=False).index
    ).head(5)

    top_transactions = []
    for _, row in top_5_raw.iterrows():
        top_transactions.append({
            "date": row['Дата операции'].strftime('%d.%m.%Y'),
            "amount": round(row['Сумма операции'], 2),
            "category": row['Категория'],
            "description": row['Описание']
        })

    settings = get_user_settings()

    response = {
        "greeting": get_greeting(),
        "cards": cards_list,  # Сделаем следующим шагом
        "top_transactions": top_transactions,  # Сделаем следующим шагом
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),  # Тут будет requests
        "stock_prices": get_stock_prices(settings.get("user_stocks", []))  # Тут будет requests
    }

    return json.dumps(response, ensure_ascii=False, indent=4)
