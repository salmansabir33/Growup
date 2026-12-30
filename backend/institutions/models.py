from django.conf import settings
from django.db import models


class University(models.Model):
    name = models.CharField(max_length=255, db_index=True)
    province = models.CharField(max_length=100, blank=True, db_index=True)
    city = models.CharField(max_length=100, blank=True, db_index=True)
    sector = models.CharField(max_length=50, blank=True, db_index=True)
    discipline = models.CharField(max_length=100, blank=True, db_index=True)
    chartered_by = models.CharField(max_length=255, blank=True)
    university_category = models.CharField(max_length=100, blank=True)
    campuses = models.TextField(blank=True)
    website = models.URLField(max_length=500, blank=True)
    address = models.TextField(blank=True)
    phone_numbers = models.CharField(max_length=255, blank=True)
    departments = models.TextField(blank=True)
    established_since = models.CharField(max_length=100, blank=True)
    recognized = models.CharField(max_length=20, blank=True, db_index=True)
    distance_education = models.CharField(max_length=20, blank=True)
    total_enrollment = models.CharField(max_length=50, blank=True)
    bachelors_masters_students = models.CharField(max_length=50, blank=True)
    ms_mphil_students = models.CharField(max_length=50, blank=True)
    phd_students = models.CharField(max_length=50, blank=True)
    fulltime_faculty = models.CharField(max_length=50, blank=True)
    phd_faculty = models.CharField(max_length=50, blank=True)
    student_pass_rate = models.CharField(max_length=50, blank=True)
    gender_ratio = models.CharField(max_length=100, blank=True)
    google_map_url = models.URLField(max_length=1000, blank=True)
    hec_detail_url = models.URLField(max_length=500, blank=True, unique=True, null=True)
    status = models.CharField(max_length=50, blank=True)
    bachelors_admission_closing_date = models.DateField(null=True, blank=True)
    masters_admission_closing_date = models.DateField(null=True, blank=True)
    phd_admission_closing_date = models.DateField(null=True, blank=True)
    scraped_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "universities"
        verbose_name_plural = "universities"
        ordering = ["id"]

    def __str__(self):
        return self.name


class UniversityAccess(models.Model):
    """Admin grants a university account access to edit its catalog form."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="university_access",
    )
    university = models.OneToOneField(
        University,
        on_delete=models.CASCADE,
        related_name="access",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "university_access"
        verbose_name = "university access"
        verbose_name_plural = "university access"

    def __str__(self):
        return f"{self.user.email} → {self.university.name}"

