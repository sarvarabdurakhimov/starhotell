from django.urls import path
from . import views

app_name = 'memberships'

urlpatterns = [
    path('hotels/<int:hotel_id>/members/', views.HotelMemberListView.as_view(), name='member_list'),
]
