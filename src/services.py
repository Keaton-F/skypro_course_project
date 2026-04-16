import json
import logging
import os
import pandas as pd

# Создание папки logs, если ее нет
os.makedirs(
    os.path.join(os.path.dirname(__file__), '..', 'logs'),
    exist_ok=True
)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename=os.path.join(os.path.dirname(__file__), '..', 'logs', 'services.log'),
    filemode='a',
    encoding='utf-8'
)

logger = logging.getLogger(__name__)


def simple_search(data, query: str) -> str:
    """
    Выполняет простой поиск транзакций по описанию и категории.

    :param data: DataFrame с транзакциями
    :param query: строка запроса
    :return: JSON-строка с найденными результатами
    """
    logger.info(f"Запуск поиска. Запрос: '{query}'")

    # Проверка входных данных
    if data is None or data.empty:
        logger.warning("Поиск прерван: передана пустая таблица данных.")
        return json.dumps([], ensure_ascii=False)

    # Подготовка запроса
    query = query.lower().strip()

    # Фильтрация
    mask = (
        data['Описание'].fillna('').str.lower().str.contains(query) |
        data['Категория'].fillna('').str.lower().str.contains(query)
    )

    filtered_df = data[mask].copy()

    # Преобразование дат в строковый формат
    for col in filtered_df.columns:
        if pd.api.types.is_datetime64_any_dtype(filtered_df[col]):
            filtered_df[col] = filtered_df[col].dt.strftime('%Y-%m-%d %H:%M:%S')

    search_list = filtered_df.to_dict(orient="records")

    logger.info(f"Поиск завершен успешно. Найдено транзакций: {len(search_list)}")

    return json.dumps(search_list, ensure_ascii=False, indent=4)