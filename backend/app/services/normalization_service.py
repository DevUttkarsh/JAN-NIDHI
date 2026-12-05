from decimal import Decimal, InvalidOperation


def normalize_currency_amount(raw_value: str | int | float | Decimal | None) -> Decimal | None:
    """Convert raw numeric/string rupee amounts to Decimal(2) without float drift."""
    if raw_value is None or raw_value == "":
        return None
    cleaned = str(raw_value).replace(",", "").replace("₹", "").strip()
    try:
        return Decimal(cleaned).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


def normalize_financial_year_label(raw_fy: str | None) -> str | None:
    """Normalize formats like '2024-2025' or 'FY24-25' into '2024-25'."""
    if not raw_fy:
        return None
    s = raw_fy.upper().replace("FY", "").strip()
    if len(s) == 9 and "-" in s:
        start, end = s.split("-", 1)
        return f"{start}-{end[-2:]}"
    return s
