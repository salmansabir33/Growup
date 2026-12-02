from django.db import models


class Scholarship(models.Model):
    source = models.CharField(max_length=100, blank=True, db_index=True)
    title = models.CharField(max_length=500, db_index=True)
    category = models.CharField(max_length=100, blank=True, db_index=True)
    scholarship_url = models.URLField(max_length=1000, blank=True, unique=True, null=True)
    deadline = models.CharField(max_length=100, blank=True)
    deadline_status = models.CharField(max_length=50, blank=True, db_index=True)
    degree_level = models.CharField(max_length=100, blank=True, db_index=True)
    available_seats = models.CharField(max_length=100, blank=True)
    funding_amounts = models.TextField(blank=True)
    nationality = models.CharField(max_length=255, blank=True)
    age_limit = models.CharField(max_length=100, blank=True)
    apply_portal = models.URLField(max_length=1000, blank=True)
    introduction = models.TextField(blank=True)
    eligibility = models.TextField(blank=True)
    how_to_apply = models.TextField(blank=True)
    selection_criteria = models.TextField(blank=True)
    financial_support = models.TextField(blank=True)
    study_plan = models.TextField(blank=True)
    terms_conditions = models.TextField(blank=True)
    required_documents = models.TextField(blank=True)
    faqs = models.TextField(blank=True)
    other_pages = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "scholarships"
        ordering = ["id"]

    def __str__(self):
        return self.title
