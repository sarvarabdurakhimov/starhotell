"""Nightly prices of a room type: its base price, or a seasonal price where one covers the night."""
from datetime import date, timedelta
from decimal import Decimal


def nightly_rates(room_type, check_in: date, check_out: date) -> list[Decimal]:
    """The price of each night of the stay [check_in, check_out), in order."""
    seasons = list(room_type.seasonal_rates.filter(start_date__lt=check_out, end_date__gte=check_in)
                   .order_by('-created_at', '-id'))
    rates = []
    night = check_in
    while night < check_out:
        season = next((s for s in seasons if s.start_date <= night <= s.end_date), None)
        rates.append(Decimal(season.price if season else room_type.base_price))
        night += timedelta(days=1)
    return rates


def stay_total(room_type, check_in: date, check_out: date) -> Decimal:
    """What the stay costs before any discount."""
    return sum(nightly_rates(room_type, check_in, check_out), Decimal('0'))
