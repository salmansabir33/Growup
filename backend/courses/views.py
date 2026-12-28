from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsStudent, IsTeacher
from .models import Course, Enrollment
from .serializers import CourseSerializer, EnrollmentSerializer


class CourseListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = CourseSerializer

    def get_queryset(self):
        qs = Course.objects.select_related("teacher").all()
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        is_paid = self.request.query_params.get("is_paid")
        if is_paid in ("true", "1", "false", "0"):
            qs = qs.filter(is_paid=is_paid in ("true", "1"))
        return qs


class CourseDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = CourseSerializer
    queryset = Course.objects.select_related("teacher")


class TeacherCourseListCreateView(generics.ListCreateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsTeacher)
    serializer_class = CourseSerializer

    def get_queryset(self):
        return Course.objects.filter(teacher=self.request.user).select_related("teacher")

    def perform_create(self, serializer):
        serializer.save(teacher=self.request.user)


class TeacherCourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsTeacher)
    serializer_class = CourseSerializer

    def get_queryset(self):
        return Course.objects.filter(teacher=self.request.user)


class EnrollView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)

    def post(self, request, pk):
        try:
            course = Course.objects.get(pk=pk)
        except Course.DoesNotExist as exc:
            raise ValidationError("Course not found.") from exc

        if Enrollment.objects.filter(student=request.user, course=course).exists():
            raise ValidationError("Already enrolled.")

        if course.is_paid:
            if not request.data.get("confirm_purchase"):
                raise PermissionDenied("Paid course. Send confirm_purchase=true to buy.")
            amount = course.price
        else:
            amount = 0

        enrollment = Enrollment.objects.create(
            student=request.user,
            course=course,
            amount_paid=amount,
        )
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)


class MyEnrollmentsView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated, IsStudent)
    serializer_class = EnrollmentSerializer

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user).select_related(
            "course", "course__teacher"
        )
