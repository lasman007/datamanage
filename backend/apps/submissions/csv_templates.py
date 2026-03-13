"""CSV template generation for each fact type."""
import csv
import io


TEMPLATES = {
    "ml_enforcement": {
        "filename": "ml_enforcement_template.csv",
        "headers": [
            "sector_code",
            "predicate_offence_code",
            "ml_classification_code",
            "investigations_opened",
            "investigations_closed",
            "prosecutions_initiated",
            "prosecutions_completed",
            "convictions",
            "acquittals",
            "cases_pending",
            "sanctions_applied",
            "total_fines_ngn",
        ],
        "instructions": [
            "# ML Enforcement Data Template",
            "# Fill one row per sector + predicate offence + ML classification combination",
            "# sector_code: Use codes from Sectors dimension (e.g., BANK, INS, SEC)",
            "# predicate_offence_code: Use codes from Predicate Offences (e.g., FRAUD, DRUG)",
            "# ml_classification_code: Use codes from ML Classifications (e.g., PLACEMENT, LAYERING)",
            "# All numeric fields must be non-negative integers (except total_fines_ngn which is decimal)",
        ],
    },
    "str_statistics": {
        "filename": "str_statistics_template.csv",
        "headers": [
            "sector_code",
            "risk_category_code",
            "strs_received",
            "strs_analyzed",
            "strs_disseminated_lea",
            "strs_disseminated_fiu",
            "intelligence_reports_produced",
            "feedback_to_reporters",
            "average_analysis_days",
        ],
        "instructions": [
            "# STR Statistics Data Template",
            "# Fill one row per sector + risk category combination",
            "# sector_code: Use codes from Sectors dimension",
            "# risk_category_code: Use codes from Risk Categories (e.g., LOW, MED, HIGH, VHIGH)",
            "# All numeric fields must be non-negative",
        ],
    },
    "asset_recovery": {
        "filename": "asset_recovery_template.csv",
        "headers": [
            "predicate_offence_code",
            "asset_type_code",
            "assets_frozen_count",
            "assets_frozen_value_ngn",
            "assets_seized_count",
            "assets_seized_value_ngn",
            "assets_confiscated_count",
            "assets_confiscated_value_ngn",
            "assets_returned_count",
            "assets_returned_value_ngn",
        ],
        "instructions": [
            "# Asset Recovery Data Template",
            "# Fill one row per predicate offence + asset type combination",
            "# predicate_offence_code: Use codes from Predicate Offences",
            "# asset_type_code: Use codes from Asset Types (e.g., CASH, REAL_EST, VEHICLE)",
            "# Count fields are integers, value fields are decimal (NGN)",
        ],
    },
}


def generate_template(fact_type):
    """Generate a CSV template file for the given fact type."""
    template = TEMPLATES.get(fact_type)
    if not template:
        raise ValueError(f"Unknown fact type: {fact_type}")

    output = io.StringIO()
    # Write instructions as comments
    for line in template["instructions"]:
        output.write(line + "\n")
    output.write("\n")

    writer = csv.writer(output)
    writer.writerow(template["headers"])
    # Write an example row
    writer.writerow(["" for _ in template["headers"]])

    return output.getvalue(), template["filename"]
