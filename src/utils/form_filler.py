"""
Application Form Prefiller
Generates pre-filled application forms in Markdown format using
the citizen's profile data collected during the conversation.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from src.utils.logger import setup_logger

logger = setup_logger("FormFiller")


# ── Scheme Form Templates ──

FORM_TEMPLATES = {
    "pm-kisan": {
        "title": "PM-KISAN Samman Nidhi - Application Form",
        "portal": "https://pmkisan.gov.in/RegistrationForm.aspx",
        "fields": [
            {"id": "name", "label": "Full Name (as per Aadhaar)", "source": "name", "required": True},
            {"id": "age", "label": "Age", "source": "age", "required": True},
            {"id": "aadhaar", "label": "Aadhaar Number", "source": "aadhaar_number", "required": True},
            {"id": "mobile", "label": "Mobile Number", "source": "mobile", "required": True},
            {"id": "state", "label": "State", "source": "location", "required": True},
            {"id": "district", "label": "District", "source": "district", "required": True},
            {"id": "village", "label": "Village/Town", "source": "village", "required": True},
            {"id": "bank_account", "label": "Bank Account Number", "source": "bank_account", "required": True},
            {"id": "ifsc", "label": "Bank IFSC Code", "source": "ifsc_code", "required": True},
            {"id": "land_area", "label": "Land Area (in hectares)", "source": "land_area", "required": True},
            {"id": "category", "label": "Social Category (SC/ST/OBC/General)", "source": "category", "required": False},
        ],
        "documents_required": [
            "Aadhaar Card",
            "Land Ownership Documents (Khata/Patta)",
            "Bank Passbook (first page)",
            "Self-declaration of no income tax filing",
        ],
    },
    "ayushman-bharat": {
        "title": "Ayushman Bharat (PM-JAY) - Registration Form",
        "portal": "https://pmjay.gov.in/",
        "fields": [
            {"id": "name", "label": "Full Name", "source": "name", "required": True},
            {"id": "age", "label": "Age", "source": "age", "required": True},
            {"id": "gender", "label": "Gender", "source": "gender", "required": True},
            {"id": "aadhaar", "label": "Aadhaar Number", "source": "aadhaar_number", "required": True},
            {"id": "mobile", "label": "Mobile Number", "source": "mobile", "required": True},
            {"id": "ration_card", "label": "Ration Card Number", "source": "ration_card_number", "required": False},
            {"id": "state", "label": "State", "source": "location", "required": True},
            {"id": "district", "label": "District", "source": "district", "required": True},
            {"id": "family_size", "label": "Number of Family Members", "source": "family_size", "required": True},
            {"id": "annual_income", "label": "Annual Family Income (Rs.)", "source": "income", "required": True},
            {"id": "category", "label": "Social Category", "source": "category", "required": False},
        ],
        "documents_required": [
            "Aadhaar Card (all family members)",
            "Ration Card",
            "Income Certificate",
            "Passport-size photograph",
        ],
    },
    "pm-svanidhi": {
        "title": "PM-SVANidhi - Street Vendor Loan Application",
        "portal": "https://pmsvanidhi.mohua.gov.in/",
        "fields": [
            {"id": "name", "label": "Full Name", "source": "name", "required": True},
            {"id": "age", "label": "Age", "source": "age", "required": True},
            {"id": "aadhaar", "label": "Aadhaar Number", "source": "aadhaar_number", "required": True},
            {"id": "mobile", "label": "Mobile Number", "source": "mobile", "required": True},
            {"id": "vending_certificate", "label": "Certificate of Vending (CoV) Number", "source": "cov_number", "required": True},
            {"id": "vending_location", "label": "Vending Location", "source": "vending_location", "required": True},
            {"id": "state", "label": "State", "source": "location", "required": True},
            {"id": "bank_account", "label": "Bank Account Number", "source": "bank_account", "required": True},
            {"id": "loan_amount", "label": "Loan Amount Requested (up to Rs.10,000)", "source": "loan_amount", "required": True},
        ],
        "documents_required": [
            "Certificate of Vending (CoV) or Letter of Recommendation (LoR)",
            "Aadhaar Card",
            "Bank Account Passbook",
            "Passport-size photograph",
        ],
    },
}


class FormFiller:
    """
    Generates pre-filled Markdown application forms from citizen profile data.
    """

    def generate_form(
        self,
        scheme_name: str,
        profile_data: Dict[str, Any],
        document_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a pre-filled form for a given scheme.

        Returns:
            {
                "success": bool,
                "scheme": str,
                "markdown_form": str,       # Rendered Markdown form
                "filled_count": int,        # Number of fields auto-filled
                "missing_fields": list,     # Fields that still need manual input
                "documents_required": list, # Documents to gather
                "portal_url": str           # Where to submit
            }
        """
        # Find matching template
        template = None
        scheme_lower = scheme_name.lower()
        for key, tmpl in FORM_TEMPLATES.items():
            if key in scheme_lower or scheme_lower in key:
                template = tmpl
                break

        if not template:
            return self._generate_generic_form(scheme_name, profile_data)

        # Merge profile + document data
        all_data = {**(profile_data or {}), **(document_data or {})}

        # Build form
        filled_count = 0
        missing_fields = []
        form_lines = []

        form_lines.append(f"# {template['title']}")
        form_lines.append(f"\n**Portal:** [{template['portal']}]({template['portal']})")
        form_lines.append(f"**Generated:** {datetime.now().strftime('%d %B %Y, %I:%M %p')}")
        form_lines.append("\n---\n")
        form_lines.append("## Applicant Details\n")
        form_lines.append("| Field | Value | Status |")
        form_lines.append("|-------|-------|--------|")

        for field in template["fields"]:
            value = all_data.get(field["source"])
            if value:
                status = "Pre-filled"
                filled_count += 1
            elif field["required"]:
                value = "___________"
                status = "REQUIRED - Please fill"
                missing_fields.append(field["label"])
            else:
                value = "___________"
                status = "Optional"

            form_lines.append(f"| {field['label']} | {value} | {status} |")

        form_lines.append("\n---\n")

        # Documents checklist
        form_lines.append("## Required Documents\n")
        for doc in template["documents_required"]:
            form_lines.append(f"- [ ] {doc}")

        form_lines.append("\n---\n")

        # Instructions
        form_lines.append("## Submission Instructions\n")
        form_lines.append(f"1. Visit the portal: [{template['portal']}]({template['portal']})")
        form_lines.append("2. Fill in any REQUIRED fields marked above")
        form_lines.append("3. Upload scanned copies of all required documents")
        form_lines.append("4. Review all details before submitting")
        form_lines.append("5. Save the application reference number after submission")
        form_lines.append("\n> **Tip:** Keep a screenshot of the submitted form for your records.")

        markdown_form = "\n".join(form_lines)

        return {
            "success": True,
            "scheme": scheme_name,
            "markdown_form": markdown_form,
            "filled_count": filled_count,
            "total_fields": len(template["fields"]),
            "missing_fields": missing_fields,
            "documents_required": template["documents_required"],
            "portal_url": template["portal"],
        }

    def _generate_generic_form(self, scheme_name: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a generic form when no specific template exists."""
        form_lines = [
            f"# Application Form: {scheme_name}",
            f"\n**Generated:** {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            "\n---\n",
            "## Applicant Details\n",
            "| Field | Value |",
            "|-------|-------|",
        ]

        generic_fields = [
            ("Full Name", "name"),
            ("Age", "age"),
            ("Aadhaar Number", "aadhaar_number"),
            ("Mobile Number", "mobile"),
            ("State", "location"),
            ("Annual Income", "income"),
            ("Employment Status", "employment_status"),
            ("Social Category", "category"),
            ("Family Size", "family_size"),
        ]

        filled = 0
        missing = []
        for label, key in generic_fields:
            value = profile_data.get(key, "___________")
            if value and value != "___________":
                filled += 1
            else:
                value = "___________"
                missing.append(label)
            form_lines.append(f"| {label} | {value} |")

        form_lines.append("\n---\n")
        form_lines.append("## Common Documents Required\n")
        for doc in ["Aadhaar Card", "Income Certificate", "Bank Passbook", "Passport Photo"]:
            form_lines.append(f"- [ ] {doc}")

        form_lines.append("\n> **Note:** This is a generic form. Please check the official portal for scheme-specific requirements.")

        return {
            "success": True,
            "scheme": scheme_name,
            "markdown_form": "\n".join(form_lines),
            "filled_count": filled,
            "total_fields": len(generic_fields),
            "missing_fields": missing,
            "documents_required": ["Aadhaar Card", "Income Certificate", "Bank Passbook", "Passport Photo"],
            "portal_url": "https://www.myscheme.gov.in/",
        }


# Module-level singleton
form_filler = FormFiller()
