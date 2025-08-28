"""
ASGI config for web_django project with Django Channels.
"""

import os
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "web_django.settings")

django_asgi_app = get_asgi_application()

try:
    from ngos.routing import websocket_urlpatterns as ngo_ws_patterns
except Exception:
    ngo_ws_patterns = []

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(ngo_ws_patterns)
    ),
})
