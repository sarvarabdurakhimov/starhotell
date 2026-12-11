"""Reporting and analytics views scoped strictly to the authorized hotel."""
from datetime import date
from django.utils import timezone
from django.db.models import Sum, Count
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
                target_date = timezone.localdate()
        else:
            target_date = timezone.localdate()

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


class RoomStatsView(APIView):
    """GET .../reports/rooms/?days=30 — which rooms (and room types) are booked most over the last N days.

    Per room: bookings that started in the period, nights occupied in it, occupancy %, and the stay
    value earned in it (a booking's total spread evenly over its nights, so a stay crossing the period
    edge counts only its nights inside).
    """
    permission_classes = [IsHotelManager]

    def get(self, request, hotel_id):
        from collections import defaultdict
        from datetime import timedelta
        from decimal import Decimal
        from zoneinfo import ZoneInfo
        from django.utils import timezone
        from apps.hotels.models import Hotel

        try:
            days = min(max(int(request.query_params.get('days', 30)), 7), 366)
        except ValueError:
            days = 30
        hotel = Hotel.objects.filter(pk=hotel_id).first()
        try:
            today = timezone.localtime(timezone.now(), ZoneInfo(hotel.timezone)).date()
        except Exception:
            today = timezone.localdate()
        first, end = today - timedelta(days=days - 1), today + timedelta(days=1)  # nights first..today

        rooms = list(Room.objects.filter(hotel_id=hotel_id).select_related('room_type'))
        stats = {r.id: {'bookings': 0, 'nights': 0, 'revenue': Decimal('0')} for r in rooms}
        stays = Booking.objects.filter(
            hotel_id=hotel_id,
            status__in=[BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN, BookingStatus.CHECKED_OUT],
            check_in__lt=end, check_out__gt=first,
        ).values_list('room_id', 'check_in', 'check_out', 'total_amount')
        for room_id, check_in, check_out, total in stays:
            s = stats.get(room_id)
            if s is None:
                continue
            inside = (min(check_out, end) - max(check_in, first)).days
            all_nights = max((check_out - check_in).days, 1)
            s['nights'] += inside
            s['revenue'] += (total or 0) * inside / all_nights
            if check_in >= first:
                s['bookings'] += 1

        def row(name, kind, count, s):
            return {
                'name': name, 'room_type': kind, 'rooms': count,
                'bookings': s['bookings'], 'nights': s['nights'],
                'occupancy_percent': round(s['nights'] / (days * count) * 100, 1) if count else 0.0,
                'revenue': str(round(s['revenue'])),
            }

        by_room = [row(r.room_number, r.room_type.name if r.room_type else '', 1, stats[r.id]) for r in rooms]
        types = defaultdict(lambda: {'rooms': 0, 'bookings': 0, 'nights': 0, 'revenue': Decimal('0')})
        for r in rooms:
            t = types[r.room_type.name if r.room_type else '']
            t['rooms'] += 1
            for k in ('bookings', 'nights', 'revenue'):
                t[k] += stats[r.id][k]
        by_type = [row(name or '—', name, t['rooms'], t) for name, t in types.items()]

        def order(x):
            return -x['bookings'], -x['nights'], x['name']

        return Response({
            'days': days, 'from': first.isoformat(), 'to': today.isoformat(),
            'rooms': sorted(by_room, key=order), 'room_types': sorted(by_type, key=order),
        })
