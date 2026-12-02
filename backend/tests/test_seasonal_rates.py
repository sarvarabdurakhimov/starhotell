"""Seasonal prices: a room type costs a different amount on some dates, everywhere a stay is priced."""
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.bookings.services import create_booking
from apps.guests.models import Guest
from apps.rooms.models import SeasonalRate
from apps.rooms.pricing import nightly_rates, stay_total
from apps.telegram_bot import services as svc
from apps.telegram_bot.models import BotConfig
from tests.test_telegram_webapp import TOKEN, init_data

D = date.today() + timedelta(days=10)


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


@pytest.mark.django_db
class TestPricing:
    def test_stay_crossing_into_a_season(self, hotel_factory, room_setup):
        hotel, _ = hotel_factory(name='Season Hotel')
        rt, _ = room_setup(hotel)  # base 150
        SeasonalRate.objects.create(room_type=rt, start_date=D + timedelta(days=1), end_date=D + timedelta(days=5),
                                    price=Decimal('200'))
        # nights D, D+1, D+2: one base night, two seasonal nights
        assert nightly_rates(rt, D, D + timedelta(days=3)) == [Decimal('150.00'), Decimal('200'), Decimal('200')]
        assert stay_total(rt, D, D + timedelta(days=3)) == Decimal('550')

    def test_latest_season_wins_where_they_overlap(self, hotel_factory, room_setup):
        hotel, _ = hotel_factory(name='Overlap Hotel')
        rt, _ = room_setup(hotel)
        SeasonalRate.objects.create(room_type=rt, start_date=D, end_date=D + timedelta(days=9), price=Decimal('180'))
        SeasonalRate.objects.create(room_type=rt, start_date=D, end_date=D, price=Decimal('300'))
        assert nightly_rates(rt, D, D + timedelta(days=2)) == [Decimal('300'), Decimal('180')]

    def test_panel_booking_uses_seasonal_total(self, hotel_factory, room_setup):
        hotel, owner = hotel_factory(name='Book Hotel')
        rt, room = room_setup(hotel)
        SeasonalRate.objects.create(room_type=rt, start_date=D, end_date=D + timedelta(days=1), price=Decimal('250'))
        guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev', phone='+998901112233')
        b = create_booking(hotel.id, room.id, guest.id, D, D + timedelta(days=3), 1, 0, '', owner)
        assert b.total_amount == Decimal('650')  # 250 + 250 + 150
        assert b.rate_per_night == Decimal('216.67')


@pytest.mark.django_db
class TestApi:
    def test_manager_adds_lists_and_deletes(self, hotel_factory, room_setup):
        hotel, owner = hotel_factory(name='Api Hotel')
        rt, _ = room_setup(hotel)
        c = client_for(owner)
        url = reverse('rooms:seasonal_rates', kwargs={'hotel_id': hotel.id, 'type_id': rt.id})
        res = c.post(url, {'name': 'Yoz', 'start_date': D.isoformat(),
                           'end_date': (D + timedelta(days=30)).isoformat(), 'price': '220'})
        assert res.status_code == 201, res.data
        assert [r['name'] for r in c.get(url).data] == ['Yoz']
        res = c.delete(reverse('rooms:seasonal_rate', kwargs={'hotel_id': hotel.id, 'type_id': rt.id,
                                                              'pk': res.data['id']}))
        assert res.status_code == 204
        assert not SeasonalRate.objects.exists()

    def test_bad_dates_and_price_are_rejected(self, hotel_factory, room_setup):
        hotel, owner = hotel_factory(name='Bad Hotel')
        rt, _ = room_setup(hotel)
        url = reverse('rooms:seasonal_rates', kwargs={'hotel_id': hotel.id, 'type_id': rt.id})
        c = client_for(owner)
        assert c.post(url, {'start_date': D.isoformat(), 'end_date': (D - timedelta(days=1)).isoformat(),
                            'price': '100'}).status_code == 400
        assert c.post(url, {'start_date': D.isoformat(), 'end_date': D.isoformat(), 'price': '0'}).status_code == 400

    def test_cannot_touch_another_hotels_room_type(self, hotel_factory, room_setup):
        hotel, _ = hotel_factory(name='Victim Hotel')
        rt, _ = room_setup(hotel)
        other, intruder = hotel_factory(name='Intruder Hotel')
        c = client_for(intruder)
        # through the intruder's own hotel id: the room type is not found there
        url = reverse('rooms:seasonal_rates', kwargs={'hotel_id': other.id, 'type_id': rt.id})
        assert c.post(url, {'start_date': D.isoformat(), 'end_date': D.isoformat(), 'price': '1'}).status_code == 404
        # through the victim's hotel id: not a member there
        url = reverse('rooms:seasonal_rates', kwargs={'hotel_id': hotel.id, 'type_id': rt.id})
        assert c.post(url, {'start_date': D.isoformat(), 'end_date': D.isoformat(), 'price': '1'}).status_code == 403
        assert not SeasonalRate.objects.exists()


@pytest.mark.django_db
def test_mini_app_quotes_seasonal_total(hotel_factory, room_setup, monkeypatch):
    hotel, _ = hotel_factory(name='Mini Season')
    rt, _ = room_setup(hotel)
    bot = BotConfig.objects.create(hotel=hotel, token=TOKEN, bot_username='season_bot')
    monkeypatch.setattr(svc, 'send', lambda *a, **kw: None)
    SeasonalRate.objects.create(room_type=rt, start_date=D, end_date=D, price=Decimal('300'))
    c = APIClient()
    c.credentials(HTTP_X_TELEGRAM_INIT_DATA=init_data())
    res = c.get(reverse('telegram_bot:webapp_availability', kwargs={'bot_id': bot.id}),
                {'check_in': D.isoformat(), 'check_out': (D + timedelta(days=2)).isoformat(), 'guests': 1})
    assert res.status_code == 200, res.data
    assert res.data['room_types'][0]['total'] == 450  # 300 + 150
    assert res.data['room_types'][0]['price_per_night'] == 225
