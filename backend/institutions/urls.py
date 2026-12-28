from django.urls import path

from .views import UniversityDetailView, UniversityFormView, UniversityListView

urlpatterns = [
    path("universities/", UniversityListView.as_view(), name="university-list"),
    path(
        "universities/<int:pk>/",
        UniversityDetailView.as_view(),
        name="university-detail",
    ),
    path("me/university/", UniversityFormView.as_view(), name="me-university"),
]

