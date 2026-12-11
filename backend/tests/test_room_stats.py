"""Room statistics: which rooms are booked most over the last N days."""
from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.bookings.models import Booking, BookingStatus
from apps.bookings.services import create_booking
from apps.guests.models import Guest
from apps.rooms.models import Room


@pytest.mark.django_db
def test_rooms_ranked_by_bookings(hotel_factory, room_setup):
    hotel, owner = hotel_factory(name='Stats Hotel')
    room_type, busy = room_setup(hotel)
    quiet = Room.objects.create(hotel=hotel, room_type=room_type, room_number='102', floor=1)
    guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev')
    today = timezone.localdate()

    def stay(room, start, nights, total, status=BookingStatus.CHECKED_OUT):
        far = today + timedelta(days=200)
        b = create_booking(hotel.id, room.id, guest.id, far, far + timedelta(days=1), 1, 0, '', owner)
        Booking.objects.filter(pk=b.pk).update(check_in=start, check_out=start + timedelta(days=nights),
                                               total_amount=Decimal(total), status=status)

    stay(busy, today - timedelta(days=5), 2, '200000')
    stay(busy, today - timedelta(days=2), 2, '300000', BookingStatus.CHECKED_IN)
    stay(quiet, today - timedelta(days=9), 4, '400000')  # 3 of its 4 nights fall before the 7-day window
    stay(quiet, today - timedelta(days=3), 1, '999999', BookingStatus.CANCELLED)  # not counted

    c = APIClient()
    c.force_authenticate(user=owner)
    res = c.get(reverse('reports:room_stats', kwargs={'hotel_id': hotel.id}), {'days': 7})
    assert res.status_code == 200
    first, second = res.data['rooms']
    assert (first['name'], first['bookings'], first['nights'], first['revenue']) == ('101', 2, 4, '500000')
    assert (second['name'], second['bookings'], second['nights'], second['revenue']) == ('102', 0, 1, '100000')
    assert first['occupancy_percent'] == round(4 / 7 * 100, 1)
    t = res.data['room_types'][0]
    assert (t['name'], t['rooms'], t['bookings'], t['nights']) == ('Deluxe Suite', 2, 2, 5)
