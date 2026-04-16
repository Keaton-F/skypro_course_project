import pytest
import json
from src.services import simple_search


def test_simple_search_found(sample_transactions):
    result = simple_search(sample_transactions, "Пятерочка")
    data = json.loads(result)

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["Описание"] == "Пятерочка"


def test_simple_search_empty(sample_transactions):
    result = simple_search(sample_transactions, "Несуществующее")
    data = json.loads(result)

    assert data == []

@pytest.mark.parametrize("query,expected", [
    ("Пятерочка", 1),
    ("Магнит", 1),
    ("Несуществующее", 0),
])
def test_search_param(sample_transactions, query, expected):
    result = simple_search(sample_transactions, query)
    data = json.loads(result)

    assert len(data) == expected
