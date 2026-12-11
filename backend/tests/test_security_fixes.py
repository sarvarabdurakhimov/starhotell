"""Regression tests for the security review.

Login brute force, HTML in manager notifications, and cross-hotel references.
"""
import pytest
from django.core.cache import cache

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


STRONG = 'Kuchli-parol-2026'


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


@pytest.mark.django_db
class TestLoginLockout:
    @pytest.fixture(autouse=True)
    def _limits(self, settings):
        settings.LOGIN_MAX_FAILURES = 3
        cache.clear()
        yield
        cache.clear()

    def test_wrong_passwords_lock_the_account_whatever_the_ip(self, user_factory):
        user_factory(email='target@example.com', password=STRONG)
        url = reverse('users:login')
        c = APIClient()
        for i in range(3):
            res = c.post(url, {'email': 'Target@example.com', 'password': f'guess-{i}'},
                         HTTP_X_FORWARDED_FOR=f'10.0.0.{i}')
            assert res.status_code == status.HTTP_401_UNAUTHORIZED
        # Locked now, even with the right password and yet another "IP"
        res = c.post(url, {'email': 'target@example.com', 'password': STRONG}, HTTP_X_FORWARDED_FOR='10.9.9.9')
        assert res.status_code == status.HTTP_429_TOO_MANY_REQUESTS

    def test_success_clears_the_counter(self, user_factory):
        user_factory(email='ok@example.com', password=STRONG)
        url = reverse('users:login')
        c = APIClient()
        for _ in range(2):
            c.post(url, {'email': 'ok@example.com', 'password': 'wrong'})
        assert c.post(url, {'email': 'ok@example.com', 'password': STRONG}).status_code == 200
        for _ in range(2):
            c.post(url, {'email': 'ok@example.com', 'password': 'wrong'})
        assert c.post(url, {'email': 'ok@example.com', 'password': STRONG}).status_code == 200


@pytest.mark.django_db
class TestCrossHotelReferences:
    def test_housekeeping_task_cannot_go_to_another_hotels_worker(self, hotel_factory, room_setup, user_factory):
        hotel, owner = hotel_factory(name='HK Hotel')
        _, outsider = hotel_factory(name='Other Hotel')
        _, room = room_setup(hotel)
        url = reverse('housekeeping:task_list', kwargs={'hotel_id': hotel.id})
        c = client_for(owner)
        assert c.post(url, {'room': room.id, 'assigned_to': outsider.id}).status_code == 400
        assert c.post(url, {'room': room.id, 'assigned_to': owner.id}).status_code == 201

    def test_hotel_cannot_join_someone_elses_organization(self, user_factory):
        from apps.organizations.models import Organization
        org = Organization.objects.create(name='Big Group', slug='big-group',
                                          owner=user_factory(email='boss@example.com'))
        c = client_for(user_factory(email='newbie@example.com'))
        res = c.post(reverse('hotels:create'), {'name': 'Sneaky Hotel', 'organization': org.id})
        assert res.status_code == 400
        assert 'organization' in res.data


@pytest.mark.django_db
def test_manager_notification_escapes_guest_name(hotel_factory, room_setup, monkeypatch):
    from datetime import date, timedelta
    from apps.telegram_bot import services as svc
    from apps.telegram_bot.models import BotConfig, TelegramChat

    hotel, _ = hotel_factory(name='Esc Hotel')
    room_type, _ = room_setup(hotel)
    bot = BotConfig.objects.create(hotel=hotel, token='1:x', bot_username='esc_bot')
    chat = TelegramChat.objects.create(bot=bot, chat_id=5, first_name='<a href="http://x">Ali</a> & Co',
                                       phone='+998901112233')
    sent = []
    monkeypatch.setattr(svc, 'notify_managers', lambda b, text: sent.append(text))
    monkeypatch.setattr(svc, 'send', lambda *a, **kw: None)
    ci = date.today() + timedelta(days=3)
    assert svc.create_request(chat, room_type.id, ci, ci + timedelta(days=1), 1)
    assert '<a href' not in sent[0] and '&lt;a href=' in sent[0] and '&amp; Co' in sent[0]
