"""Comprehensive data requirements for BIA acquisitions."""

from typing import Dict, List, Any
from enum import Enum


class AcquisitionType(Enum):
    """Types of acquisitions."""
    GOODS = "goods"
    SERVICES = "services"
    CONSTRUCTION = "construction"
    ARCHITECT_ENGINEER = "architect_engineer"
    IT_SYSTEMS = "it_systems"
    LEASING = "leasing"


class RequirementCategory(Enum):
    """Categories of requirement data."""
    BASIC_INFO = "basic_info"
    REQUIREMENT_DETAILS = "requirement_details"
    FINANCIAL = "financial"
    TIMELINE = "timeline"
    LOCATION = "location"
    STAKEHOLDERS = "stakeholders"
    TECHNICAL_SPECS = "technical_specs"
    COMPLIANCE = "compliance"


# Comprehensive data requirements for all acquisitions
ACQUISITION_DATA_REQUIREMENTS = {

    # WHO - People and Organizations
    RequirementCategory.STAKEHOLDERS: {
        "requesting_office": {
            "label": "Requesting Office/Department",
            "description": "Which BIA office is requesting this acquisition?",
            "required": True,
            "type": "text",
            "examples": ["Navajo Regional Office", "Western Region", "Office of Facilities Management"],
            "validation": "non_empty",
        },
        "requesting_official_name": {
            "label": "Requesting Official Name",
            "description": "Name of the person requesting the acquisition",
            "required": True,
            "type": "text",
            "examples": ["John Smith", "Jane Doe"],
        },
        "requesting_official_title": {
            "label": "Requesting Official Title",
            "description": "Title/position of requesting official",
            "required": True,
            "type": "text",
            "examples": ["Facilities Manager", "Regional Director", "Program Manager"],
        },
        "requesting_official_email": {
            "label": "Requesting Official Email",
            "description": "Email address for the requesting official",
            "required": True,
            "type": "email",
            "validation": "email",
        },
        "requesting_official_phone": {
            "label": "Requesting Official Phone",
            "description": "Phone number for the requesting official",
            "required": True,
            "type": "phone",
            "examples": ["(505) 863-8314"],
        },
        "technical_poc_name": {
            "label": "Technical Point of Contact Name",
            "description": "Person who understands technical requirements",
            "required": True,
            "type": "text",
        },
        "technical_poc_email": {
            "label": "Technical POC Email",
            "required": True,
            "type": "email",
        },
        "technical_poc_phone": {
            "label": "Technical POC Phone",
            "required": True,
            "type": "phone",
        },
        "cor_nominee_name": {
            "label": "Contracting Officer's Representative (COR) Nominee",
            "description": "Person who will oversee contract performance",
            "required": False,
            "type": "text",
        },
        "end_users": {
            "label": "End Users/Beneficiaries",
            "description": "Who will actually use/receive this?",
            "required": True,
            "type": "text",
            "examples": ["Facilities staff", "Students", "Tribal members", "Office personnel"],
        },
    },

    # WHAT - Requirement Description
    RequirementCategory.REQUIREMENT_DETAILS: {
        "requirement_title": {
            "label": "Acquisition Title",
            "description": "Brief title for this acquisition",
            "required": True,
            "type": "text",
            "examples": ["Diesel Fuel Purchase", "Janitorial Services", "HVAC Repair"],
            "max_length": 100,
        },
        "requirement_description": {
            "label": "Detailed Requirement Description",
            "description": "What exactly do you need? Be as specific as possible.",
            "required": True,
            "type": "textarea",
            "examples": [
                "Diesel fuel for heating buildings and operating equipment during winter months",
                "Janitorial services for main office building including daily cleaning, trash removal, and restroom maintenance"
            ],
            "min_length": 50,
        },
        "acquisition_type": {
            "label": "Type of Acquisition",
            "description": "What category does this fall into?",
            "required": True,
            "type": "select",
            "options": [
                {"value": "goods", "label": "Goods/Supplies/Equipment"},
                {"value": "services", "label": "Services"},
                {"value": "construction", "label": "Construction"},
                {"value": "architect_engineer", "label": "Architect-Engineer Services"},
                {"value": "it_systems", "label": "IT Systems/Software"},
                {"value": "leasing", "label": "Leasing/Real Property"},
            ],
        },
        "purpose_and_justification": {
            "label": "Purpose and Justification",
            "description": "WHY is this needed? What problem does it solve?",
            "required": True,
            "type": "textarea",
            "examples": [
                "Buildings require heating during winter months to maintain safe working conditions",
                "Current contract expires on 9/30/2026 and services must continue uninterrupted"
            ],
        },
        "quantity": {
            "label": "Quantity Needed",
            "description": "How much/many do you need?",
            "required": True,
            "type": "text",
            "examples": ["10,000 gallons per month", "5 computers", "1 year of services"],
        },
        "unit_of_measure": {
            "label": "Unit of Measure",
            "required": True,
            "type": "text",
            "examples": ["Gallons", "Each", "Hours", "Square Feet", "Months"],
        },
        "quality_standards": {
            "label": "Quality Standards/Specifications",
            "description": "What quality or technical requirements must be met?",
            "required": True,
            "type": "textarea",
            "examples": [
                "Must meet EPA ultra-low sulfur diesel (ULSD) specifications",
                "Must be compatible with existing HVAC system (make/model: XYZ-2000)"
            ],
        },
        "brand_name_or_equal": {
            "label": "Brand Name Preference",
            "description": "Do you require a specific brand, or is equal acceptable?",
            "required": True,
            "type": "select",
            "options": [
                {"value": "no_preference", "label": "No preference - any brand meeting specs"},
                {"value": "brand_name_or_equal", "label": "Brand name or equal"},
                {"value": "brand_name_only", "label": "Brand name only (requires justification)"},
            ],
        },
        "incumbent_contractor": {
            "label": "Current/Incumbent Contractor",
            "description": "Who currently provides this (if anyone)?",
            "required": False,
            "type": "text",
        },
        "performance_history": {
            "label": "Performance History with Current Provider",
            "description": "How has current provider performed? Any issues?",
            "required": False,
            "type": "textarea",
        },
    },

    # WHERE - Location Details
    RequirementCategory.LOCATION: {
        "delivery_location_name": {
            "label": "Delivery/Performance Location Name",
            "description": "WHERE will this be delivered or performed?",
            "required": True,
            "type": "text",
            "examples": ["BIA Navajo Regional Office", "Turtle Mountain Community College"],
        },
        "delivery_street_address": {
            "label": "Street Address",
            "required": True,
            "type": "text",
            "examples": ["328 West Hill Avenue"],
        },
        "delivery_city": {
            "label": "City",
            "required": True,
            "type": "text",
            "examples": ["Gallup", "Belcourt"],
        },
        "delivery_state": {
            "label": "State",
            "required": True,
            "type": "select",
            "options": ["AK", "AZ", "CA", "CO", "ID", "KS", "MI", "MN", "MT", "ND", "NE", "NM",
                       "NV", "OK", "OR", "SD", "UT", "WA", "WI", "WY"],
        },
        "delivery_zip": {
            "label": "ZIP Code",
            "required": True,
            "type": "text",
            "validation": "zip_code",
        },
        "delivery_special_instructions": {
            "label": "Delivery Special Instructions",
            "description": "Any special access, security, or delivery requirements?",
            "required": False,
            "type": "textarea",
            "examples": [
                "Deliveries must be made Monday-Friday 8AM-4PM",
                "Security clearance required for building access"
            ],
        },
        "site_visit_required": {
            "label": "Is Site Visit Required?",
            "description": "Do vendors need to visit site before bidding?",
            "required": True,
            "type": "boolean",
        },
    },

    # WHEN - Timeline
    RequirementCategory.TIMELINE: {
        "need_by_date": {
            "label": "When Do You Need This?",
            "description": "Absolute latest date needed",
            "required": True,
            "type": "date",
            "validation": "future_date",
        },
        "desired_award_date": {
            "label": "Desired Award Date",
            "description": "When would you like the contract awarded?",
            "required": True,
            "type": "date",
        },
        "period_of_performance_start": {
            "label": "Period of Performance - Start Date",
            "description": "When should performance begin?",
            "required": True,
            "type": "date",
        },
        "period_of_performance_end": {
            "label": "Period of Performance - End Date",
            "description": "When should performance end?",
            "required": True,
            "type": "date",
        },
        "option_periods": {
            "label": "Option Periods",
            "description": "How many option periods? (standard is 4 one-year options)",
            "required": False,
            "type": "number",
            "default": 4,
        },
        "urgency_level": {
            "label": "Urgency Level",
            "required": True,
            "type": "select",
            "options": [
                {"value": "routine", "label": "Routine - Normal timeline acceptable"},
                {"value": "priority", "label": "Priority - Accelerated timeline needed"},
                {"value": "urgent", "label": "Urgent - Critical need"},
                {"value": "emergency", "label": "Emergency - Immediate action required"},
            ],
        },
        "consequences_of_delay": {
            "label": "Consequences of Delay",
            "description": "What happens if this is delayed?",
            "required": True,
            "type": "textarea",
            "examples": [
                "Buildings will not be heated in winter",
                "Operations will cease",
                "Safety risk to personnel"
            ],
        },
    },

    # HOW MUCH - Financial
    RequirementCategory.FINANCIAL: {
        "estimated_total_value": {
            "label": "Estimated Total Value",
            "description": "Best estimate of total cost (all years if multi-year)",
            "required": True,
            "type": "currency",
            "validation": "positive_number",
        },
        "estimated_annual_value": {
            "label": "Estimated Annual Value",
            "description": "Cost per year if multi-year contract",
            "required": False,
            "type": "currency",
        },
        "basis_of_estimate": {
            "label": "Basis of Estimate",
            "description": "HOW did you arrive at this estimate?",
            "required": True,
            "type": "textarea",
            "examples": [
                "Based on current contract pricing",
                "Based on vendor quotes",
                "Based on market research",
                "Based on historical purchases"
            ],
        },
        "funding_source": {
            "label": "Funding Source",
            "description": "What budget line will pay for this?",
            "required": True,
            "type": "text",
            "examples": [
                "Operating Funds - Facilities Maintenance",
                "Construction Funds",
                "Program Funds - Education"
            ],
        },
        "funding_fiscal_year": {
            "label": "Funding Fiscal Year",
            "required": True,
            "type": "select",
            "options": ["FY2026", "FY2027", "FY2028"],
        },
        "funds_certified": {
            "label": "Are Funds Certified/Available?",
            "description": "Has budget office confirmed funds are available?",
            "required": True,
            "type": "boolean",
        },
        "budget_poc_name": {
            "label": "Budget/Finance POC Name",
            "required": True,
            "type": "text",
        },
        "budget_poc_email": {
            "label": "Budget/Finance POC Email",
            "required": True,
            "type": "email",
        },
    },

    # HOW - Method and Approach
    RequirementCategory.BASIC_INFO: {
        "procurement_number": {
            "label": "Procurement/Requisition Number",
            "description": "PR number from FBMS (if available)",
            "required": False,
            "type": "text",
            "validation": "pr_number",
        },
        "preferred_contract_type": {
            "label": "Preferred Contract Type",
            "required": False,
            "type": "select",
            "options": [
                {"value": "firm_fixed_price", "label": "Firm Fixed Price (FFP)"},
                {"value": "time_and_materials", "label": "Time and Materials (T&M)"},
                {"value": "labor_hour", "label": "Labor Hour"},
                {"value": "cost_reimbursement", "label": "Cost Reimbursement"},
                {"value": "indefinite_delivery", "label": "Indefinite Delivery (IDIQ)"},
                {"value": "not_sure", "label": "Not sure - need guidance"},
            ],
        },
        "acquisition_method_preference": {
            "label": "Acquisition Method Preference",
            "required": False,
            "type": "select",
            "options": [
                {"value": "competitive", "label": "Competitive - Full and Open"},
                {"value": "competitive_set_aside", "label": "Competitive - Set-Aside (Small Business, IEE, etc.)"},
                {"value": "sole_source", "label": "Sole Source (requires justification)"},
                {"value": "not_sure", "label": "Not sure - need guidance"},
            ],
        },
    },

    # Compliance and Special Requirements
    RequirementCategory.COMPLIANCE: {
        "buy_indian_applicable": {
            "label": "Buy Indian Act Applicable?",
            "description": "Auto-determined, but you can confirm",
            "required": False,
            "type": "boolean",
            "auto_calculate": True,
        },
        "known_indian_vendors": {
            "label": "Known Indian Economic Enterprise Vendors",
            "description": "Do you know of any IEE vendors for this requirement?",
            "required": False,
            "type": "textarea",
        },
        "section_508_compliance": {
            "label": "Section 508 Compliance Required? (IT/Electronic)",
            "required": False,
            "type": "boolean",
        },
        "background_investigation_required": {
            "label": "Background Investigation Required?",
            "description": "Will contractor have access to sensitive areas/information?",
            "required": True,
            "type": "boolean",
        },
        "insurance_requirements": {
            "label": "Special Insurance Requirements",
            "required": False,
            "type": "textarea",
        },
        "safety_requirements": {
            "label": "Safety Requirements",
            "description": "OSHA, environmental, or other safety requirements",
            "required": False,
            "type": "textarea",
        },
        "environmental_considerations": {
            "label": "Environmental Considerations",
            "description": "EPA compliance, hazardous materials, etc.",
            "required": False,
            "type": "textarea",
        },
    },
}


