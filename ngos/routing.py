from django.urls import path
from .consumers import NGONotificationsConsumer, VolunteerNotificationsConsumer

websocket_urlpatterns = [
    path("ws/ngo/", NGONotificationsConsumer.as_asgi()),
    path("ws/volunteer/", VolunteerNotificationsConsumer.as_asgi()),
]
