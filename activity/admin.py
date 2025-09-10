from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "action", "path", "country", "city", "ip", "created_at")
    list_filter = ("action", "country", "city", "created_at")
    search_fields = ("user__email", "path", "ip", "user_agent")
    date_hierarchy = "created_at"
