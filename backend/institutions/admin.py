from django.contrib import admin

from .models import University, UniversityAccess


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "province",
        "city",
        "sector",
        "discipline",
        "recognized",
        "bachelors_admission_closing_date",
        "masters_admission_closing_date",
        "phd_admission_closing_date",
    )
    list_filter = ("province", "sector", "discipline", "recognized")
    search_fields = ("name", "city", "province", "website")
    readonly_fields = ("scraped_at", "created_at", "updated_at")
    fieldsets = (
        (
            None,
            {
                "fields": (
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
                    "status",
                )
            },
        ),
        (
            "Enrollment and faculty",
            {
                "fields": (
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
                )
            },
        ),
        (
            "Admission closing dates",
            {
                "fields": (
                    "bachelors_admission_closing_date",
                    "masters_admission_closing_date",
                    "phd_admission_closing_date",
                )
            },
        ),
        (
            "Record",
            {"fields": ("scraped_at", "created_at", "updated_at")},
        ),
    )


@admin.register(UniversityAccess)
class UniversityAccessAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "created_at")
    search_fields = ("user__email", "university__name")
    autocomplete_fields = ("user", "university")