def get_all_required_fields() -> List[str]:
    """Get list of all required field names."""
    required = []
    for category, fields in ACQUISITION_DATA_REQUIREMENTS.items():
        for field_name, field_info in fields.items():
            if field_info.get("required", False):
                required.append(field_name)
    return required


def get_fields_by_category(category: RequirementCategory) -> Dict[str, Any]:
    """Get all fields for a specific category."""
    return ACQUISITION_DATA_REQUIREMENTS.get(category, {})


def get_field_info(field_name: str) -> Dict[str, Any]:
    """Get information about a specific field."""
    for category, fields in ACQUISITION_DATA_REQUIREMENTS.items():
        if field_name in fields:
            return fields[field_name]
    return None


def get_conditional_requirements(acquisition_data: Dict[str, Any]) -> List[str]:
    """
    Determine additional required fields based on acquisition type.

    Args:
        acquisition_data: Current acquisition data

    Returns:
        List of additional required field names
    """
    additional = []

    acq_type = acquisition_data.get("acquisition_type")

    # IT/Software specific requirements
    if acq_type == "it_systems":
        additional.extend([
            "section_508_compliance",
            "system_requirements",
            "data_security_requirements",
        ])

    # Construction specific requirements
    if acq_type == "construction":
        additional.extend([
            "performance_bond_required",
            "payment_bond_required",
            "davis_bacon_wages",
            "construction_drawings",
        ])

    # Services specific requirements
    if acq_type == "services":
        additional.extend([
            "key_personnel_required",
            "transition_period",
        ])

    return additional
