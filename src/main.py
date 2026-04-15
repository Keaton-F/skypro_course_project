import os
import pandas as pd
# Импортируем твою функцию из файла services
from services import simple_search

# Твоя функция загрузки (уже проверенная)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_data(filename):
    file_path = os.path.join(BASE_DIR, '..', 'data', filename)
    return pd.read_excel(file_path)


# 1. Загружаем данные
data = get_data('operations.xlsx')

# 2. Используем поиск (например, ищем 'Пятерочка' или 'Перевод')
if data is not None:
    # Передаем таблицу и поисковое слово
    json_result = simple_search(data, 'Супермаркеты')

    # Печатаем результат
    print(json_result)
