"""Landing page tariff requests ("Tanlash" -> payment method + contact form)."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.sales.models import TariffRequest

GOOD = {'plan': 'standard', 'payment_method': 'click', 'name': 'Aziz', 'phone': '+998 90 123-45-67',
        'hotel_name': 'Samarqand Plaza', 'city': 'Samarqand'}


@pytest.mark.django_db
class TestTariffRequest:
    def test_saved_and_team_told_in_telegram(self, settings, monkeypatch):
        settings.SALES_TELEGRAM_BOT_TOKEN = '1:x'
        settings.SALES_TELEGRAM_CHAT_ID = '42'
        sent = []
        monkeypatch.setattr('apps.telegram_bot.api.TelegramAPI.call', lambda self, method, **kw: sent.append(kw))
        res = APIClient().post(reverse('sales:request'), {**GOOD, 'hotel_name': 'Plaza <b>'}, format='json')
        assert res.status_code == 201, res.data
        assert res.data['monthly_price'] == 1_200_000
        req = TariffRequest.objects.get()
        assert req.get_payment_method_display() == 'Click' and req.status == 'new'
        assert sent[0]['chat_id'] == '42'
        assert 'Standart' in sent[0]['text'] and 'Plaza &lt;b&gt;' in sent[0]['text']  # guest text is escaped

    def test_works_without_telegram_settings(self, settings):
        settings.SALES_TELEGRAM_BOT_TOKEN = ''
        assert APIClient().post(reverse('sales:request'), GOOD, format='json').status_code == 201
        assert TariffRequest.objects.count() == 1

    @pytest.mark.parametrize('bad', [{'plan': 'gold'}, {'payment_method': 'bitcoin'}, {'phone': '123'}, {'name': ''}])
    def test_bad_input_is_rejected(self, bad):
        assert APIClient().post(reverse('sales:request'), {**GOOD, **bad}, format='json').status_code == 400
        assert not TariffRequest.objects.exists()

    def test_telegram_failure_does_not_lose_the_request(self, settings, monkeypatch):
        settings.SALES_TELEGRAM_BOT_TOKEN = '1:x'
        settings.SALES_TELEGRAM_CHAT_ID = '42'

        def boom(self, method, **kw):
            raise OSError('network down')
        monkeypatch.setattr('apps.telegram_bot.api.TelegramAPI.call', boom)
        assert APIClient().post(reverse('sales:request'), GOOD, format='json').status_code == 201
        assert TariffRequest.objects.count() == 1
