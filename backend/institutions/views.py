from django.db.models import Q
from rest_framework import generics, permissions
from rest_framework.exceptions import NotFound

from accounts.permissions import IsUniversity
from .models import University, UniversityAccess
from .serializers import (
    UniversityDetailSerializer,
    UniversityFormSerializer,
    UniversityListSerializer,
)


class UniversityListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UniversityListSerializer

    def get_queryset(self):
        qs = University.objects.all()
        params = self.request.query_params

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

        return qs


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

