"""POST /api/v1/sales/requests/: the landing page's "Tanlash" form (no login)."""
import html
import logging
import re

from django.conf import settings
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.money import som
from .models import TariffRequest

logger = logging.getLogger(__name__)


class TariffRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = TariffRequest
        fields = ('plan', 'payment_method', 'name', 'phone', 'hotel_name', 'city', 'note')
        extra_kwargs = {'note': {'max_length': 1000}}

    def validate_phone(self, value):
        digits = re.sub(r'\D', '', value)
        if not 9 <= len(digits) <= 15:
            raise serializers.ValidationError("Telefon raqamini to'liq yozing, masalan +998 90 123 45 67.")
        return value.strip()


def notify_team(req: TariffRequest) -> None:
    """Tell the StarHotel team in Telegram (SALES_TELEGRAM_BOT_TOKEN / SALES_TELEGRAM_CHAT_ID). Optional."""
    token, chat_id = settings.SALES_TELEGRAM_BOT_TOKEN, settings.SALES_TELEGRAM_CHAT_ID
    if not (token and chat_id):
        return
    from apps.telegram_bot.api import TelegramAPI, TelegramError
    e = html.escape
    text = (
        f"<b>Yangi tarif arizasi</b>\n\n"
        f"Tarif: <b>{e(req.get_plan_display())}</b> ({som(req.monthly_price)} / oy)\n"
        f"To'lov: <b>{e(req.get_payment_method_display())}</b>\n\n"
        f"Mehmonxona: {e(req.hotel_name)}" + (f", {e(req.city)}" if req.city else '') + "\n"
        f"Ism: {e(req.name)}\n"
        f"Telefon: {e(req.phone)}"
        + (f"\n\nIzoh: {e(req.note)}" if req.note else '')
    )
    try:
        TelegramAPI(token).call('sendMessage', chat_id=chat_id, text=text, parse_mode='HTML')
    except (TelegramError, OSError):
        logger.exception('Could not send tariff request %s to Telegram', req.pk)


class TariffRequestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = 'sales'

    def post(self, request):
        ser = TariffRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        req = ser.save()
        notify_team(req)
        return Response({'id': req.id, 'plan': req.get_plan_display(), 'monthly_price': req.monthly_price}, status=201)
