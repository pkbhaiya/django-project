from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status, throttling
from django.utils.dateparse import parse_datetime
from .models import ActivityLog
from .utils import get_client_ip, geo_lookup

ALLOWED_ACTIONS = {"LOGIN","LOGOUT","VIEW_PAGE","CLICK_GENERATE","COPY_RESULT"}

class BeaconThrottle(throttling.UserRateThrottle):
    rate = "60/min"  # plenty for UI beacons; adjust later if needed

class BeaconView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [BeaconThrottle]

    def post(self, request):
        """
        Expected JSON: { "action": "VIEW_PAGE", "path": "/price-calculator", "ts": "2025-09-09T12:34:56Z" }
        """
        data = request.data or {}
        action = str(data.get("action", "")).upper()
        path = str(data.get("path", ""))[:255]
        ts_raw = data.get("ts")

        if action not in ALLOWED_ACTIONS:
            return Response({"detail": "Invalid action"}, status=status.HTTP_400_BAD_REQUEST)

        client_ts = parse_datetime(ts_raw) if isinstance(ts_raw, str) else None

        ip = get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")[:500]
        country, city = geo_lookup(ip) if ip else ("", "")

        ActivityLog.objects.create(
            user=request.user,
            action=action,
            path=path,
            client_ts=client_ts,
            ip=ip,
            user_agent=ua,
            country=country or "",
            city=city or "",
        )
        # 204 = No Content; perfect for beacons (non-blocking)
        return Response(status=status.HTTP_204_NO_CONTENT)


from rest_framework import generics, permissions
from django.contrib.auth import get_user_model
from django.db.models import Count
from datetime import timedelta
from django.utils import timezone

from accounts.serializers import AdminUserListSerializer
from .serializers import ActivityLogSerializer
from .models import ActivityLog

User = get_user_model()

class IsStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)

class AdminUsersView(generics.ListAPIView):
    permission_classes = [IsStaff]
    serializer_class = AdminUserListSerializer
    queryset = User.objects.all().order_by("-date_joined")

class AdminActivityView(generics.ListAPIView):
    permission_classes = [IsStaff]
    serializer_class = ActivityLogSerializer

    def get_queryset(self):
        qs = ActivityLog.objects.select_related("user").all().order_by("-created_at")
        # optional filters: ?action=CLICK_GENERATE&user=123
        action = self.request.query_params.get("action")
        user_id = self.request.query_params.get("user")
        if action:
            qs = qs.filter(action=action)
        if user_id:
            qs = qs.filter(user_id=user_id)
        return qs

class AdminDashboardView(generics.GenericAPIView):
    permission_classes = [IsStaff]

    def get(self, request):
        now = timezone.now()
        week_ago = now - timedelta(days=7)

        data = {
            "total_users": User.objects.count(),
            "logins_last_7d": ActivityLog.objects.filter(action="LOGIN", created_at__gte=week_ago).count(),
            "actions": list(
                ActivityLog.objects.values("action").annotate(c=Count("id")).order_by("-c")
            ),
            "countries": list(
                ActivityLog.objects.values("country").annotate(c=Count("id")).order_by("-c")
            ),
        }
        return Response(data)
