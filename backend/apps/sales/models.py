"""Requests from the landing page: a hotel wants a StarHotel plan.

No money is taken online yet (no Payme / Click merchant contract): the request records which plan and which
payment method the client prefers, and the StarHotel team calls back to arrange payment and set the hotel up."""
from django.db import models

from apps.common.models import TimestampedModel


class Plan(models.TextChoices):
    SMALL = 'small', 'Kichik'
    STANDARD = 'standard', 'Standart'
    NETWORK = 'network', 'Tarmoq'


# monthly price in so'm, same as on the landing page
PLAN_PRICES = {Plan.SMALL: 490_000, Plan.STANDARD: 1_200_000, Plan.NETWORK: 2_800_000}


class PaymentMethod(models.TextChoices):
    PAYME = 'payme', 'Payme'
    CLICK = 'click', 'Click'
    PAYNET = 'paynet', 'Paynet'
    UZUM = 'uzum', 'Uzum Bank'
    TRANSFER = 'transfer', "Bank o'tkazmasi"


class RequestStatus(models.TextChoices):
    NEW = 'new', 'Yangi'
    CONTACTED = 'contacted', "Bog'lanildi"
    PAID = 'paid', "To'landi"
    REJECTED = 'rejected', 'Rad etildi'


class TariffRequest(TimestampedModel):
    plan = models.CharField(max_length=20, choices=Plan.choices)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    name = models.CharField('Ism', max_length=120)
    phone = models.CharField('Telefon', max_length=32)
    hotel_name = models.CharField('Mehmonxona', max_length=200)
    city = models.CharField('Shahar', max_length=100, blank=True)
    note = models.TextField('Izoh', blank=True)
    status = models.CharField(max_length=20, choices=RequestStatus.choices, default=RequestStatus.NEW, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tarif arizasi'
        verbose_name_plural = 'Tarif arizalari'

    def __str__(self):
        return f'{self.hotel_name} - {self.get_plan_display()} ({self.get_payment_method_display()})'

    @property
    def monthly_price(self) -> int:
        return PLAN_PRICES[self.plan]
