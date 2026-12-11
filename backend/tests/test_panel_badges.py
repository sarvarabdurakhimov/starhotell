"""Panel helpers: the number on "Bronlar" and entering expenses."""
from datetime import date, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.bookings.models import Booking, BookingSource, BookingStatus
from apps.bookings.services import create_booking
from apps.guests.models import Guest
from apps.memberships.models import HotelMembership, HotelRole
from apps.payments.expenses import Expense, ExpenseStatus


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


@pytest.mark.django_db
def test_waiting_bookings_count(hotel_factory, room_setup, user_factory):
    hotel, owner = hotel_factory(name='Badge Hotel')
    _, room = room_setup(hotel)
    guest = Guest.objects.create(hotel=hotel, first_name='Ali', last_name='Valiyev')

    def book(days, **extra):
        b = create_booking(hotel.id, room.id, guest.id, date.today() + timedelta(days=days),
                           date.today() + timedelta(days=days + 1), 1, 0, '', owner, **extra)
        return b

    book(1, status=BookingStatus.PENDING, source=BookingSource.TELEGRAM)        # new request: counts
    approved = book(3, status=BookingStatus.PENDING, source=BookingSource.TELEGRAM)
    Booking.objects.filter(pk=approved.pk).update(approved_at=timezone.now())   # waits for payment: no
    asked = book(5)                                                              # confirmed, guest asks to cancel
    Booking.objects.filter(pk=asked.pk).update(cancel_requested_at=timezone.now())
    book(7)                                                                      # plain panel booking: no

    url = reverse('bookings:waiting', kwargs={'hotel_id': hotel.id})
    assert client_for(owner).get(url).data == {'requests': 1, 'cancellations': 1, 'total': 2}

    receptionist = user_factory(email='desk@badge.test')
    HotelMembership.objects.create(hotel=hotel, user=receptionist, role=HotelRole.RECEPTIONIST, is_active=True)
    assert client_for(receptionist).get(url).status_code == 403
    _, outsider = hotel_factory(name='Other Badge Hotel')
    assert client_for(outsider).get(url).status_code == 403


@pytest.mark.django_db
class TestExpenses:
    def test_owner_entry_counts_at_once_manager_entry_waits(self, hotel_factory, user_factory):
        hotel, owner = hotel_factory(name='Expense Hotel')
        manager = user_factory(email='manager@expense.test')
        HotelMembership.objects.create(hotel=hotel, user=manager, role=HotelRole.MANAGER, is_active=True)
        url = reverse('payments:expense_list_create', kwargs={'hotel_id': hotel.id})
        body = {'category': 'utilities', 'title': 'Elektr', 'amount': '450000',
                'expense_date': date.today().isoformat()}

        assert client_for(owner).post(url, body).data['status'] == ExpenseStatus.APPROVED
        # a manager cannot mark their own entry approved
        res = client_for(manager).post(url, {**body, 'status': 'approved'})
        assert res.status_code == 201 and res.data['status'] == ExpenseStatus.PENDING_APPROVAL

        pending = Expense.objects.get(pk=res.data['id'])
        approve = reverse('payments:expense_approve', kwargs={'hotel_id': hotel.id, 'expense_id': pending.id})
        assert client_for(manager).post(approve).status_code == 403
        assert client_for(owner).post(approve).data['status'] == ExpenseStatus.APPROVED

        reverse_url = reverse('payments:expense_reverse', kwargs={'hotel_id': hotel.id, 'expense_id': pending.id})
        assert client_for(owner).post(reverse_url, {}).status_code == 400  # a reason is required
        reversed_ = client_for(owner).post(reverse_url, {'reason': 'Xato kiritildi'})
        assert reversed_.data['status'] == ExpenseStatus.REVERSED
        assert [e['title'] for e in client_for(owner).get(url).data['results']] == ['Elektr', 'Elektr']

    def test_change_password(self, user_factory):
        user = user_factory(email='pw@example.com', password='Eski-parol-2026')
        url = reverse('users:change_password')
        c = client_for(user)
        assert c.post(url, {'current_password': 'notogri', 'new_password': 'Yangi-parol-2026'}).status_code == 400
        ok = c.post(url, {'current_password': 'Eski-parol-2026', 'new_password': 'Yangi-parol-2026'})
        assert ok.status_code == 200
        user.refresh_from_db()
        assert user.check_password('Yangi-parol-2026')
