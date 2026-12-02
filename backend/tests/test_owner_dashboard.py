import pytest
from datetime import date, timedelta
from decimal import Decimal
from django.urls import reverse
from rest_framework import status

from apps.payments.expenses import Expense, ExpenseCategory, ExpenseStatus
from apps.payments.models import Payment, PaymentStatus
from apps.bookings.models import Booking, BookingStatus


@pytest.mark.django_db
class TestOwnerPermissionsAndSecurity:
    """Rigorous tests verifying OWNER capabilities, security protections, and isolation."""

    def test_expense_auditable_reversal(self, api_client, hotel_factory):
        hotel, owner = hotel_factory(name='StarHotel Grand')
        expense = Expense.objects.create(
            hotel=hotel,
            category=ExpenseCategory.MAINTENANCE,
            title='HVAC compressor replacement',
            amount=Decimal('1200.00'),
            expense_date=date.today(),
            recorded_by=owner,
            status=ExpenseStatus.APPROVED
        )

        api_client.force_authenticate(user=owner)

        reverse_url = reverse('payments:expense_reverse', kwargs={'hotel_id': hotel.id, 'expense_id': expense.id})

        # Must require reason
        resp_no_reason = api_client.post(reverse_url, {'reason': ''})
        assert resp_no_reason.status_code == status.HTTP_400_BAD_REQUEST

        # Reversal succeeds with reason
        resp_valid = api_client.post(reverse_url, {'reason': 'Supplier refunded double billed invoice'})
        assert resp_valid.status_code == status.HTTP_200_OK
        expense.refresh_from_db()
        assert expense.status == ExpenseStatus.REVERSED
        assert expense.reversal_reason == 'Supplier refunded double billed invoice'
        assert expense.reversed_by == owner

    def test_owner_executive_report_isolation(self, api_client, hotel_factory):
        hotel_a, owner_a = hotel_factory(name='StarHotel Palace')
        hotel_b, owner_b = hotel_factory(name='StarHotel Resort')

        api_client.force_authenticate(user=owner_a)

        # Owner A accessing Hotel B's executive dashboard must be forbidden
        url = reverse('reports:executive', kwargs={'hotel_id': hotel_b.id})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN
