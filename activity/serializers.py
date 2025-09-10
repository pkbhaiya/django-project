from rest_framework import serializers
from .models import ActivityLog

class ActivityLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name  = serializers.CharField(source="user.name", read_only=True)

    class Meta:
        model = ActivityLog
        fields = (
            "id","user","user_email","user_name","action","path","client_ts",
            "ip","user_agent","country","city","created_at"
        )
