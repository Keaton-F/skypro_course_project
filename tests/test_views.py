import json
from unittest.mock import patch
from src.views import main_page


@patch("src.views.get_currency_rates")
@patch("src.views.get_stock_prices")
@patch("src.views.get_user_settings")
def test_main_page(
    mock_settings,
    mock_stocks,
    mock_rates,
    sample_transactions
):
    mock_settings.return_value = {
        "user_currencies": ["USD"],
        "user_stocks": ["AAPL"]
    }

    mock_rates.return_value = [{"currency": "USD", "rate": 100}]
    mock_stocks.return_value = [{"stock": "AAPL", "price": 150}]

    result = main_page(sample_transactions, "2025-03-20 12:00:00")
    data = json.loads(result)

    assert "greeting" in data
    assert "cards" in data
    assert "top_transactions" in data
    assert "currency_rates" in data
    assert "stock_prices" in data
