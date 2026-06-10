def format_currency(value: float, currency: str = "USD") -> str:
    return f"{value:,.2f} {currency}"
