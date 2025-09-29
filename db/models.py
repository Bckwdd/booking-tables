from django.db import models


class Table(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Booking(models.Model):
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    date = models.DateTimeField()
    expired_at = models.DateTimeField()
    client_name = models.CharField(max_length=255)
    client_phone = models.CharField(max_length=20)

    def __str__(self):
        return f"Booking for {self.table.id} fron {self.date} to {self.expired_at}"
