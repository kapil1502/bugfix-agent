from sample_repo.discount import calculate_final_price


def test_discount_at_threshold_100_cents():
    assert calculate_final_price(100, 10) == 90