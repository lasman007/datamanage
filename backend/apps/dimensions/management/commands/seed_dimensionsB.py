import calendar
from datetime import date

from django.core.management.base import BaseCommand

from apps.dimensions.models import (
    DimAgency,
    DimAssetType,
    DimMLClassification,
    DimMonth,
    DimPredicateOffence,
    DimRiskCategory,
    DimSanctionType,
    DimSector,
)


class Command(BaseCommand):
    help = "Seed dimension tables with initial reference data for the AML/CFT Statistical Data Portal."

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

        self.stdout.write(self.style.SUCCESS("Dimension seeding complete."))

    def _seed_months(self):
        created_count = 0
        sort_order = 0
        for year in range(2023, 2026):
            for month in range(1, 13):
                sort_order += 1
                quarter = (month - 1) // 3 + 1
                code = f"{year}-{month:02d}"
                month_name = calendar.month_name[month]
                name = f"{month_name} {year}"

                # Set submission deadline to the 15th of the following month
                if month == 12:
                    deadline = date(year + 1, 1, 15)
                else:
                    deadline = date(year, month + 1, 15)

                _, created = DimMonth.objects.get_or_create(
                    code=code,
                    defaults={
                        "name": name,
                        "year": year,
                        "month": month,
                        "quarter": quarter,
                        "is_locked": False,
                        "submission_deadline": deadline,
                        "sort_order": sort_order,
                    },
                )
                if created:
                    created_count += 1

        self.stdout.write(f"  DimMonth: {created_count} created (36 total)")

    def _seed_agencies(self):
        agencies = [
            {
                "code": "EFCC",
                "name": "Economic and Financial Crimes Commission",
                "abbreviation": "EFCC",
                "agency_type": "LEA",
                "parent_ministry": "Ministry of Justice",
                "contact_email": "",
            },
            {
                "code": "NFIU",
                "name": "Nigerian Financial Intelligence Unit",
                "abbreviation": "NFIU",
                "agency_type": "FIU",
                "parent_ministry": "",
                "contact_email": "",
            },
            {
                "code": "NDLEA",
                "name": "National Drug Law Enforcement Agency",
                "abbreviation": "NDLEA",
                "agency_type": "LEA",
                "parent_ministry": "Ministry of Justice",
                "contact_email": "",
            },
            {
                "code": "CBN",
                "name": "Central Bank of Nigeria",
                "abbreviation": "CBN",
                "agency_type": "REGULATOR",
                "parent_ministry": "Ministry of Finance",
                "contact_email": "",
            },
            {
                "code": "SEC",
                "name": "Securities and Exchange Commission",
                "abbreviation": "SEC",
                "agency_type": "REGULATOR",
                "parent_ministry": "Ministry of Finance",
                "contact_email": "",
            },
            {
                "code": "NAICOM",
                "name": "National Insurance Commission",
                "abbreviation": "NAICOM",
                "agency_type": "REGULATOR",
                "parent_ministry": "Ministry of Finance",
                "contact_email": "",
            },
            {
                "code": "NCS",
                "name": "Nigeria Customs Service",
                "abbreviation": "NCS",
                "agency_type": "CUSTOMS",
                "parent_ministry": "Ministry of Finance",
                "contact_email": "",
            },
            {
                "code": "MOJ",
                "name": "Federal Ministry of Justice",
                "abbreviation": "MOJ",
                "agency_type": "MOJ",
                "parent_ministry": "",
                "contact_email": "",
            },
        ]

        created_count = 0
        for i, agency_data in enumerate(agencies, start=1):
            code = agency_data.pop("code")
            agency_data["sort_order"] = i
            _, created = DimAgency.objects.get_or_create(
                code=code, defaults={"name": agency_data.pop("name"), **agency_data}
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimAgency: {created_count} created (8 total)")

    def _seed_sectors(self):
        sectors = [
            ("BANK", "Banking"),
            ("INS", "Insurance"),
            ("SEC", "Securities/Capital Markets"),
            ("PEN", "Pension"),
            ("DNFBP-RE", "DNFBPs - Real Estate"),
            ("DNFBP-LEG", "DNFBPs - Legal Practitioners"),
            ("DNFBP-ACC", "DNFBPs - Accountants"),
            ("DNFBP-DPM", "DNFBPs - Dealers in Precious Metals"),
            ("MTR", "Money Transfer/Remittance"),
            ("FINTECH", "Fintech/Mobile Money"),
        ]

        created_count = 0
        for i, (code, name) in enumerate(sectors, start=1):
            _, created = DimSector.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": "",
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimSector: {created_count} created (10 total)")

    def _seed_predicate_offences(self):
        offences = [
            ("FRAUD", "Fraud", "Fraud and financial crime"),
            ("DRUG", "Drug Trafficking", "Illicit drug trafficking and distribution"),
            ("CORRUPT", "Corruption/Bribery", "Corruption, bribery, and embezzlement"),
            ("TAX", "Tax Evasion", "Tax crimes and evasion"),
            ("TF", "Terrorism Financing", "Financing of terrorism"),
            ("HUMAN-TRF", "Human Trafficking", "Trafficking in human beings and migrant smuggling"),
            ("ARMS", "Arms Trafficking", "Illicit arms trafficking"),
            ("CYBER", "Cybercrime", "Computer-related crime and cybercrime"),
            ("ENVIRON", "Environmental Crime", "Environmental crimes"),
            ("ORG-CRIME", "Organized Crime", "Participation in organized criminal groups and racketeering"),
        ]

        created_count = 0
        for i, (code, name, description) in enumerate(offences, start=1):
            _, created = DimPredicateOffence.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "fatf_category": "",
                    "description": description,
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimPredicateOffence: {created_count} created (10 total)")

    def _seed_ml_classifications(self):
        classifications = [
            ("PLACEMENT", "Placement", "Initial entry of illicit funds into the financial system"),
            ("LAYERING", "Layering", "Separation of illicit funds from their source through layers of transactions"),
            ("INTEGRATION", "Integration", "Re-entry of laundered funds into the legitimate economy"),
            ("UNKNOWN", "Unknown/Unclassified", "Classification not determined or not applicable"),
        ]

        created_count = 0
        for i, (code, name, description) in enumerate(classifications, start=1):
            _, created = DimMLClassification.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": description,
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimMLClassification: {created_count} created (4 total)")

    def _seed_sanction_types(self):
        sanctions = [
            ("FINE", "Fine/Penalty", "Monetary fine or financial penalty"),
            ("LIC-REVOKE", "License Revocation", "Permanent revocation of operating license"),
            ("LIC-SUSPEND", "License Suspension", "Temporary suspension of operating license"),
            ("WARNING", "Warning Letter", "Formal written warning"),
            ("CEASE-DESIST", "Cease and Desist", "Order to cease specific activities"),
            ("CRIM-REF", "Criminal Referral", "Referral for criminal prosecution"),
        ]

        created_count = 0
        for i, (code, name, description) in enumerate(sanctions, start=1):
            _, created = DimSanctionType.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": description,
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimSanctionType: {created_count} created (6 total)")

    def _seed_asset_types(self):
        assets = [
            ("CASH", "Cash/Currency", "Physical cash and currency"),
            ("BANK-ACCT", "Bank Accounts", "Bank accounts and deposits"),
            ("REAL-EST", "Real Estate/Property", "Real estate and immovable property"),
            ("VEHICLES", "Motor Vehicles", "Cars, trucks, and other motor vehicles"),
            ("SECURITIES", "Securities/Shares", "Stocks, bonds, and other financial instruments"),
            ("JEWELRY", "Jewelry/Precious Metals", "Jewelry, gold, and precious metals/stones"),
            ("CRYPTO", "Cryptocurrency", "Virtual assets and cryptocurrency"),
            ("BUSINESS", "Business/Company", "Business entities and company shares"),
            ("OTHER", "Other Assets", "Other assets not classified elsewhere"),
        ]

        created_count = 0
        for i, (code, name, description) in enumerate(assets, start=1):
            _, created = DimAssetType.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": description,
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimAssetType: {created_count} created (9 total)")

    def _seed_risk_categories(self):
        categories = [
            ("LOW", "Low", "LOW", "Low risk - standard due diligence applies"),
            ("MEDIUM", "Medium", "MEDIUM", "Medium risk - enhanced monitoring recommended"),
            ("HIGH", "High", "HIGH", "High risk - enhanced due diligence required"),
            ("VERY-HIGH", "Very High", "VERY_HIGH", "Very high risk - most stringent measures required"),
        ]

        created_count = 0
        for i, (code, name, risk_level, description) in enumerate(categories, start=1):
            _, created = DimRiskCategory.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "risk_level": risk_level,
                    "description": description,
                    "sort_order": i,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(f"  DimRiskCategory: {created_count} created (4 total)")
