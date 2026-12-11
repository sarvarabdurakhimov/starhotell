"""Reporting and analytics views scoped strictly to the authorized hotel."""
from datetime import date
from django.db.models import Sum, Count, Q
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.common.permissions import IsHotelManager
from apps.bookings.models import Booking, BookingStatus
from apps.rooms.models import Room


class OccupancyReportView(APIView):
    """GET /api/v1/hotels/{hotel_id}/reports/occupancy/"""
    permission_classes = [IsHotelManager]

    def get(self, request, hotel_id):
        target_date_str = request.query_params.get('date')
        if target_date_str:
            try:
                target_date = date.fromisoformat(target_date_str)
            except ValueError:
                target_date = date.today()
        else:
            target_date = date.today()

        total_rooms = Room.objects.filter(hotel_id=hotel_id).count()
        occupied_rooms = Booking.objects.filter(
            hotel_id=hotel_id,
            status__in=[BookingStatus.CHECKED_IN, BookingStatus.CONFIRMED],
            check_in__lte=target_date,
            check_out__gt=target_date,
        ).values('room_id').distinct().count()

        rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0.0

        return Response({
            'date': target_date.isoformat(),
            'total_rooms': total_rooms,
            'occupied_rooms': occupied_rooms,
            'occupancy_rate_percent': round(rate, 2),
        })


class RevenueReportView(APIView):
    """GET /api/v1/hotels/{hotel_id}/reports/revenue/"""
    permission_classes = [IsHotelManager]

    def get(self, request, hotel_id):
        total_revenue = Booking.objects.filter(
            hotel_id=hotel_id,
            status__in=[BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN, BookingStatus.CHECKED_OUT],
        ).aggregate(total=Sum('total_amount'))['total'] or 0

        booking_counts = Booking.objects.filter(hotel_id=hotel_id).values('status').annotate(count=Count('id'))

        return Response({
            'hotel_id': hotel_id,
            'total_revenue': str(total_revenue),
            'bookings_by_status': list(booking_counts),
        })


class OccupancyTrendView(APIView):
    """GET .../reports/occupancy/trend/?days=30 — rooms occupied each night of the last N days (hotel time).

    Past nights count guests who already left too (checked out), not only those still in the house.
    """
    permission_classes = [IsHotelManager]

    def get(self, request, hotel_id):
        from datetime import timedelta
        from zoneinfo import ZoneInfo
        from django.utils import timezone
        from apps.hotels.models import Hotel

        try:
            days = min(max(int(request.query_params.get('days', 30)), 7), 90)
        except ValueError:
            days = 30
        hotel = Hotel.objects.filter(pk=hotel_id).first()
        try:
            today = timezone.localtime(timezone.now(), ZoneInfo(hotel.timezone)).date()
        except Exception:
            today = timezone.localdate()
        first = today - timedelta(days=days - 1)

        total = Room.objects.filter(hotel_id=hotel_id).count()
        stays = Booking.objects.filter(
            hotel_id=hotel_id,
            status__in=[BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN, BookingStatus.CHECKED_OUT],
            check_in__lte=today, check_out__gt=first,
        ).values_list('room_id', 'check_in', 'check_out')

        rooms_by_night = {first + timedelta(days=i): set() for i in range(days)}
        for room_id, check_in, check_out in stays:
            night = max(check_in, first)
            while night < check_out and night <= today:
                rooms_by_night[night].add(room_id)
                night += timedelta(days=1)

        points = [{
            'date': d.isoformat(),
            'occupied': len(r),
            'percent': round(len(r) / total * 100, 1) if total else 0.0,
        } for d, r in rooms_by_night.items()]
        avg = round(sum(p['percent'] for p in points) / len(points), 1) if points else 0.0
        return Response({'total_rooms': total, 'average_percent': avg, 'days': points})
