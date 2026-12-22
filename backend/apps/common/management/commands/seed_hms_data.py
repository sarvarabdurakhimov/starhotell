"""Django management command to populate initial demo data for testing."""
import os
import secrets
from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.models import User
from apps.hotels.models import Hotel, HotelSettings
from apps.memberships.models import HotelMembership, HotelRole
from apps.rooms.models import Room, RoomType, RoomStatus
from apps.guests.models import Guest
from apps.bookings.models import Booking, BookingStatus
from apps.housekeeping.models import HousekeepingTask, HousekeepingStatus
from apps.payments.models import Payment, PaymentStatus


def _set_seed_password(user, created, env_name, shown):
    """Set the password from env, or a random one for a new account.

    Existing accounts keep their password unless the env var is given,
    so re-running the seed never resets a real password.
    """
    password = os.environ.get(env_name)
    if password:
        user.set_password(password)
        user.save()
    elif created:
        password = secrets.token_urlsafe(12)
        user.set_password(password)
        user.save()
        shown.append(f'{user.email} / {password}')


class Command(BaseCommand):
    help = 'Seeds database with realistic multi-tenant hotel management demo data.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Starting HMS demo data seeding...'))

        # 1. Superuser
        shown = []
        admin, created = User.objects.get_or_create(
            email='admin@hms.com',
            defaults={
                'first_name': 'Tizim',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'is_email_verified': True,
            }
        )
        _set_seed_password(admin, created, 'SEED_ADMIN_PASSWORD', shown)

        # 2. Hotel Owner & Staff
        owner, created = User.objects.get_or_create(
            email='owner@silkroad.com',
            defaults={
                'first_name': 'Akmal',
                'last_name': 'Karimov',
                'is_email_verified': True,
            }
        )
        _set_seed_password(owner, created, 'SEED_OWNER_PASSWORD', shown)

        manager, created = User.objects.get_or_create(
            email='manager@silkroad.com',
            defaults={
                'first_name': 'Malika',
                'last_name': 'Yusupova',
                'is_email_verified': True,
            }
        )
        _set_seed_password(manager, created, 'SEED_MANAGER_PASSWORD', shown)

        # 3. Demo Hotel
        hotel, created = Hotel.objects.get_or_create(
            slug='silk-road-palace',
            defaults={
                'name': "Ipak Yo'li Saroyi, Samarqand",
                'phone': '+998661234567',
                'email': 'info@silkroadpalace.uz',
                'city': 'Samarqand',
                'country': "O'zbekiston",
                'timezone': 'Asia/Tashkent',
                'star_rating': 5,
                'address_line1': "Registon ko'chasi, 12",
                'is_active': True,
            }
        )
        HotelSettings.objects.get_or_create(hotel=hotel)

        # 4. Memberships
        HotelMembership.objects.get_or_create(
            hotel=hotel, user=owner, defaults={'role': HotelRole.OWNER, 'is_active': True}
        )
        HotelMembership.objects.get_or_create(
            hotel=hotel, user=manager, defaults={'role': HotelRole.MANAGER, 'is_active': True}
        )

        # 5. Room Types
        deluxe, _ = RoomType.objects.get_or_create(
            hotel=hotel,
            name='Lyuks, katta karavotli',
            defaults={
                'base_price': Decimal('2250000.00'),
                'max_occupancy': 2,
                'description': "Qadimiy minoralar ko'rinib turadigan keng xona.",
                'amenities': ['Katta karavot', 'Balkon', 'Minibar', 'Tezkor internet', 'Qahva mashinasi'],
            }
        )

        standard, _ = RoomType.objects.get_or_create(
            hotel=hotel,
            name='Standart, ikki kishilik',
            defaults={
                'base_price': Decimal('1200000.00'),
                'max_occupancy': 2,
                'description': 'Ish safaridagilar uchun qulay ikki karavotli xona.',
                'amenities': ['Ikkita karavot', 'Ish stoli', 'Xona ichida hammom', 'Tezkor internet'],
            }
        )

        # 6. Physical Rooms
        room101, _ = Room.objects.get_or_create(
            hotel=hotel, room_number='101',
            defaults={'floor': 1, 'room_type': standard, 'status': RoomStatus.AVAILABLE}
        )
        room102, _ = Room.objects.get_or_create(
            hotel=hotel, room_number='102',
            defaults={'floor': 1, 'room_type': standard, 'status': RoomStatus.AVAILABLE}
        )
        room201, _ = Room.objects.get_or_create(
            hotel=hotel, room_number='201',
            defaults={'floor': 2, 'room_type': deluxe, 'status': RoomStatus.OCCUPIED}
        )
        room202, _ = Room.objects.get_or_create(
            hotel=hotel, room_number='202',
            defaults={'floor': 2, 'room_type': deluxe, 'status': RoomStatus.AVAILABLE}
        )

        # 7. Guests
        guest1, _ = Guest.objects.get_or_create(
            hotel=hotel,
            email='guest.john@example.com',
            defaults={
                'first_name': 'John',
                'last_name': 'Doe',
                'phone': '+12025550199',
                'nationality': 'USA',
                'id_type': 'passport',
                'id_number': 'US987654321',
                'is_vip': True,
            }
        )

        guest2, _ = Guest.objects.get_or_create(
            hotel=hotel,
            email='sarah.connor@example.com',
            defaults={
                'first_name': 'Sarah',
                'last_name': 'Connor',
                'phone': '+447911123456',
                'nationality': 'Buyuk Britaniya',
                'id_type': 'passport',
                'id_number': 'GB554433221',
            }
        )

        # 8. Bookings
        today = date.today()
        b1, _ = Booking.objects.get_or_create(
            hotel=hotel,
            room=room201,
            guest=guest1,
            defaults={
                'check_in': today - timedelta(days=1),
                'check_out': today + timedelta(days=3),
                'status': BookingStatus.CHECKED_IN,
                'num_adults': 2,
                'rate_per_night': deluxe.base_price,
                'total_amount': deluxe.base_price * 4,
                'created_by': manager,
            }
        )

        # 9. Payment
        Payment.objects.get_or_create(
            booking=b1,
            hotel=hotel,
            defaults={
                'amount': b1.total_amount,
                'status': PaymentStatus.SUCCEEDED,
                'provider': 'stripe',
                'provider_transaction_id': 'ch_demo_123456789',
            }
        )

        # 10. Housekeeping Task
        HousekeepingTask.objects.get_or_create(
            hotel=hotel,
            room=room102,
            defaults={
                'status': HousekeepingStatus.DIRTY,
                'notes': 'Checkout completed this morning. Deep clean requested.',
            }
        )

        self.stdout.write(self.style.SUCCESS(
            'Demo data seeded successfully! Hotel: Silk Road Palace Samarkand'
        ))
        for line in shown:
            self.stdout.write(f'New account: {line}')
