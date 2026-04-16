import json
import logging
from datetime import datetime
from typing import Any

import pandas as pd

from src.utils import get_currency_rates, get_greeting, get_stock_prices, get_user_settings

logger = logging.getLogger(__name__)


# Надо будет ее перенести позже
def to_py(obj: Any) -> Any:
    if isinstance(obj, (pd.Series, pd.DataFrame)):
        return obj.to_dict()

    if hasattr(obj, "item"):  # numpy типы
        return obj.item()

    return obj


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
    logger.info(f"Формирование главной страницы для даты: {date_str}")

    target_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_date = target_date.replace(day=1, hour=0, minute=0, second=0)

    transactions["Дата операции"] = pd.to_datetime(transactions["Дата операции"], dayfirst=True)

    month_data = transactions[
        (transactions["Дата операции"] >= start_date) & (transactions["Дата операции"] <= target_date)
    ]

    # Траты по картам
    expenses = month_data[month_data["Сумма операции"] < 0]
    cards_list = []
    for card_number in expenses["Номер карты"].unique():
        if pd.isna(card_number):
            continue

        card_df = expenses[expenses["Номер карты"] == card_number]
        total_spent = abs(card_df["Сумма операции"].sum())

        cards_list.append(
            {
                "last_digits": str(card_number)[-4:],
                "total_spent": round(total_spent, 2),
                "cashback": round(total_spent / 100, 2),
            }
        )

    # Топ 5 транзакций
    top_5 = month_data.reindex(month_data["Сумма операции"].abs().sort_values(ascending=False).index).head(5)

    top_transactions = [
        {
            "date": row["Дата операции"].strftime("%d.%m.%Y"),
            "amount": round(row["Сумма операции"], 2),
            "category": row["Категория"],
            "description": row["Описание"],
        }
        for _, row in top_5.iterrows()
    ]

    settings = get_user_settings()

    response = {
        "greeting": get_greeting(),
        "cards": cards_list,
        "top_transactions": top_transactions,
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),
        "stock_prices": get_stock_prices(settings.get("user_stocks", [])),
    }

    return json.dumps(
        response,
        ensure_ascii=False,
        indent=4,
        default=lambda o: o.item() if hasattr(o, "item") else o,
    )
