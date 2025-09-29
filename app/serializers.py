import datetime

from django.conf import settings
from django.utils import timezone
from rest_framework import serializers

from db.models import Table, Booking


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['id', 'table', 'date', 'expired_at', 'client_name', 'client_phone']
        read_only_fields = ['expired_at']

    def validate_date(self, value):
        if value < timezone.now():
            raise serializers.ValidationError({"error": "Can't book for a past time"})
        return value

    def validate(self, data):
        start_time = data['date']
        end_time = start_time + datetime.timedelta(hours=settings.BOOKING_DEFAULT_DURATION_HOURS)

        data['expired_at'] = end_time

        return data
