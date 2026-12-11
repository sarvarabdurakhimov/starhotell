from rest_framework import serializers
from .models import SeasonalRate, Room, RoomType, RoomStatus


class RoomTypeSerializer(serializers.ModelSerializer):
    photos = serializers.SerializerMethodField()

    class Meta:
        model = RoomType
        fields = ('id', 'name', 'description', 'max_occupancy', 'base_price', 'amenities', 'photos', 'created_at')
        read_only_fields = ('id', 'created_at')

    def get_photos(self, obj):
        return [
            {'id': pid, 'url': f'/api/v1/rooms/photos/{pid}.jpg'} for pid in obj.photos.values_list('id', flat=True)
        ]


class RoomSerializer(serializers.ModelSerializer):
    room_type_detail = RoomTypeSerializer(source='room_type', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Room
        fields = (
            'id', 'room_number', 'floor', 'status', 'status_display',
            'room_type', 'room_type_detail', 'description', 'notes', 'created_at'
        )
        read_only_fields = ('id', 'created_at')

    def validate(self, attrs):
        hotel_id = self.context['view'].kwargs.get('hotel_id')
        room_type = attrs.get('room_type')
        if room_type and str(room_type.hotel_id) != str(hotel_id):
            raise serializers.ValidationError({'room_type': 'Bu xona turi shu mehmonxonaga tegishli emas.'})

        new_status = attrs.get('status')
        if new_status == RoomStatus.AVAILABLE and self.instance:
            from apps.bookings.models import Booking, BookingStatus
            has_active_booking = Booking.objects.filter(
                room=self.instance,
                status=BookingStatus.CHECKED_IN,
            ).exists()
            if has_active_booking:
                raise serializers.ValidationError(
                    {
                        'status': 'Xonada ayni vaqtda yashayotgan mehmon mavjud. '
                        'Mehmon checkout qilmasdan xonani mavjud (available) deb belgilab bo‘lmaydi.'
                    }
                )
        return attrs


class SeasonalRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeasonalRate
        fields = ('id', 'name', 'start_date', 'end_date', 'price')

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Narx noldan katta bo'lishi kerak.")
        return value

    def validate(self, attrs):
        if attrs['end_date'] < attrs['start_date']:
            raise serializers.ValidationError({'end_date': "Tugash sanasi boshlanishidan oldin bo'lmasin."})
        return attrs
