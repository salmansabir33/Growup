from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import StudentProfile
from .serializers import EducationSerializer, MeSerializer, RegisterSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(MeSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    permission_classes = (permissions.AllowAny,)


class MeView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class EducationView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get_profile(self, user):
        try:
            return user.student_profile
        except StudentProfile.DoesNotExist as exc:
            raise NotFound("Student profile not found for this account.") from exc

    def get(self, request):
        profile = self.get_profile(request.user)
        return Response(EducationSerializer(profile).data)

    def put(self, request):
        profile = self.get_profile(request.user)
        serializer = EducationSerializer(profile, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request):
        profile = self.get_profile(request.user)
        serializer = EducationSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
