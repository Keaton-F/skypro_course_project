import os
import pandas as pd
from services import simple_search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_data(filename):
    file_path = os.path.join(BASE_DIR, '..', 'data', filename)
    return pd.read_excel(file_path)


data = get_data('operations.xlsx')

if data is not None:
    json_result = simple_search(data, 'Супермаркеты')

    print(json_result)

from reports import spending_by_category

report = spending_by_category(data, "Супермаркеты", date="15.03.2025")
print(f"Отчет готов, найдено строк: {len(report)}")