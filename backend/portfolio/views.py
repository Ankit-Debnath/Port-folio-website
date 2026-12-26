from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Count, Q
from django.middleware.csrf import get_token
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework import generics, status
from config.throttles import LoginRateThrottle
from .models import Achievement, Education, Experience, Profile, Project, Skill
from .serializers import (
    AchievementSerializer, EducationSerializer, ExperienceSerializer,
    ProfileSerializer, ProjectSerializer, PublicExperienceSerializer, SkillSerializer,
)
from contact.models import ContactMessage


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def profile_api(request):
    profile = Profile.objects.first()
    return Response(ProfileSerializer(profile, context={'request': request}).data if profile else {})


class ProjectListAPI(generics.ListAPIView):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        return Project.objects.filter(is_published=True)


class ProjectDetailAPI(generics.RetrieveAPIView):
    serializer_class = ProjectSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Project.objects.filter(is_published=True)


class SkillListAPI(generics.ListAPIView):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class EducationListAPI(generics.ListAPIView):
    queryset = Education.objects.all()
    serializer_class = EducationSerializer


class ExperienceListAPI(generics.ListAPIView):
    queryset = Experience.objects.all()
    serializer_class = PublicExperienceSerializer


class AchievementListAPI(generics.ListAPIView):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def csrf_api(request):
    csrf_token = get_token(request)
    return Response({
        'detail': 'CSRF cookie set.',
        'csrfToken': csrf_token,
    })


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
@csrf_protect
def login_api(request):
    username = request.data.get('username', '')
    password = request.data.get('password', '')
    user = authenticate(request, username=username, password=password)
    if user is None or not user.is_staff:
        return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)
    login(request, user)
    return Response({'id': user.id, 'username': user.username, 'email': user.email})


@api_view(['POST'])
@permission_classes([IsAdminUser])
def logout_api(request):
    logout(request)
    return Response({'detail': 'Logged out.'})


@api_view(['GET'])
@permission_classes([IsAdminUser])
def me_api(request):
    return Response({'id': request.user.id, 'username': request.user.username, 'email': request.user.email})


@api_view(['POST'])
@permission_classes([IsAdminUser])
def change_password_api(request):
    current_password = request.data.get('current_password', '')
    new_password = request.data.get('new_password', '')
    confirm_password = request.data.get('confirm_password', '')

    if not request.user.check_password(current_password):
        return Response({'detail': 'Current password is incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
    if new_password != confirm_password:
        return Response({'detail': 'New password and confirmation do not match.'}, status=status.HTTP_400_BAD_REQUEST)
    if not new_password:
        return Response({'detail': 'New password is required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        validate_password(new_password, request.user)
    except DjangoValidationError as error:
        return Response({'detail': ' '.join(error.messages)}, status=status.HTTP_400_BAD_REQUEST)

    request.user.set_password(new_password)
    request.user.save(update_fields=['password'])
    update_session_auth_hash(request, request.user)
    return Response({'detail': 'Password changed successfully.'})


@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_api(request):
    stats = Project.objects.aggregate(
        total=Count('id'),
        published=Count('id', filter=Q(is_published=True)),
        drafts=Count('id', filter=Q(is_published=False)),
    )
    stats['skills'] = Skill.objects.count()
    stats['education'] = Education.objects.count()
    stats['experience'] = Experience.objects.count()
    stats['achievements'] = Achievement.objects.count()
    stats['messages'] = ContactMessage.objects.count()
    stats['unread_messages'] = ContactMessage.objects.filter(is_read=False).count()
    return Response(stats)


class AdminProjectListAPI(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer


class AdminProjectDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer


class AdminSkillListAPI(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class AdminSkillDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer


class AdminEducationListAPI(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Education.objects.all()
    serializer_class = EducationSerializer


class AdminEducationDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Education.objects.all()
    serializer_class = EducationSerializer


class AdminExperienceListAPI(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Experience.objects.all()
    serializer_class = ExperienceSerializer


class AdminExperienceDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Experience.objects.all()
    serializer_class = ExperienceSerializer


class AdminAchievementListAPI(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer


class AdminAchievementDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer


class AdminProfileAPI(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = ProfileSerializer

    def get_object(self):
        return Profile.objects.first() or Profile.objects.create()

# Create your views here.
