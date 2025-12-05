from django.urls import path

from . import consumers

websocket_urlpatterns = [
    path("ws/messaging/", consumers.MessageConsumer.as_asgi()),
]
