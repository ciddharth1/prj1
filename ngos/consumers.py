from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

class NGONotificationsConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        if not self.scope.get("user") or not self.scope["user"].is_authenticated:
            await self.close()
            return
        user = self.scope["user"]
        # Only NGOs can join NGO group
        if getattr(user, "is_ngo", False):
            self.group_name = f"ngo_{user.id}"
            # Personal NGO channel
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            # Common broadcast channel for all NGOs
            await self.channel_layer.group_add("ngo_all", self.channel_name)
            await self.accept()
        else:
            await self.close()

    async def disconnect(self, code):
        group = getattr(self, "group_name", None)
        if group:
            await self.channel_layer.group_discard(group, self.channel_name)
        # Also discard from common group if present
        await self.channel_layer.group_discard("ngo_all", self.channel_name)

    async def ngo_event(self, event):
        # Generic handler for messages sent to NGO group
        await self.send_json(event.get("data", {}))


class VolunteerNotificationsConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        if not self.scope.get("user") or not self.scope["user"].is_authenticated:
            await self.close()
            return
        user = self.scope["user"]
        # Volunteers or staff can join their own group
        self.group_name = f"volunteer_{user.id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        group = getattr(self, "group_name", None)
        if group:
            await self.channel_layer.group_discard(group, self.channel_name)

    async def volunteer_event(self, event):
        await self.send_json(event.get("data", {}))
