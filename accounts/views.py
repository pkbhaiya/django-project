from rest_framework import generics, permissions
from django.contrib.auth import get_user_model
from .serializers import RegisterSerializer, MeSerializer

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    """
    Public endpoint: create an account (name, email, password, whatsapp optional).
    """
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class MeView(generics.RetrieveAPIView):
    """
    Auth required: return current user's profile.
    """
    serializer_class = MeSerializer

    def get_object(self):
        return self.request.user
