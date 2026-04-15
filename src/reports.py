import os
from datetime import datetime
from typing import Optional
from functools import wraps
import pandas as pd


def report_to_file(filename=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result_df = func(*args, **kwargs)

            if filename:
                target_file = filename
            else:
                curr_time = datetime.now().strftime("%Y%m%d_%H%M%S")
                target_file = f"report_{curr_time}.json"

            reports_dir = os.path.join(os.path.dirname(__file__), '..', 'reports')
            os.makedirs(reports_dir, exist_ok=True)
            path = os.path.join(reports_dir, target_file)

            result_df.to_json(path, orient='records', force_ascii=False, indent=4)

            return result_df

        return wrapper

    return decorator


@report_to_file()
def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    if date:
        end_date = pd.to_datetime(date, dayfirst=True)
    else:
        end_date = datetime.now()

    start_date = end_date - pd.DateOffset(months=3)

    transactions['Дата операции'] = pd.to_datetime(transactions['Дата операции'], dayfirst=True)

    filtered_df = transactions[
        (transactions['Категория'] == category) &
        (transactions['Дата операции'] >= start_date) &
        (transactions['Дата операции'] <= end_date)
        ]

    return filtered_df
