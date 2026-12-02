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
