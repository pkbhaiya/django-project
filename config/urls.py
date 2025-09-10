from django.contrib import admin
from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import RegisterView, MeView
from activity.views import BeaconView
from activity.views import AdminUsersView, AdminActivityView, AdminDashboardView


urlpatterns = [
    path("admin/", admin.site.urls),

    # auth
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", TokenObtainPairView.as_view(permission_classes=[AllowAny]), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(permission_classes=[AllowAny]), name="token_refresh"),

    # me
    path("api/me/", MeView.as_view(), name="me"),

    # activity
    path("api/activity/beacon/", BeaconView.as_view(), name="activity_beacon"),
    path("api/admin-api/users/", AdminUsersView.as_view(), name="admin_users"),
    path("api/admin-api/activity/", AdminActivityView.as_view(), name="admin_activity"),
    path("api/admin-api/dashboard/", AdminDashboardView.as_view(), name="admin_dashboard"),
]
