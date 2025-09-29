from django.urls import path

from app.views import TableBookingAV

urlpatterns = [
    path("", TableBookingAV.as_view()),
]
