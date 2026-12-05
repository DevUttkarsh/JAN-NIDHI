from decimal import Decimal


def validate_non_negative_amount(amount: Decimal | None) -> tuple[bool, str | None]:
    if amount is None:
        return False, "Amount is missing"
    if amount < Decimal("0.00"):
        return False, "Amount cannot be negative"
    return True, None


def validate_coordinates(lat: float | None, lon: float | None) -> bool:
    """Ensure coordinates fall within valid Indian geographical bounding box if provided."""
    if lat is None or lon is None:
        return False
    return 6.0 <= lat <= 37.5 and 68.0 <= lon <= 97.5
