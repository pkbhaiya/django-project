from django.conf import settings
from django.db import models

class ActivityLog(models.Model):
    ACTIONS = [
        ("LOGIN", "LOGIN"),
        ("LOGOUT", "LOGOUT"),
        ("VIEW_PAGE", "VIEW_PAGE"),
        ("CLICK_GENERATE", "CLICK_GENERATE"),
        ("COPY_RESULT", "COPY_RESULT"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities")
    action = models.CharField(max_length=32, choices=ACTIONS)
    path = models.CharField(max_length=255, blank=True)
    client_ts = models.DateTimeField(null=True, blank=True)  # optional timestamp from client

    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    country = models.CharField(max_length=64, blank=True)
    city = models.CharField(max_length=64, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.user_id} {self.action} {self.path} @ {self.created_at:%Y-%m-%d %H:%M}"
