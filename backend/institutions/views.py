from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, permissions
from rest_framework.exceptions import NotFound, ValidationError

from accounts.models import UserRole
from accounts.permissions import IsUniversity
from .matching import (
    apply_admission_filter,
    apply_subject_filter,
    order_by_degree_date,
    parse_admission,
    parse_degree,
    recommended_queryset,
    wants_recommendations,
)
from .models import University, UniversityAccess
from .serializers import (
    UniversityDetailSerializer,
    UniversityFormSerializer,
    UniversityListSerializer,
)


@extend_schema(
    parameters=[
        OpenApiParameter("search", str, description="Search name, city, or province"),
        OpenApiParameter("city", str, description="Filter by city"),
        OpenApiParameter("province", str),
        OpenApiParameter("sector", str),
        OpenApiParameter("discipline", str),
        OpenApiParameter("recognized", str),
        OpenApiParameter("degree", str, description="bachelors, masters, or phd"),
        OpenApiParameter("subject", str, description="Filter by subject or discipline"),
        OpenApiParameter(
            "admission",
            str,
            description="open, closing_soon, or closed. Requires degree.",
        ),
        OpenApiParameter(
            "recommended",
            bool,
            description="Student recommendations from completed onboarding. Ignores other filters.",
        ),
    ]
)
class UniversityListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UniversityListSerializer

    def get_queryset(self):
        qs = University.objects.all()
        params = self.request.query_params

        if wants_recommendations(params):
            if self.request.user.role != UserRole.STUDENT:
                raise ValidationError("Recommendations are only for students.")
            profile = getattr(self.request.user, "student_profile", None)
            if not profile or not profile.onboarding_complete:
                raise ValidationError("Complete onboarding to use recommendations.")
            return recommended_queryset(qs, profile)

        search = params.get("search")
        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(city__icontains=search)
                | Q(province__icontains=search)
            )

        for field in ("province", "city", "sector", "discipline", "recognized"):
            value = params.get(field)
            if value:
                qs = qs.filter(**{f"{field}__iexact": value})

        qs = apply_subject_filter(qs, params.get("subject"))
        degree = parse_degree(params.get("degree"))
        admission = parse_admission(params.get("admission"))
        qs = apply_admission_filter(qs, degree, admission)
        return order_by_degree_date(qs, degree)


class UniversityDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UniversityDetailSerializer
    queryset = University.objects.all()


class UniversityFormView(generics.RetrieveUpdateAPIView):
    """University account: load form from DB, save form back to DB."""

    permission_classes = (permissions.IsAuthenticated, IsUniversity)
    serializer_class = UniversityFormSerializer

    def get_object(self):
        try:
            return self.request.user.university_access.university
        except UniversityAccess.DoesNotExist as exc:
            raise NotFound("No university access granted for this account.") from exc
