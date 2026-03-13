"""Management command to seed dimension tables with initial data."""
from django.core.management.base import BaseCommand
from apps.dimensions.models import (
    DimMonth, DimAgency, DimSector, DimPredicateOffence,
    DimMLClassification, DimSanctionType, DimAssetType,
    DimRiskCategory, DimInfractionCategory,
)


class Command(BaseCommand):
    help = "Seed dimension tables with initial reference data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding dimension tables...")
        self._seed_months()
        self._seed_agencies()
        self._seed_sectors()
        self._seed_predicate_offences()
        self._seed_ml_classifications()
        self._seed_sanction_types()
        self._seed_asset_types()
        self._seed_risk_categories()
        self._seed_infraction_categories()
        self.stdout.write(self.style.SUCCESS("Dimension tables seeded successfully."))

    def _seed_months(self):
        months_data = [
            {"code": "2024-01", "name": "January 2024", "year": 2024, "month": 1, "quarter": 1, "sort_order": 1},
            {"code": "2024-02", "name": "February 2024", "year": 2024, "month": 2, "quarter": 1, "sort_order": 2},
            {"code": "2024-03", "name": "March 2024", "year": 2024, "month": 3, "quarter": 1, "sort_order": 3},
            {"code": "2024-04", "name": "April 2024", "year": 2024, "month": 4, "quarter": 2, "sort_order": 4},
            {"code": "2024-05", "name": "May 2024", "year": 2024, "month": 5, "quarter": 2, "sort_order": 5},
            {"code": "2024-06", "name": "June 2024", "year": 2024, "month": 6, "quarter": 2, "sort_order": 6},
            {"code": "2024-07", "name": "July 2024", "year": 2024, "month": 7, "quarter": 3, "sort_order": 7},
            {"code": "2024-08", "name": "August 2024", "year": 2024, "month": 8, "quarter": 3, "sort_order": 8},
            {"code": "2024-09", "name": "September 2024", "year": 2024, "month": 9, "quarter": 3, "sort_order": 9},
            {"code": "2024-10", "name": "October 2024", "year": 2024, "month": 10, "quarter": 4, "sort_order": 10},
            {"code": "2024-11", "name": "November 2024", "year": 2024, "month": 11, "quarter": 4, "sort_order": 11},
            {"code": "2024-12", "name": "December 2024", "year": 2024, "month": 12, "quarter": 4, "sort_order": 12},
            {"code": "2025-01", "name": "January 2025", "year": 2025, "month": 1, "quarter": 1, "sort_order": 13},
            {"code": "2025-02", "name": "February 2025", "year": 2025, "month": 2, "quarter": 1, "sort_order": 14},
            {"code": "2025-03", "name": "March 2025", "year": 2025, "month": 3, "quarter": 1, "sort_order": 15},
            {"code": "2025-04", "name": "April 2025", "year": 2025, "month": 4, "quarter": 2, "sort_order": 16},
            {"code": "2025-05", "name": "May 2025", "year": 2025, "month": 5, "quarter": 2, "sort_order": 17},
            {"code": "2025-06", "name": "June 2025", "year": 2025, "month": 6, "quarter": 2, "sort_order": 18},
            {"code": "2025-07", "name": "July 2025", "year": 2025, "month": 7, "quarter": 3, "sort_order": 19},
            {"code": "2025-08", "name": "August 2025", "year": 2025, "month": 8, "quarter": 3, "sort_order": 20},
            {"code": "2025-09", "name": "September 2025", "year": 2025, "month": 9, "quarter": 3, "sort_order": 21},
            {"code": "2025-10", "name": "October 2025", "year": 2025, "month": 10, "quarter": 4, "sort_order": 22},
            {"code": "2025-11", "name": "November 2025", "year": 2025, "month": 11, "quarter": 4, "sort_order": 23},
            {"code": "2025-12", "name": "December 2025", "year": 2025, "month": 12, "quarter": 4, "sort_order": 24},
        ]
        for data in months_data:
            DimMonth.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(months_data)} months")

    def _seed_agencies(self):
        agencies_data = [
            {"code": "EFCC", "name": "Economic and Financial Crimes Commission", "abbreviation": "EFCC", "agency_type": "LEA", "sort_order": 1},
            {"code": "NFIU", "name": "Nigerian Financial Intelligence Unit", "abbreviation": "NFIU", "agency_type": "FIU", "sort_order": 2},
            {"code": "ICPC", "name": "Independent Corrupt Practices Commission", "abbreviation": "ICPC", "agency_type": "LEA", "sort_order": 3},
            {"code": "CBN", "name": "Central Bank of Nigeria", "abbreviation": "CBN", "agency_type": "REGULATOR", "sort_order": 4},
            {"code": "SEC", "name": "Securities and Exchange Commission", "abbreviation": "SEC", "agency_type": "REGULATOR", "sort_order": 5},
            {"code": "NAICOM", "name": "National Insurance Commission", "abbreviation": "NAICOM", "agency_type": "REGULATOR", "sort_order": 6},
            {"code": "PENCOM", "name": "National Pension Commission", "abbreviation": "PENCOM", "agency_type": "REGULATOR", "sort_order": 7},
            {"code": "NCS", "name": "Nigeria Customs Service", "abbreviation": "NCS", "agency_type": "CUSTOMS", "sort_order": 8},
            {"code": "FMOJ", "name": "Federal Ministry of Justice", "abbreviation": "FMOJ", "agency_type": "MOJ", "sort_order": 9},
            {"code": "SCUML", "name": "Special Control Unit against Money Laundering", "abbreviation": "SCUML", "agency_type": "REGULATOR", "sort_order": 10},
        ]
        for data in agencies_data:
            DimAgency.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(agencies_data)} agencies")

    def _seed_sectors(self):
        sectors_data = [
            {"code": "BANK", "name": "Banking", "description": "Commercial and merchant banks", "sort_order": 1},
            {"code": "INS", "name": "Insurance", "description": "Insurance companies and brokers", "sort_order": 2},
            {"code": "CAP_MKT", "name": "Capital Market", "description": "Stock brokers, investment advisers", "sort_order": 3},
            {"code": "PENSION", "name": "Pension", "description": "Pension fund administrators", "sort_order": 4},
            {"code": "MFB", "name": "Microfinance Banks", "description": "Microfinance banking institutions", "sort_order": 5},
            {"code": "DNFBP_RE", "name": "DNFBPs - Real Estate", "description": "Real estate agents and developers", "sort_order": 6},
            {"code": "DNFBP_LEGAL", "name": "DNFBPs - Legal", "description": "Lawyers and notaries", "sort_order": 7},
            {"code": "DNFBP_ACC", "name": "DNFBPs - Accounting", "description": "Accountants and auditors", "sort_order": 8},
            {"code": "DNFBP_CASINO", "name": "DNFBPs - Casinos", "description": "Casinos and gaming", "sort_order": 9},
            {"code": "DNFBP_DEALER", "name": "DNFBPs - Dealers", "description": "Dealers in precious metals/stones", "sort_order": 10},
            {"code": "FINTECH", "name": "Fintech/PSPs", "description": "Payment service providers and fintechs", "sort_order": 11},
            {"code": "BDC", "name": "Bureau de Change", "description": "Foreign exchange bureaux", "sort_order": 12},
        ]
        for data in sectors_data:
            DimSector.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(sectors_data)} sectors")

    def _seed_predicate_offences(self):
        offences_data = [
            {"code": "CORRUPTION", "name": "Corruption and Bribery", "fatf_category": "Corruption", "sort_order": 1},
            {"code": "FRAUD", "name": "Fraud", "fatf_category": "Fraud", "sort_order": 2},
            {"code": "DRUG", "name": "Drug Trafficking", "fatf_category": "Drug Trafficking", "sort_order": 3},
            {"code": "TERRORISM", "name": "Terrorism Financing", "fatf_category": "Terrorism Financing", "sort_order": 4},
            {"code": "HUMAN_TRAF", "name": "Human Trafficking", "fatf_category": "Human Trafficking", "sort_order": 5},
            {"code": "ROBBERY", "name": "Robbery and Theft", "fatf_category": "Robbery/Theft", "sort_order": 6},
            {"code": "CYBERCRIME", "name": "Cybercrime", "fatf_category": "Cybercrime", "sort_order": 7},
            {"code": "TAX_EVASION", "name": "Tax Evasion", "fatf_category": "Tax Crimes", "sort_order": 8},
            {"code": "ENVIRON", "name": "Environmental Crime", "fatf_category": "Environmental Crime", "sort_order": 9},
            {"code": "PIRACY", "name": "Piracy", "fatf_category": "Piracy", "sort_order": 10},
            {"code": "OTHER_PRED", "name": "Other Predicate Offences", "fatf_category": "Other", "sort_order": 11},
        ]
        for data in offences_data:
            DimPredicateOffence.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(offences_data)} predicate offences")

    def _seed_ml_classifications(self):
        ml_data = [
            {"code": "PLACEMENT", "name": "Placement", "description": "Initial entry of proceeds into financial system", "sort_order": 1},
            {"code": "LAYERING", "name": "Layering", "description": "Distancing funds from criminal origin", "sort_order": 2},
            {"code": "INTEGRATION", "name": "Integration", "description": "Re-entry of laundered funds into economy", "sort_order": 3},
            {"code": "UNCLASSIFIED", "name": "Unclassified", "description": "Stage not determined", "sort_order": 4},
        ]
        for data in ml_data:
            DimMLClassification.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(ml_data)} ML classifications")

    def _seed_sanction_types(self):
        # Existing sanction types (preserved) + new supervisory sanction types
        sanction_data = [
            {"code": "ADMIN_FINE", "name": "Administrative Fine", "description": "Monetary penalty imposed by regulator", "sort_order": 1},
            {"code": "SUSPENSION", "name": "License Suspension", "description": "Temporary suspension of operating license", "sort_order": 2},
            {"code": "REVOCATION", "name": "License Revocation", "description": "Permanent revocation of operating license", "sort_order": 3},
            {"code": "CAUTION", "name": "Caution/Warning", "description": "Formal caution or warning issued", "sort_order": 4},
            {"code": "RESTRICTION", "name": "Restriction Order", "description": "Restriction on specific business activities", "sort_order": 5},
            # New supervisory sanction types
            {"code": "WARNING_LTR", "name": "Warning Letter", "description": "Formal warning letter issued to entity", "sort_order": 6},
            {"code": "REMEDIAL", "name": "Remedial Action", "description": "Directive to take corrective/remedial action", "sort_order": 7},
            {"code": "PEC_FINE", "name": "Pecuniary Fine", "description": "Monetary fine for AML/CFT non-compliance", "sort_order": 8},
            {"code": "DISCIPLINARY", "name": "Disciplinary Action", "description": "Formal disciplinary proceedings", "sort_order": 9},
            {"code": "INJUNCTION", "name": "Injunction", "description": "Court or regulatory injunction", "sort_order": 10},
            {"code": "FOLLOWUP_LTR", "name": "Follow-up Letter", "description": "Follow-up letter on outstanding compliance issues", "sort_order": 11},
            {"code": "LIC_SUSPEND", "name": "License Suspension (Supervisory)", "description": "License suspension by supervisory authority", "sort_order": 12},
            {"code": "LIC_REVOKE", "name": "License Revocation (Supervisory)", "description": "License revocation by supervisory authority", "sort_order": 13},
            {"code": "OTHER_SANC", "name": "Others", "description": "Other sanctions not elsewhere classified", "sort_order": 14},
        ]
        for data in sanction_data:
            DimSanctionType.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(sanction_data)} sanction types")

    def _seed_asset_types(self):
        asset_data = [
            {"code": "CASH_NGN", "name": "Cash (NGN)", "description": "Nigerian Naira cash", "sort_order": 1},
            {"code": "CASH_FX", "name": "Cash (Foreign Currency)", "description": "Foreign currency cash", "sort_order": 2},
            {"code": "REAL_EST", "name": "Real Estate", "description": "Land and buildings", "sort_order": 3},
            {"code": "VEHICLE", "name": "Vehicles", "description": "Cars, boats, aircraft", "sort_order": 4},
            {"code": "BANK_ACCT", "name": "Bank Accounts", "description": "Funds in bank accounts", "sort_order": 5},
            {"code": "SECURITIES", "name": "Securities", "description": "Stocks, bonds, and other securities", "sort_order": 6},
            {"code": "JEWELRY", "name": "Jewelry and Precious Metals", "description": "Gold, silver, diamonds, jewelry", "sort_order": 7},
            {"code": "BUSINESS", "name": "Business Assets", "description": "Business equipment and inventory", "sort_order": 8},
            {"code": "CRYPTO", "name": "Cryptocurrency", "description": "Digital/virtual assets", "sort_order": 9},
            {"code": "OTHER_ASSET", "name": "Other Assets", "description": "Other assets not elsewhere classified", "sort_order": 10},
        ]
        for data in asset_data:
            DimAssetType.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(asset_data)} asset types")

    def _seed_risk_categories(self):
        risk_data = [
            {"code": "LOW", "name": "Low Risk", "risk_level": "LOW", "description": "Entities with low ML/TF risk profile", "sort_order": 1},
            {"code": "MED", "name": "Medium Risk", "risk_level": "MEDIUM", "description": "Entities with medium ML/TF risk profile", "sort_order": 2},
            {"code": "HIGH", "name": "High Risk", "risk_level": "HIGH", "description": "Entities with high ML/TF risk profile", "sort_order": 3},
            {"code": "VHIGH", "name": "Very High Risk", "risk_level": "VERY_HIGH", "description": "Entities with very high ML/TF risk profile", "sort_order": 4},
        ]
        for data in risk_data:
            DimRiskCategory.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(risk_data)} risk categories")

    def _seed_infraction_categories(self):
        infraction_data = [
            {"code": "AML_POLICY", "name": "AML/CFT Policy Deficiencies", "description": "Inadequate or non-existent AML/CFT policies and procedures", "sort_order": 1},
            {"code": "CDD_KYC", "name": "CDD/KYC Failures", "description": "Failure to conduct adequate customer due diligence or know-your-customer checks", "sort_order": 2},
            {"code": "BENEF_OWN", "name": "Beneficial Ownership Failures", "description": "Failure to identify and verify beneficial ownership", "sort_order": 3},
            {"code": "STR_FAIL", "name": "STR Reporting Failures", "description": "Failure to file or late filing of suspicious transaction reports", "sort_order": 4},
            {"code": "TFS_FAIL", "name": "TFS Implementation Failures", "description": "Failure to implement targeted financial sanctions", "sort_order": 5},
            {"code": "PEP_FAIL", "name": "PEP Compliance Failures", "description": "Non-compliance with politically exposed persons requirements", "sort_order": 6},
            {"code": "INT_AUDIT", "name": "Internal Audit Deficiencies", "description": "Inadequate internal audit and compliance function", "sort_order": 7},
            {"code": "TRAINING", "name": "Training Deficiencies", "description": "Inadequate AML/CFT training for staff", "sort_order": 8},
            {"code": "RETURNS", "name": "Returns Non-Compliance", "description": "Failure to submit regulatory returns on time or accurately", "sort_order": 9},
        ]
        for data in infraction_data:
            DimInfractionCategory.objects.get_or_create(code=data["code"], defaults=data)
        self.stdout.write(f"  Seeded {len(infraction_data)} infraction categories")
