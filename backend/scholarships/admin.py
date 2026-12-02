from django.contrib import admin

from .models import Scholarship


@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "degree_level",
        "deadline_status",
        "deadline",
        "source",
    )
    list_filter = ("deadline_status", "degree_level", "category", "source")
    search_fields = ("title", "category", "degree_level", "nationality")
    readonly_fields = ("processed_at", "created_at", "updated_at")
