from rest_framework import serializers

from .models import Scholarship


class ScholarshipListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scholarship
        fields = (
            "id",
            "title",
            "category",
            "deadline",
            "deadline_status",
            "degree_level",
            "source",
            "scholarship_url",
        )


class ScholarshipDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scholarship
        fields = (
            "id",
            "source",
            "title",
            "category",
            "scholarship_url",
            "deadline",
            "deadline_status",
            "degree_level",
            "available_seats",
            "funding_amounts",
            "nationality",
            "age_limit",
            "apply_portal",
            "introduction",
            "eligibility",
            "how_to_apply",
            "selection_criteria",
            "financial_support",
            "study_plan",
            "terms_conditions",
            "required_documents",
            "faqs",
            "other_pages",
        )
