import json
import logging
import os
import pandas as pd


os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'logs'), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename=os.path.join(os.path.dirname(__file__), '..', 'logs', 'services.log'),
    filemode='a',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)


def simple_search(data, query):
    logger.info(f"Запуск поиска. Запрос: '{query}'")

    if data is None or data.empty:
        logger.warning("Поиск прерван: передана пустая таблица данных.")
        return json.dumps([], ensure_ascii=False)

    query = query.lower()

    mask = (
            data['Описание'].str.lower().fillna('').str.contains(query) |
            data['Категория'].str.lower().fillna('').str.contains(query)
    )

    filtered_df = data[mask].copy()

    for col in filtered_df.columns:
        if pd.api.types.is_datetime64_any_dtype(filtered_df[col]):
            filtered_df[col] = filtered_df[col].dt.strftime('%Y-%m-%d %H:%M:%S')

    search_list = filtered_df.to_dict(orient='records')

    logger.info(f"Поиск завершен успешно. Найдено транзакций: {len(search_list)}")

    return json.dumps(search_list, ensure_ascii=False, indent=4)
