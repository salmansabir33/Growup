from datetime import timedelta

from django.db.models import Case, F, IntegerField, Q, Value, When
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from accounts.models import EducationLevel

DEGREE_DATES = {
    "bachelors": "bachelors_admission_closing_date",
    "masters": "masters_admission_closing_date",
    "phd": "phd_admission_closing_date",
}
ADMISSION_STATUSES = ("open", "closing_soon", "closed")
CLOSING_SOON_DAYS = 7

GROUP_SUBJECT = {
    "pre_engineering": "Engineering & Technology",
    "ics": "Engineering & Technology",
    "pre_medical": "Medical",
}
SUBJECT_KEYWORDS = (
    (("medical", "mbbs", "doctor", "nursing", "pharm"), "Medical"),
    (
        ("engineer", "software", "computer", "ics", "technology", "coding"),
        "Engineering & Technology",
    ),
)


def _truthy(value):
    return str(value or "").strip().lower() in ("1", "true", "yes")


def parse_degree(value):
    degree = str(value or "").strip().lower()
    if not degree:
        return ""
    if degree not in DEGREE_DATES:
        raise ValidationError({"degree": "Use bachelors, masters, or phd."})
    return degree


def parse_admission(value):
    status = str(value or "").strip().lower()
    if not status:
        return ""
    if status not in ADMISSION_STATUSES:
        raise ValidationError({"admission": "Use open, closing_soon, or closed."})
    return status


def apply_subject_filter(qs, subject):
    subject = str(subject or "").strip()
    if not subject:
        return qs
    return qs.filter(
        Q(discipline__iexact=subject)
        | Q(discipline__icontains=subject)
        | Q(departments__icontains=subject)
    )


def apply_admission_filter(qs, degree, admission):
    if not admission:
        return qs
    if not degree:
        raise ValidationError({"degree": "Degree is required when admission filter is used."})
    field = DEGREE_DATES[degree]
    today = timezone.localdate()
    soon = today + timedelta(days=CLOSING_SOON_DAYS)
    if admission == "open":
        return qs.filter(**{f"{field}__gte": today})
    if admission == "closing_soon":
        return qs.filter(**{f"{field}__gte": today, f"{field}__lte": soon})
    return qs.filter(**{f"{field}__lt": today})


def order_by_degree_date(qs, degree):
    if not degree:
        return qs
    field = DEGREE_DATES[degree]
    return qs.order_by(F(field).asc(nulls_last=True), "id")


def infer_degree(profile):
    text = f"{profile.goal} {profile.interests} {profile.university_degree}".lower()
    if "phd" in text or "ph.d" in text:
        return "phd"
    if profile.education_level == EducationLevel.UNIVERSITY:
        return "masters"
    return "bachelors"


def infer_subject(profile):
    mapped = GROUP_SUBJECT.get(profile.college_group)
    if mapped:
        return mapped
    text = f"{profile.university_degree} {profile.interests} {profile.goal}".lower()
    for keywords, subject in SUBJECT_KEYWORDS:
        if any(keyword in text for keyword in keywords):
            return subject
    return ""


def recommended_queryset(qs, profile):
    degree = infer_degree(profile)
    subject = infer_subject(profile)
    if subject:
        matched = apply_subject_filter(qs, subject)
        if matched.exists():
            qs = matched
    field = DEGREE_DATES[degree]
    today = timezone.localdate()
    qs = qs.annotate(
        admission_rank=Case(
            When(**{f"{field}__gte": today}, then=Value(0)),
            When(**{f"{field}__isnull": True}, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
    )
    return qs.order_by("admission_rank", F(field).asc(nulls_last=True), "id")


def wants_recommendations(params):
    return _truthy(params.get("recommended"))
