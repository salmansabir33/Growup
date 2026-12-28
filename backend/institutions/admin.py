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
    )
    list_filter = ("province", "sector", "discipline", "recognized")
    search_fields = ("name", "city", "province", "website")
    readonly_fields = ("scraped_at", "created_at", "updated_at")


@admin.register(UniversityAccess)
class UniversityAccessAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "created_at")
    search_fields = ("user__email", "university__name")
    autocomplete_fields = ("user", "university")

