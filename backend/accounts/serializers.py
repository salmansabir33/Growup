from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import (
    CollegeGroup,
    CollegeYear,
    EducationLevel,
    StudentProfile,
)

User = get_user_model()

PROFILE_FIELDS = (
    "education_level",
    "college_year",
    "college_group",
    "matric_obtained",
    "matric_total",
    "first_year_obtained",
    "first_year_total",
    "university_degree",
    "university_semester",
    "cgpa",
    "interests",
    "goal",
    "hobbies",
)


def _require_marks(obtained, total, obtained_key, total_key, errors):
    if obtained is None:
        errors[obtained_key] = "Required."
    if total is None:
        errors[total_key] = "Required."
    if obtained is not None and total is not None:
        if total <= 0:
            errors[total_key] = "Must be greater than 0."
        elif obtained < 0:
            errors[obtained_key] = "Cannot be negative."
        elif obtained > total:
            errors[obtained_key] = "Cannot be greater than total."


def validate_education_payload(attrs, instance=None):
    """Conditional rules for college / university education + profile fields."""
    def get(key, default=None):
        if key in attrs:
            return attrs[key]
        if instance is not None:
            return getattr(instance, key, default)
        return default

    errors = {}
    level = get("education_level") or ""

    if level == EducationLevel.COLLEGE:
        year = get("college_year") or ""
        group = get("college_group") or ""
        if not year:
            errors["college_year"] = "Required for college."
        elif year not in CollegeYear.values:
            errors["college_year"] = "Must be 1st or 2nd."
        if not group:
            errors["college_group"] = "Required for college."
        elif group not in CollegeGroup.values:
            errors["college_group"] = "Invalid group."

        if year == CollegeYear.FIRST:
            _require_marks(
                get("matric_obtained"),
                get("matric_total"),
                "matric_obtained",
                "matric_total",
                errors,
            )
            attrs["first_year_obtained"] = None
            attrs["first_year_total"] = None
        elif year == CollegeYear.SECOND:
            _require_marks(
                get("first_year_obtained"),
                get("first_year_total"),
                "first_year_obtained",
                "first_year_total",
                errors,
            )
            attrs["matric_obtained"] = None
            attrs["matric_total"] = None

        attrs["university_degree"] = ""
        attrs["university_semester"] = None
        attrs["cgpa"] = None

    elif level == EducationLevel.UNIVERSITY:
        degree = get("university_degree") or ""
        semester = get("university_semester")
        cgpa = get("cgpa")
        if not degree:
            errors["university_degree"] = "Required for university."
        if semester is None:
            errors["university_semester"] = "Required for university."
        elif not (1 <= int(semester) <= 16):
            errors["university_semester"] = "Must be between 1 and 16."
        if cgpa is None or cgpa == "":
            errors["cgpa"] = "Required for university."
        else:
            try:
                cgpa_val = Decimal(str(cgpa))
            except Exception:
                errors["cgpa"] = "Invalid CGPA."
            else:
                if cgpa_val < 0 or cgpa_val > 4:
                    errors["cgpa"] = "Must be between 0.00 and 4.00."

        attrs["college_year"] = ""
        attrs["college_group"] = ""
        attrs["matric_obtained"] = None
        attrs["matric_total"] = None
        attrs["first_year_obtained"] = None
        attrs["first_year_total"] = None
    else:
        errors["education_level"] = "Must be college or university."

    for field in ("interests", "goal", "hobbies"):
        value = get(field)
        if value is None or str(value).strip() == "":
            errors[field] = "Required."

    if errors:
        raise serializers.ValidationError(errors)
    return attrs


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = PROFILE_FIELDS + ("onboarding_complete",)
        read_only_fields = ("onboarding_complete",)


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    date_of_birth = serializers.DateField()
    phone = serializers.CharField(max_length=20)

    education_level = serializers.ChoiceField(choices=EducationLevel.choices)
    college_year = serializers.ChoiceField(
        choices=CollegeYear.choices, required=False, allow_blank=True
    )
    college_group = serializers.ChoiceField(
        choices=CollegeGroup.choices, required=False, allow_blank=True
    )
    matric_obtained = serializers.IntegerField(required=False, allow_null=True)
    matric_total = serializers.IntegerField(required=False, allow_null=True)
    first_year_obtained = serializers.IntegerField(required=False, allow_null=True)
    first_year_total = serializers.IntegerField(required=False, allow_null=True)
    university_degree = serializers.CharField(
        max_length=120, required=False, allow_blank=True
    )
    university_semester = serializers.IntegerField(required=False, allow_null=True)
    cgpa = serializers.DecimalField(
        max_digits=4, decimal_places=2, required=False, allow_null=True
    )
    interests = serializers.CharField()
    goal = serializers.CharField()
    hobbies = serializers.CharField()

    def validate_email(self, value):
        email = value.lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Email already registered.")
        return email

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_phone(self, value):
        phone = value.strip()
        if not phone:
            raise serializers.ValidationError("Required.")
        return phone

    def to_internal_value(self, data):
        data = data.copy() if hasattr(data, "copy") else dict(data)
        # Swagger often sends unused defaults; treat them as empty.
        for key in (
            "college_year",
            "college_group",
            "university_degree",
            "cgpa",
        ):
            if data.get(key) in ("", "string"):
                data[key] = "" if key != "cgpa" else None
        for key in (
            "matric_obtained",
            "matric_total",
            "first_year_obtained",
            "first_year_total",
            "university_semester",
            "cgpa",
        ):
            if data.get(key) in ("", "string"):
                data[key] = None
        if data.get("education_level") == EducationLevel.COLLEGE:
            data["university_degree"] = ""
            data["university_semester"] = None
            data["cgpa"] = None
            if data.get("college_year") == CollegeYear.FIRST:
                data["first_year_obtained"] = None
                data["first_year_total"] = None
            elif data.get("college_year") == CollegeYear.SECOND:
                data["matric_obtained"] = None
                data["matric_total"] = None
        elif data.get("education_level") == EducationLevel.UNIVERSITY:
            data["college_year"] = ""
            data["college_group"] = ""
            data["matric_obtained"] = None
            data["matric_total"] = None
            data["first_year_obtained"] = None
            data["first_year_total"] = None
        return super().to_internal_value(data)

    def validate(self, attrs):
        return validate_education_payload(attrs)

    def create(self, validated_data):
        password = validated_data.pop("password")
        profile_data = {key: validated_data.pop(key) for key in PROFILE_FIELDS}
        user = User.objects.create_user(password=password, **validated_data)
        StudentProfile.objects.create(
            user=user,
            onboarding_complete=True,
            **profile_data,
        )
        return user


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = PROFILE_FIELDS + ("onboarding_complete",)
        read_only_fields = ("onboarding_complete",)

    def validate(self, attrs):
        return validate_education_payload(attrs, instance=self.instance)

    def update(self, instance, validated_data):
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.onboarding_complete = True
        instance.save()
        return instance


class MeSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "name",
            "email",
            "phone",
            "date_of_birth",
            "student_profile",
            "created_at",
        )
        read_only_fields = fields
