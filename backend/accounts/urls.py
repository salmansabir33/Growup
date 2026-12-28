from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    EducationView,
    LoginView,
    MeView,
    RegisterView,
    TeacherRegisterView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/register/teacher/", TeacherRegisterView.as_view(), name="auth-register-teacher"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("me/education/", EducationView.as_view(), name="me-education"),
]
