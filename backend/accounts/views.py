from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import StudentProfile
from .permissions import IsStudent
from .serializers import (
    EducationSerializer,
    MeSerializer,
    MeUpdateSerializer,
    StudentRegisterSerializer,
    TeacherRegisterSerializer,
    profile_is_complete,
)

User = get_user_model()


class _RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(MeSerializer(user).data, status=status.HTTP_201_CREATED)


class RegisterView(_RegisterView):
    serializer_class = StudentRegisterSerializer


class TeacherRegisterView(_RegisterView):
    serializer_class = TeacherRegisterSerializer


class LoginView(TokenObtainPairView):
    permission_classes = (permissions.AllowAny,)


class MeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = MeSerializer

    def get(self, request):
        return Response(MeSerializer(request.user).data)

    @extend_schema(request=MeUpdateSerializer, responses=MeSerializer)
    def patch(self, request):
        serializer = MeUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        profile = getattr(request.user, "student_profile", None)
        if profile:
            profile.onboarding_complete = profile_is_complete(request.user, profile)
            profile.save(update_fields=["onboarding_complete", "updated_at"])
        return Response(MeSerializer(request.user).data)


class EducationView(generics.RetrieveUpdateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = EducationSerializer

    def get_object(self):
        try:
            return self.request.user.student_profile
        except StudentProfile.DoesNotExist as exc:
            raise NotFound("Student profile not found for this account.") from exc
