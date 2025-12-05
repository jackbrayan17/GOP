import json

from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from django.contrib.auth.models import User

from .models import Message, Notification


class MessageConsumer(WebsocketConsumer):
    group_name = "messaging"

    def connect(self):
        async_to_sync(self.channel_layer.group_add)(self.group_name, self.channel_name)
        self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(self.group_name, self.channel_name)

    def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return
        payload = json.loads(text_data)
        action = payload.get("action", "message")

        if action == "typing":
            async_to_sync(self.channel_layer.group_send)(
                self.group_name,
                {
                    "type": "typing",
                    "sender": payload.get("sender_name"),
                },
            )
            return

        sender_id = payload.get("sender")
        receiver_id = payload.get("receiver")
        subject = payload.get("subject", "Message")
        body = payload.get("body", "")
        property_id = payload.get("property")
        booking_id = payload.get("booking")
        try:
            sender = User.objects.get(id=sender_id)
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return
        msg = Message.objects.create(
            sender=sender,
            receiver=receiver,
            subject=subject,
            body=body,
            related_property_id=property_id,
            related_booking_id=booking_id,
        )
        Notification.objects.create(
            user=receiver,
            kind="message",
            title=f"Nouveau message de {sender.username}",
            body=body[:180],
        )
        async_to_sync(self.channel_layer.group_send)(
            self.group_name,
            {
                "type": "broadcast_message",
                "id": msg.id,
                "sender": sender.username,
                "receiver": receiver.username,
                "subject": subject,
                "body": body,
                "related_property": property_id,
                "related_booking": booking_id,
                "created_at": msg.created_at.isoformat(),
            },
        )

    def broadcast_message(self, event):
        self.send(text_data=json.dumps(event))

    def typing(self, event):
        self.send(text_data=json.dumps({"typing": event.get("sender")}))
