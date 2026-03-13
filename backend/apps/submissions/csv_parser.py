"""CSV parser: parse uploaded CSV files into staging rows."""
import csv
import io

from .csv_templates import TEMPLATES
from .models import StagingMLEnforcement, StagingSTRStatistics, StagingAssetRecovery

STAGING_MODELS = {
    "ml_enforcement": StagingMLEnforcement,
    "str_statistics": StagingSTRStatistics,
    "asset_recovery": StagingAssetRecovery,
}

# Fields that should be parsed as integers
INT_FIELDS = {
    "investigations_opened", "investigations_closed",
    "prosecutions_initiated", "prosecutions_completed",
    "convictions", "acquittals", "cases_pending", "sanctions_applied",
    "strs_received", "strs_analyzed", "strs_disseminated_lea",
    "strs_disseminated_fiu", "intelligence_reports_produced",
    "feedback_to_reporters",
    "assets_frozen_count", "assets_seized_count",
    "assets_confiscated_count", "assets_returned_count",
}

# Fields that should be parsed as decimals
DECIMAL_FIELDS = {
    "total_fines_ngn", "average_analysis_days",
    "assets_frozen_value_ngn", "assets_seized_value_ngn",
    "assets_confiscated_value_ngn", "assets_returned_value_ngn",
}


def parse_csv(file_obj, submission):
    """
    Parse a CSV file and create staging rows for the submission.
    Returns (rows_created, errors).
    """
    fact_type = submission.fact_type
    template = TEMPLATES.get(fact_type)
    if not template:
        return 0, [{"row": 0, "message": f"Unknown fact type: {fact_type}"}]

    expected_headers = template["headers"]
    model = STAGING_MODELS[fact_type]
    errors = []
    rows_created = 0

    # Read and decode file, handling BOM
    try:
        content = file_obj.read()
        if isinstance(content, bytes):
            # Handle UTF-8 BOM
            if content.startswith(b"\xef\xbb\xbf"):
                content = content[3:]
            content = content.decode("utf-8")
    except UnicodeDecodeError:
        return 0, [{"row": 0, "message": "File encoding error. Please use UTF-8."}]

    # Strip comment lines (starting with #) and blank lines
    lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)

    if not lines:
        return 0, [{"row": 0, "message": "CSV file is empty or contains only comments"}]

    reader = csv.DictReader(io.StringIO("\n".join(lines)))

    # Validate headers
    actual_headers = [h.strip().lower() for h in (reader.fieldnames or [])]
    missing = set(expected_headers) - set(actual_headers)
    if missing:
        return 0, [{"row": 0, "message": f"Missing columns: {', '.join(sorted(missing))}"}]

    # Delete existing staging rows for this submission
    model.objects.filter(submission=submission).delete()

    # Get current max row_number
    row_num = 0

    for i, csv_row in enumerate(reader, start=1):
        row_num = i
        row_data = {"submission": submission, "row_number": row_num}
        row_errors = []

        for header in expected_headers:
            raw_value = csv_row.get(header, "").strip()

            if header in INT_FIELDS:
                try:
                    row_data[header] = int(raw_value) if raw_value else 0
                except ValueError:
                    row_errors.append(f"Row {i}: '{header}' must be an integer, got '{raw_value}'")
                    row_data[header] = 0
            elif header in DECIMAL_FIELDS:
                try:
                    row_data[header] = float(raw_value) if raw_value else 0
                except ValueError:
                    row_errors.append(f"Row {i}: '{header}' must be a number, got '{raw_value}'")
                    row_data[header] = 0
            else:
                row_data[header] = raw_value

        if row_errors:
            errors.extend([{"row": i, "message": e} for e in row_errors])

        try:
            model.objects.create(**row_data)
            rows_created += 1
        except Exception as e:
            errors.append({"row": i, "message": f"Row {i}: Failed to save - {str(e)}"})

    # Update submission row count
    submission.row_count = rows_created
    submission.save(update_fields=["row_count"])

    return rows_created, errors
