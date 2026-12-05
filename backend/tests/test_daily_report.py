"""The evening summary sent to the hotel's management chat: after 21:00 hotel time, once a day."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from apps.telegram_bot import services as svc
from apps.telegram_bot.models import BotConfig

TZ = ZoneInfo('Asia/Tashkent')


@pytest.fixture
def bot(hotel_factory, room_setup, monkeypatch):
    hotel, _ = hotel_factory(name='Report Hotel', timezone='Asia/Tashkent')
    room_setup(hotel)
    b = BotConfig.objects.create(hotel=hotel, token='1:x', bot_username='report_bot', notify_chat_id='-100500')
    sent = []
    monkeypatch.setattr(svc, 'send', lambda bot, chat_id, text, *a, **kw: sent.append((chat_id, text)))
    return b, sent


@pytest.mark.django_db
class TestDailyReport:
    def test_not_before_nine_pm(self, bot):
        b, sent = bot
        assert svc.send_daily_reports(datetime(2026, 12, 2, 20, 59, tzinfo=TZ)) == 0
        assert sent == []

    def test_once_a_day_after_nine_pm(self, bot):
        b, sent = bot
        assert svc.send_daily_reports(datetime(2026, 12, 2, 21, 5, tzinfo=TZ)) == 1
        assert svc.send_daily_reports(datetime(2026, 12, 2, 22, 30, tzinfo=TZ)) == 0
        assert len(sent) == 1
        chat_id, text = sent[0]
        assert chat_id == '-100500'
        assert 'kunlik hisobot' in text and 'Bugungi tushum' in text and 'Bandlik: <b>0 / 1</b>' in text
        # next evening: a new report
        assert svc.send_daily_reports(datetime(2026, 12, 3, 21, 0, tzinfo=TZ)) == 1

    def test_needs_a_management_chat(self, bot):
        b, sent = bot
        BotConfig.objects.filter(pk=b.pk).update(notify_chat_id='')
        assert svc.send_daily_reports(datetime(2026, 12, 2, 21, 30, tzinfo=TZ)) == 0
        assert sent == []


@pytest.mark.django_db
def test_revenue_counts_the_hotels_local_day(bot):
    """02:00 in Tashkent is still the previous day in UTC: such a payment belongs to today's report."""
    from datetime import date, timedelta
    from decimal import Decimal

    from django.utils import timezone
    from apps.bookings.services import create_booking
    from apps.guests.models import Guest
    from apps.payments.models import Payment, PaymentStatus
    from apps.rooms.models import Room

    b, _ = bot
    hotel = b.hotel
    room = Room.objects.filter(hotel=hotel).first()
    owner = hotel.memberships.first().user
    guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev')
    soon = timezone.localdate() + timedelta(days=5)  # the stay's own dates do not matter here
    booking = create_booking(hotel.id, room.id, guest.id, soon, soon + timedelta(days=1), 1, 0, '', owner)

    def paid(amount, when):
        p = Payment.objects.create(booking=booking, hotel=hotel, amount=Decimal(amount), status=PaymentStatus.SUCCEEDED)
        Payment.objects.filter(pk=p.pk).update(created_at=when)

    paid('100000', datetime(2026, 12, 2, 2, 0, tzinfo=TZ))    # today, early morning (UTC: Dec 1, 21:00)
    paid('50000', datetime(2026, 12, 2, 23, 30, tzinfo=TZ))   # today, late evening
    paid('7000', datetime(2026, 12, 1, 23, 59, tzinfo=TZ))    # yesterday
    paid('9000', datetime(2026, 12, 3, 0, 1, tzinfo=TZ))      # tomorrow

    text = svc.daily_report_text(hotel, date(2026, 12, 2))
    assert "Bugungi tushum: <b>150 000 so'm</b>" in text
