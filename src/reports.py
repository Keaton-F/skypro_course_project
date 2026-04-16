import os
from datetime import datetime
from functools import wraps
from typing import Callable, Optional

import pandas as pd


def report_to_file(filename: Optional[str] = None) -> Callable:
    """
    Декоратор для сохранения результата функции (DataFrame) в JSON-файл.

    Если имя файла не задано, генерируется автоматически на основе текущего времени.

    :param filename: Имя файла для сохранения (опционально).
    :return: Декорированная функция.
    """

    def decorator(func: Callable[..., pd.DataFrame]) -> Callable[..., pd.DataFrame]:
        """
        Оборачивает функцию, добавляя сохранение результата в файл.

        :param func: Функция, возвращающая DataFrame.
        :return: Обёрнутая функция.
        """

        @wraps(func)
        def wrapper(*args, **kwargs) -> pd.DataFrame:
            """
            Выполняет функцию и сохраняет результат в JSON-файл.

            :param args: Позиционные аргументы функции.
            :param kwargs: Именованные аргументы функции.
            :return: DataFrame, возвращённый исходной функцией.
            """
            result_df: pd.DataFrame = func(*args, **kwargs)

            # Определение имени файла
            if filename:
                target_file: str = filename
            else:
                current_time: str = datetime.now().strftime("%Y%m%d_%H%M%S")
                target_file = f"report_{current_time}.json"

            # Формируем путь
            reports_dir: str = os.path.join(
                os.path.dirname(__file__), "..", "reports"
            )
            os.makedirs(reports_dir, exist_ok=True)

            file_path: str = os.path.join(reports_dir, target_file)

            # Сохраняем DataFrame
            result_df.to_json(
                file_path,
                orient="records",
                force_ascii=False,
                indent=4,
            )

            return result_df

        return wrapper

    return decorator


@report_to_file()
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> pd.DataFrame:
    """
    Возвращает транзакции по заданной категории за последние 3 месяца.

    Если дата не передана, используется текущая дата.

    :param transactions: DataFrame с транзакциями.
    :param category: Название категории для фильтрации.
    :param date: Конечная дата периода (строка). Формат зависит от pandas (dayfirst=True).
    :return: Отфильтрованный DataFrame.
    """
    # Определение конечной даты
    end_date: datetime = (
        pd.to_datetime(date, dayfirst=True) if date else datetime.now()
    )

    # Начало периода (3 месяца назад)
    start_date: datetime = end_date - pd.DateOffset(months=3)

    # Приведение колонки к datetime
    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"], dayfirst=True
    )

    # Фильтрация
    filtered_df: pd.DataFrame = transactions[
        (transactions["Категория"] == category)
        & (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
    ]

    return filtered_df