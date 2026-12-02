"""Hotel staff list (used to assign housekeeping tasks)."""
from rest_framework import generics

from apps.common.permissions import IsHotelMember
from .models import HotelMembership
from .serializers import HotelMembershipSerializer


class HotelMemberListView(generics.ListAPIView):
    """GET /api/v1/hotels/{hotel_id}/members/"""
    serializer_class = HotelMembershipSerializer
    permission_classes = [IsHotelMember]

    def get_queryset(self):
        return HotelMembership.objects.filter(
            hotel_id=self.kwargs['hotel_id'],
            is_active=True,
        ).select_related('user')
