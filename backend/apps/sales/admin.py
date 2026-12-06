from django.contrib import admin

from .models import TariffRequest


@admin.register(TariffRequest)
class TariffRequestAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'hotel_name', 'name', 'phone', 'plan', 'payment_method', 'status')
    list_filter = ('status', 'plan', 'payment_method')
    list_editable = ('status',)
    search_fields = ('hotel_name', 'name', 'phone', 'city')
    readonly_fields = ('created_at', 'updated_at')
