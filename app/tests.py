from datetime import timedelta

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from db.models import Table, Booking


class TableBookingTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.table1 = Table.objects.create(name="Table 1")
        self.table2 = Table.objects.create(name="Table 2")
        settings.BOOKING_DEFAULT_DURATION_HOURS = 2

    def test_get_all_tables(self):
        """
        Test GET request without date filter.
        Expect to return all tables.
        """
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["tables"]), 2)

    def test_get_available_tables_by_date(self):
        """
        Test GET request with a date filter.
        Create a booking for table1 and check
        that it is excluded from available tables.
        """
        start_time = timezone.now() + timedelta(hours=1)
        Booking.objects.create(
            table=self.table1,
            date=start_time,
            expired_at=start_time + timedelta(hours=settings.BOOKING_DEFAULT_DURATION_HOURS),
            client_name="Jee Tah",
            client_phone="+380999999999"
        )

        date_param = (start_time + timedelta(minutes=30)).strftime("%d.%m.%YT%H:%M")
        response = self.client.get("/", {"date": date_param})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        table_ids = [t["id"] for t in response.data["tables"]]
        self.assertNotIn(self.table1.id, table_ids)
        self.assertIn(self.table2.id, table_ids)

    def test_create_booking(self):
        """
        Test POST request to create a new booking.
        Ensure the booking is created correctly,
        expired_at is calculated, and client data is saved.
        """
        start_time = timezone.now() + timedelta(hours=3)
        data = {
            "table": self.table2.id,
            "date": start_time.isoformat(),
            "client_name": "Alice",
            "client_phone": "+9876543210"
        }
        response = self.client.post("/", data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        booking = Booking.objects.get(id=response.data["id"])
        self.assertEqual(booking.table, self.table2)
        self.assertEqual(booking.client_name, "Alice")
        self.assertEqual(booking.expired_at, start_time + timedelta(hours=settings.BOOKING_DEFAULT_DURATION_HOURS))
