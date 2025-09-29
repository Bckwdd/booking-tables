from datetime import datetime, timedelta

from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.serializers import TableSerializer, BookingSerializer
from db.models import *


class TableBookingAV(APIView):
    """
    API endpoint for managing table bookings.

    Supports retrieving available tables and creating new bookings.
    """

    def get(self, request):
        """
        Retrieve a list of tables.

        Optional query parameter:
        - date (str): Filter tables by availability at the specified date and time.
                      Format: "DD.MM.YYYYTHH:MM".

        Responses:
        - 200 OK: Returns a list of tables.
          Example:
          {
              "tables": [
                  {"id": 1, "name": "Table 1"},
                  {"id": 2, "name": "Table 2"}
              ]
          }
        - 400 Bad Request: Invalid date format.
          Example:
          {
              "error": "Invalid date format."
          }
        """
        date_param = request.query_params.get('date')
        tables = Table.objects.all()

        if date_param:
            try:
                date = datetime.strptime(date_param, "%d.%m.%YT%H:%M")
            except ValueError:
                return Response(
                    {"error": "Invalid date format."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            end = date + timedelta(hours=settings.BOOKING_DEFAULT_DURATION_HOURS)

            busy_tables = Booking.objects.filter(
                date__lt=end,
                expired_at__gt=date
            ).values_list("table_id", flat=True)
            tables = tables.exclude(id__in=busy_tables)

        serializer = TableSerializer(tables, many=True)
        return Response({"tables": serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        """
        Create a new booking for a table.

        Request body (JSON):
        - table (int): ID of the table to book.
        - date (str): Booking start time.
        - client_name (str): Name of the client.
        - client_phone (str): Phone number of the client.

        Responses:
        - 201 Created: Booking successfully created.
          Example:
          {
              "id": 1,
              "table": 1,
              "date": "2025-09-30T19:00:00",
              "expired_at": "2025-09-30T16:00:00",
              "client_name": "Jee Tah",
              "client_phone": "+380999999999"
          }
        - 400 Bad Request: Validation error or table cannot be booked.
        """
        serializer = BookingSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    table = serializer.validated_data.get('table')
                    start_time = serializer.validated_data.get('date')
                    end_time = serializer.validated_data.get('expired_at')

                    conflicting_bookings = Booking.objects.filter(
                        table=table,
                        date__lt=end_time,
                        expired_at__gt=start_time
                    ).select_for_update(skip_locked=True)

                    if conflicting_bookings.exists():
                        return Response(
                            {"error": "This table is already booked for the specified time."},
                            status=status.HTTP_409_CONFLICT
                        )

                    serializer.save()

            except models.ProtectedError:
                return Response(
                    {"error": "This table cannot be booked."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
