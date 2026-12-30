from rest_framework import serializers

from .models import University


class UniversityListSerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = (
            "id",
            "name",
            "province",
            "city",
            "sector",
            "discipline",
            "recognized",
            "website",
            "bachelors_admission_closing_date",
            "masters_admission_closing_date",
            "phd_admission_closing_date",
        )


UNIVERSITY_FORM_FIELDS = (
    "id",
    "name",
    "province",
    "city",
    "sector",
    "discipline",
    "chartered_by",
    "university_category",
    "campuses",
    "website",
    "address",
    "phone_numbers",
    "departments",
    "established_since",
    "recognized",
    "distance_education",
    "total_enrollment",
    "bachelors_masters_students",
    "ms_mphil_students",
    "phd_students",
    "fulltime_faculty",
    "phd_faculty",
    "student_pass_rate",
    "gender_ratio",
    "google_map_url",
    "hec_detail_url",
    "bachelors_admission_closing_date",
    "masters_admission_closing_date",
    "phd_admission_closing_date",
)


class UniversityDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = UNIVERSITY_FORM_FIELDS
        read_only_fields = fields


class UniversityFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = UNIVERSITY_FORM_FIELDS
        read_only_fields = ("id",)

