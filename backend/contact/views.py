from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAdminUser
from config.throttles import ContactRateThrottle
from .models import ContactMessage
from .serializers import ContactMessageSerializer


class ContactCreateAPI(generics.CreateAPIView):
    permission_classes = [AllowAny]
    throttle_classes = [ContactRateThrottle]
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer


class AdminContactListAPI(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer


class AdminContactDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer

# Create your views here.
