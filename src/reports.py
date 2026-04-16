import os
from datetime import datetime
from functools import wraps
from typing import Callable, Optional

import json
import logging
import pandas as pd

logger = logging.getLogger(__name__)


def report_to_file(filename: Optional[str] = None) -> Callable:
    """
    Декоратор сохраняет результат функции (DataFrame) в JSON-файл.
    """

    def decorator(func: Callable[..., pd.DataFrame]) -> Callable[..., pd.DataFrame]:

        @wraps(func)
        def wrapper(*args, **kwargs) -> pd.DataFrame:
            result_df: pd.DataFrame = func(*args, **kwargs)

            logger.info("Формирование отчета и сохранение в файл")

            if filename:
                target_file = filename
            else:
                current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
                target_file = f"report_{current_time}.json"

            reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
            os.makedirs(reports_dir, exist_ok=True)

            file_path = os.path.join(reports_dir, target_file)

            # --- JSON-safe преобразование ---
            json_df = result_df.copy()

            for col in json_df.columns:
                if pd.api.types.is_datetime64_any_dtype(json_df[col]):
                    json_df[col] = json_df[col].dt.strftime("%Y-%m-%d %H:%M:%S")

            json_data = json_df.to_dict(orient="records")

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(json_data, f, ensure_ascii=False, indent=4)

            logger.info(f"Отчет сохранен: {file_path}")

            # ВАЖНО: возвращаем DataFrame (как было по ТЗ)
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
    Возвращает транзакции по категории за последние 3 месяца.
    """

    logger.info(f"Запуск отчета по категории: {category}")

    end_date = (
        pd.to_datetime(date, dayfirst=True)
        if date else datetime.now()
    )

    start_date = end_date - pd.DateOffset(months=3)

    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"], dayfirst=True
    )

    filtered_df = transactions[
        (transactions["Категория"] == category)
        & (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
    ]

    logger.info(f"Найдено записей: {len(filtered_df)}")

    return filtered_df