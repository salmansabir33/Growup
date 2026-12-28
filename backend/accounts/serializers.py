from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import (
    CollegeGroup,
    CollegeYear,
    EducationLevel,
    StudentProfile,
    UserRole,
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


def _marks_ok(obtained, total):
    return (
        obtained is not None
        and total is not None
        and total > 0
        and 0 <= obtained <= total
    )


def profile_is_complete(user, profile):
    if not user.phone or not user.date_of_birth:
        return False
    if not (profile.interests and profile.goal and profile.hobbies):
        return False
    if profile.education_level == EducationLevel.COLLEGE:
        if profile.college_year not in CollegeYear.values or profile.college_group not in CollegeGroup.values:
            return False
        if profile.college_year == CollegeYear.FIRST:
            return _marks_ok(profile.matric_obtained, profile.matric_total)
        return _marks_ok(profile.first_year_obtained, profile.first_year_total)
    if profile.education_level == EducationLevel.UNIVERSITY:
        cgpa = profile.cgpa
        return bool(
            profile.university_degree
            and profile.university_semester
            and 1 <= int(profile.university_semester) <= 16
            and cgpa is not None
            and Decimal("0") <= Decimal(cgpa) <= Decimal("4")
        )
    return False


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_email(self, value):
        email = value.lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Email already registered.")
        return email

    def validate_password(self, value):
        validate_password(value)
        return value


class StudentRegisterSerializer(RegisterSerializer):
    def create(self, validated_data):
        user = User.objects.create_user(role=UserRole.STUDENT, **validated_data)
        StudentProfile.objects.create(user=user)
        return user


class TeacherRegisterSerializer(RegisterSerializer):
    def create(self, validated_data):
        return User.objects.create_user(role=UserRole.TEACHER, **validated_data)


class MeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("name", "phone", "date_of_birth")


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = PROFILE_FIELDS + ("onboarding_complete",)
        read_only_fields = ("onboarding_complete",)


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = PROFILE_FIELDS + ("onboarding_complete",)
        read_only_fields = ("onboarding_complete",)

    def validate(self, attrs):
        errors = {}
        level = attrs.get("education_level", getattr(self.instance, "education_level", ""))
        year = attrs.get("college_year", getattr(self.instance, "college_year", ""))

        if "college_year" in attrs and attrs["college_year"] and attrs["college_year"] not in CollegeYear.values:
            errors["college_year"] = "Must be 1st or 2nd."
        if "college_group" in attrs and attrs["college_group"] and attrs["college_group"] not in CollegeGroup.values:
            errors["college_group"] = "Invalid group."
        if "university_semester" in attrs and attrs["university_semester"] is not None:
            if not (1 <= int(attrs["university_semester"]) <= 16):
                errors["university_semester"] = "Must be between 1 and 16."
        if "cgpa" in attrs and attrs["cgpa"] is not None:
            cgpa = Decimal(str(attrs["cgpa"]))
            if cgpa < 0 or cgpa > 4:
                errors["cgpa"] = "Must be between 0.00 and 4.00."

        obtained_key = total_key = None
        if year == CollegeYear.FIRST or ("matric_obtained" in attrs or "matric_total" in attrs):
            obtained_key, total_key = "matric_obtained", "matric_total"
        elif year == CollegeYear.SECOND or ("first_year_obtained" in attrs or "first_year_total" in attrs):
            obtained_key, total_key = "first_year_obtained", "first_year_total"

        if obtained_key and (obtained_key in attrs or total_key in attrs):
            obtained = attrs.get(obtained_key, getattr(self.instance, obtained_key, None))
            total = attrs.get(total_key, getattr(self.instance, total_key, None))
            if obtained is not None and total is not None and not _marks_ok(obtained, total):
                errors[obtained_key] = "Must be between 0 and total, total > 0."

        if level and level not in EducationLevel.values:
            errors["education_level"] = "Must be college or university."

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def update(self, instance, validated_data):
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.onboarding_complete = profile_is_complete(instance.user, instance)
        instance.save()
        return instance


class MeSerializer(serializers.ModelSerializer):
    student_profile = serializers.SerializerMethodField()
    profile_complete = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "name",
            "email",
            "role",
            "phone",
            "date_of_birth",
            "profile_complete",
            "student_profile",
            "created_at",
        )
        read_only_fields = fields

    def get_student_profile(self, obj):
        if obj.role != UserRole.STUDENT:
            return None
        profile = getattr(obj, "student_profile", None)
        return StudentProfileSerializer(profile).data if profile else None

    def get_profile_complete(self, obj):
        if obj.role != UserRole.STUDENT:
            return True
        profile = getattr(obj, "student_profile", None)
        return bool(profile and profile.onboarding_complete)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.role != UserRole.STUDENT:
            data.pop("student_profile", None)
        return data
