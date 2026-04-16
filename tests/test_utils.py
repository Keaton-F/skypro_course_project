from src.utils import get_greeting, get_stock_prices, get_currency_rates


def test_greeting():
    result = get_greeting()
    assert isinstance(result, str)


def test_stock_prices():
    result = get_stock_prices(["AAPL"])
    assert isinstance(result, list)
    assert result[0]["stock"] == "AAPL"


def test_currency_rates_fallback():
    result = get_currency_rates(["USD"])
    assert isinstance(result, list)