"""Occupancy chart: rooms occupied on each of the last N nights, including guests who already left."""
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.bookings.models import Booking, BookingStatus
from apps.bookings.services import create_booking
from apps.guests.models import Guest


@pytest.mark.django_db
def test_trend_counts_each_night(hotel_factory, room_setup):
    hotel, owner = hotel_factory(name='Trend Hotel')
    _, room = room_setup(hotel)
    guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev')
    today = timezone.localdate()
    future = today + timedelta(days=40)
    b = create_booking(hotel.id, room.id, guest.id, future, future + timedelta(days=1), 1, 0, '', owner)
    # a stay of 3 nights that ended yesterday
    Booking.objects.filter(pk=b.pk).update(check_in=today - timedelta(days=3), check_out=today,
                                           status=BookingStatus.CHECKED_OUT)
    c = APIClient()
    c.force_authenticate(user=owner)
    res = c.get(reverse('reports:occupancy_trend', kwargs={'hotel_id': hotel.id}), {'days': 7})
    assert res.status_code == 200
    days = res.data['days']
    assert len(days) == 7 and days[-1]['date'] == today.isoformat()
    assert [d['occupied'] for d in days] == [0, 0, 0, 1, 1, 1, 0]
    assert res.data['total_rooms'] == 1 and days[3]['percent'] == 100.0
