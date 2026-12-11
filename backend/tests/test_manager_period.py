"""Manager dashboard: the period buttons (today / 7 days / this month) change the arrivals list."""
from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.bookings.models import Booking, BookingStatus
from apps.bookings.services import create_booking
from apps.guests.models import Guest


@pytest.mark.django_db
def test_period_filter_and_balance_in_som(hotel_factory, room_setup):
    hotel, owner = hotel_factory(name='Period Hotel')
    _, room = room_setup(hotel)
    guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev')
    today = timezone.localdate()

    def booking(check_in, status):
        far = today + timedelta(days=300)
        b = create_booking(hotel.id, room.id, guest.id, far, far + timedelta(days=1), 1, 0, '', owner)
        Booking.objects.filter(pk=b.pk).update(check_in=check_in, check_out=check_in + timedelta(days=1),
                                               status=status, total_amount=Decimal('1250000'))

    booking(today, BookingStatus.CONFIRMED)
    booking(today - timedelta(days=3), BookingStatus.CHECKED_OUT)

    c = APIClient()
    c.force_authenticate(user=owner)
    url = reverse('reports:operations', kwargs={'hotel_id': hotel.id})
    day = c.get(url, {'filter': 'today'}).data
    week = c.get(url, {'filter': 'last_7_days'}).data
    assert day['filter'] == 'today' and len(day['arrivals']) == 1
    assert week['filter'] == 'last_7_days' and len(week['arrivals']) == 2
    assert c.get(url, {'filter': 'nonsense'}).data['filter'] == 'today'
    titles = [a['title'] for a in day['alerts']]
    assert "1 250 000 so'm to'lov kutilmoqda" in titles and not any('$' in t for t in titles)
