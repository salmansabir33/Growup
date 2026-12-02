from django.db.models import Q
from rest_framework import generics, permissions

from .models import Scholarship
from .serializers import ScholarshipDetailSerializer, ScholarshipListSerializer


class ScholarshipListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ScholarshipListSerializer

    def get_queryset(self):
        qs = Scholarship.objects.all()
        params = self.request.query_params

        search = params.get("search")
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(category__icontains=search)
                | Q(degree_level__icontains=search)
            )

        for field in ("category", "degree_level", "deadline_status", "source"):
            value = params.get(field)
            if value:
                qs = qs.filter(**{f"{field}__iexact": value})

        return qs


class ScholarshipDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ScholarshipDetailSerializer
    queryset = Scholarship.objects.all()
