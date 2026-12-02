from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from openpyxl import load_workbook

from scholarships.models import Scholarship

DEFAULT_PATH = Path(r"D:\Downloads\scholarships.xlsx")

FIELD_MAP = [
    "source",
    "title",
    "category",
    "scholarship_url",
    "deadline",
    "deadline_status",
    "degree_level",
    "available_seats",
    "funding_amounts",
    "nationality",
    "age_limit",
    "apply_portal",
    "introduction",
    "eligibility",
    "how_to_apply",
    "selection_criteria",
    "financial_support",
    "study_plan",
    "terms_conditions",
    "required_documents",
    "faqs",
    "other_pages",
]


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value
    return str(value).strip()


def _parse_dt(value):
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
    help = "Import scholarships from Excel (idempotent upsert on scholarship_url)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default=str(DEFAULT_PATH),
            help="Path to scholarships.xlsx",
        )
        parser.add_argument(
            "--sheet",
            type=str,
            default="Scholarships",
            help="Sheet name (Scholarships or Open Scholarships)",
        )

    def handle(self, *args, **options):
        path = Path(options["file"])
        sheet_name = options["sheet"]
        if not path.exists():
            raise CommandError(f"File not found: {path}")

        wb = load_workbook(path, read_only=True, data_only=True)
        if sheet_name not in wb.sheetnames:
            raise CommandError(f"Sheet '{sheet_name}' not found")
        ws = wb[sheet_name]
        rows = ws.iter_rows(values_only=True)
        header = [str(c).strip() if c is not None else "" for c in next(rows)]

        missing = [f for f in FIELD_MAP if f not in header]
        if missing:
            raise CommandError(f"Missing columns: {', '.join(missing)}")

        index = {name: header.index(name) for name in FIELD_MAP}
        has_processed = "processed_at" in header
        processed_idx = header.index("processed_at") if has_processed else None

        created = updated = skipped = 0

        for row in rows:
            if not row or all(c is None or str(c).strip() == "" for c in row):
                skipped += 1
                continue

            data = {}
            for field in FIELD_MAP:
                raw = row[index[field]] if index[field] < len(row) else None
                val = _cell(raw)
                if isinstance(val, datetime):
                    val = val.isoformat()
                data[field] = val

            title = data.get("title") or ""
            if not title:
                skipped += 1
                continue

            url = data.get("scholarship_url") or None
            if url == "":
                url = None
            data["scholarship_url"] = url

            for url_field, max_len in (
                ("scholarship_url", 1000),
                ("apply_portal", 1000),
            ):
                val = data.get(url_field) or ""
                if val and len(val) > max_len:
                    data[url_field] = val[:max_len]

            if has_processed and processed_idx is not None:
                data["processed_at"] = _parse_dt(
                    row[processed_idx] if processed_idx < len(row) else None
                )
            else:
                data["processed_at"] = None

            obj = None
            if url:
                obj = Scholarship.objects.filter(scholarship_url=url).first()
            if obj is None:
                obj = Scholarship.objects.filter(title__iexact=title).first()

            if obj is None:
                Scholarship.objects.create(**data)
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
