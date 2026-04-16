import os
import pandas as pd

from src.services import simple_search
from src.reports import spending_by_category
from src.views import main_page

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_data(filename: str) -> pd.DataFrame:
    """
    Загружает Excel-файл с транзакциями.

    :param filename: имя файла
    :return: DataFrame с данными
    """
    file_path = os.path.join(BASE_DIR, "..", "data", filename)
    return pd.read_excel(file_path)


def main() -> None:
    """
    Основная функция запуска скрипта.
    """
    data = get_data("operations.xlsx")

    if data is None or data.empty:
        print("Данные не загружены или пусты")
        return

    # --- Поиск ---
    search_result = simple_search(data, "Супермаркеты")
    print(search_result)

    # --- Отчет ---
    report = spending_by_category(
        data,
        "Супермаркеты",
        date="15.03.2025"
    )
    print(f"Отчет готов, найдено строк: {len(report)}")

    # --- Главная страница ---
    final_json = main_page(data, "2025-03-20 15:00:00")
    print(final_json)


if __name__ == "__main__":
    main()