from django.urls import path

from .views import (
    CourseDetailView,
    CourseListView,
    EnrollView,
    MyEnrollmentsView,
    TeacherCourseDetailView,
    TeacherCourseListCreateView,
)

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("courses/<int:pk>/", CourseDetailView.as_view(), name="course-detail"),
    path("courses/<int:pk>/enroll/", EnrollView.as_view(), name="course-enroll"),
    path("me/enrollments/", MyEnrollmentsView.as_view(), name="me-enrollments"),
    path("teacher/courses/", TeacherCourseListCreateView.as_view(), name="teacher-courses"),
    path(
        "teacher/courses/<int:pk>/",
        TeacherCourseDetailView.as_view(),
        name="teacher-course-detail",
    ),
]
