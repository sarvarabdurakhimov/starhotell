"""Owner connects the managers' chat from the panel; "/chatid" in a group tells which number to enter."""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.telegram_bot import handlers, views
from apps.telegram_bot.models import BotConfig


@pytest.fixture
def calls(monkeypatch):
    sent = []

    class FakeAPI:
        def __init__(self, token):
            self.token = token

        def call(self, method, **kw):
            sent.append((method, kw))
            return {'username': 'panel_bot'} if method == 'getMe' else {}

    monkeypatch.setattr(views, 'TelegramAPI', FakeAPI)
    monkeypatch.setattr(handlers, 'TelegramAPI', FakeAPI)
    return sent


@pytest.mark.django_db
def test_owner_sets_chat_and_keeps_token(hotel_factory, calls):
    hotel, owner = hotel_factory(name='Bot Settings Hotel')
    c = APIClient()
    c.force_authenticate(user=owner)
    url = reverse('telegram_bot:bot_config', kwargs={'hotel_id': hotel.id})

    assert c.put(url, {'token': '1:abc', 'notify_chat_id': '', 'is_active': True}, format='json').status_code == 200
    res = c.put(url, {'token': '', 'notify_chat_id': ' -100777 ', 'is_active': True,
                      'payment_provider_name': '', 'payment_hours': 2}, format='json')
    assert res.status_code == 200 and res.data['notify_chat_id'] == '-100777'
    bot = BotConfig.objects.get(hotel=hotel)
    assert bot.token == '1:abc' and bot.bot_username == 'panel_bot'


@pytest.mark.django_db
def test_chatid_command_in_group(hotel_factory, calls):
    hotel, _ = hotel_factory(name='Chat Id Hotel')
    bot = BotConfig.objects.create(hotel=hotel, token='1:x', bot_username='g_bot')
    handlers.on_message(bot, {'chat': {'id': -100555, 'type': 'supergroup'}, 'text': '/chatid@g_bot',
                              'from': {'id': 1}})
    assert calls and calls[0][0] == 'sendMessage' and '-100555' in calls[0][1]['text']

    calls.clear()
    handlers.on_message(bot, {'chat': {'id': -100555, 'type': 'group'}, 'text': 'salom', 'from': {'id': 1}})
    assert calls == []
