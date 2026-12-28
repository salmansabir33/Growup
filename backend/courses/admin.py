from django.contrib import admin

from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "teacher", "is_paid", "price", "created_at")
    list_filter = ("is_paid",)
    search_fields = ("title", "teacher__email", "teacher__name")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "course", "amount_paid", "created_at")
    search_fields = ("student__email", "course__title")
