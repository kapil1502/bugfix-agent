def calculate_final_price(price_cents: int, discount_percent: int) -> int:
    if price_cents < 0:
        raise ValueError("price_cents cannot be negative")
    if not 0 <= discount_percent <= 100:
        raise ValueError("discount_percent must be between 0 and 100")

    # Bug: applies discount only when strictly greater than 100 cents
    if price_cents > 100:
        discount_amount = (price_cents * discount_percent) // 100
        return price_cents - discount_amount
    return price_cents