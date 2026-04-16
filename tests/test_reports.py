from src.reports import spending_by_category


def test_spending_by_category(sample_transactions):
    result = spending_by_category(
        sample_transactions,
        "Супермаркеты",
        date="20.03.2025"
    )

    # теперь это DataFrame
    assert not result.empty
    assert len(result) == 2
    assert all(result["Категория"] == "Супермаркеты")


def test_spending_by_category_empty(sample_transactions):
    result = spending_by_category(
        sample_transactions,
        "НеСуществует",
        date="20.03.2025"
    )

    assert result.empty
