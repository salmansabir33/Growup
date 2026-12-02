from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from openpyxl import load_workbook

from institutions.models import University

DEFAULT_PATH = Path(r"D:\Downloads\hec_universities_20260517_202520.xlsx")

FIELD_MAP = [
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
    "status",
    "scraped_at",
]


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    return text


def _parse_scraped_at(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        if timezone.is_naive(value):
            return timezone.make_aware(value, timezone.get_current_timezone())
        return value
    parsed = parse_datetime(str(value).strip())
    if parsed is None:
        return None
    if timezone.is_naive(parsed):
        return timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


class Command(BaseCommand):
    help = "Import HEC universities from the newer Excel file (idempotent upsert)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default=str(DEFAULT_PATH),
            help="Path to hec_universities xlsx",
        )

    def handle(self, *args, **options):
        path = Path(options["file"])
        if not path.exists():
            raise CommandError(f"File not found: {path}")

        wb = load_workbook(path, read_only=True, data_only=True)
        if "Universities" not in wb.sheetnames:
            raise CommandError("Sheet 'Universities' not found")
        ws = wb["Universities"]
        rows = ws.iter_rows(values_only=True)
        header = [str(c).strip() if c is not None else "" for c in next(rows)]

        missing = [f for f in FIELD_MAP if f not in header]
        if missing:
            raise CommandError(f"Missing columns: {', '.join(missing)}")

        index = {name: header.index(name) for name in FIELD_MAP}
        created = updated = skipped = 0

        for row in rows:
            if not row or all(c is None or str(c).strip() == "" for c in row):
                skipped += 1
                continue

            data = {}
            for field in FIELD_MAP:
                raw = row[index[field]] if index[field] < len(row) else None
                if field == "scraped_at":
                    data[field] = _parse_scraped_at(raw)
                else:
                    data[field] = _cell(raw)
                    if isinstance(data[field], datetime):
                        data[field] = data[field].isoformat()

            name = data.get("name") or ""
            if not name:
                skipped += 1
                continue

            hec_url = data.get("hec_detail_url") or None
            if hec_url == "":
                hec_url = None
            data["hec_detail_url"] = hec_url

            # Truncate URL fields that may exceed limits after strip
            for url_field, max_len in (
                ("website", 500),
                ("google_map_url", 1000),
                ("hec_detail_url", 500),
            ):
                val = data.get(url_field) or ""
                if val and len(val) > max_len:
                    data[url_field] = val[:max_len]

            lookup = None
            obj = None
            if hec_url:
                obj = University.objects.filter(hec_detail_url=hec_url).first()
            if obj is None:
                obj = University.objects.filter(
                    name__iexact=name,
                    city__iexact=data.get("city") or "",
                ).first()

            if obj is None:
                University.objects.create(**data)
                created += 1
            else:
                for key, value in data.items():
                    setattr(obj, key, value)
                obj.save()
                updated += 1

        wb.close()
        self.stdout.write(
            self.style.SUCCESS(
                f"Import done. created={created} updated={updated} skipped={skipped}"
            )
        )
