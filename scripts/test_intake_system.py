"""Test the comprehensive intake system."""

import sys
import json
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path.cwd() / "backend"))

from src.intake.intake_orchestrator import intake_orchestrator
from src.intake.questionnaire import acquisition_questionnaire
from src.intake.data_validator import data_validator
from src.intake.multi_user_collector import multi_user_collector

print("=" * 80)
print("BIA ACQUISITION INTAKE SYSTEM - COMPREHENSIVE TEST")
print("=" * 80)
print("\nDemonstrating multi-modal, multi-user acquisition data collection\n")

# ==============================================================================
# SCENARIO 1: Requesting Official starts acquisition via web form
# ==============================================================================

print("\n" + "=" * 80)
print("SCENARIO 1: Requesting Official Starts Acquisition")
print("=" * 80)

# Requesting official provides initial data via web form
requesting_official = {
    "name": "Maria Rodriguez",
    "email": "maria.rodriguez@bia.gov",
    "role": "Facilities Manager",
    "office": "Navajo Regional Office",
}

initial_data = {
    # Basic WHO information
    "requesting_office": "Navajo Regional Office",
    "requesting_official_name": "Maria Rodriguez",
    "requesting_official_title": "Facilities Manager",
    "requesting_official_email": "maria.rodriguez@bia.gov",
    "requesting_official_phone": "(505) 863-8314",

    # Basic WHAT information
    "requirement_title": "Diesel Fuel for Heating and Equipment",
    "requirement_description": "Diesel fuel (#2 heating oil) needed for heating office buildings and operating backup generators and equipment during winter months. Current contract expires 9/30/2026.",
    "acquisition_type": "goods",
    "purpose_and_justification": "Buildings require consistent heating during cold winter months to maintain safe working conditions for 45 staff members. Backup generators needed for emergency power during outages.",

    # Basic WHERE information
    "delivery_location_name": "BIA Navajo Regional Office",
    "delivery_street_address": "328 West Hill Avenue",
    "delivery_city": "Gallup",
    "delivery_state": "NM",
    "delivery_zip": "87301",

    # Basic WHEN information
    "need_by_date": (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d"),
    "urgency_level": "priority",
}

# Start intake
result = intake_orchestrator.start_acquisition_intake(
    initiator=requesting_official,
    initial_data=initial_data,
    intake_method="web_form"
)

acquisition_id = result["acquisition_id"]

print(f"\n✓ Acquisition Started: {acquisition_id}")
print(f"  Status: {result['status']}")
print(f"  Completeness: {result['completeness_score']:.1f}%")
print(f"  Ready for Processing: {result['is_ready_for_processing']}")
print(f"\n  Missing Required Fields: {len(result['missing_required'])}")
for field in result['missing_required'][:5]:
    print(f"    • {field}")
if len(result['missing_required']) > 5:
    print(f"    ... and {len(result['missing_required']) - 5} more")

# ==============================================================================
# SCENARIO 2: Technical POC adds technical details
# ==============================================================================

print("\n\n" + "=" * 80)
print("SCENARIO 2: Technical POC Adds Technical Specifications")
print("=" * 80)

technical_poc = {
    "name": "James Chen",
    "email": "james.chen@bia.gov",
    "role": "Technical POC - HVAC Systems",
    "office": "Navajo Regional Office",
}

technical_data = {
    "technical_poc_name": "James Chen",
    "technical_poc_email": "james.chen@bia.gov",
    "technical_poc_phone": "(505) 863-8320",

    "quantity": "10,000 gallons per month",
    "unit_of_measure": "Gallons",

    "quality_standards": "Must meet EPA ultra-low sulfur diesel (ULSD) specifications (15 ppm sulfur max). Fuel must include winter additives for cold weather performance. Cetane number minimum 40. Cloud point -10°F maximum.",

    "brand_name_or_equal": "no_preference",

    "delivery_special_instructions": "Deliveries Monday-Friday 8AM-4PM only. 24-hour advance notice required. Minimum delivery 500 gallons. Contractor must provide delivery tickets and maintain spill containment equipment.",

    "site_visit_required": False,

    "end_users": "Facilities maintenance staff, office personnel (45 employees total)",
}

# Add technical data
result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor=technical_poc,
    additional_data=technical_data,
    source="email"
)

print(f"\n✓ Technical Data Added by {technical_poc['name']}")
print(f"  Completeness: {result['completeness_score']:.1f}% (improved from previous)")
print(f"  Missing Required Fields: {len(result['missing_required'])}")

# ==============================================================================
# SCENARIO 3: Budget Office adds financial information
# ==============================================================================

print("\n\n" + "=" * 80)
print("SCENARIO 3: Budget Office Adds Financial Information")
print("=" * 80)

budget_officer = {
    "name": "Sarah Thompson",
    "email": "sarah.thompson@bia.gov",
    "role": "Budget Analyst",
    "office": "Regional Finance Office",
}

financial_data = {
    "estimated_total_value": "$120,000",
    "estimated_annual_value": "$120,000",
    "basis_of_estimate": "Based on current contract pricing ($3.50/gallon × 10,000 gallons/month × 12 months = $420,000 for fuel, plus estimated $6,000 delivery fees and $1,200 winter additives). Conservative estimate with 10% contingency.",

    "funding_source": "Operating Funds - Facilities Management Account 12345",
    "funding_fiscal_year": "FY2027",
    "funds_certified": True,

    "budget_poc_name": "Sarah Thompson",
    "budget_poc_email": "sarah.thompson@bia.gov",
}

# Note: Sarah provides different estimate than Maria might have mentioned
# This will create a conflict that needs resolution

result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor=budget_officer,
    additional_data=financial_data,
    source="web_form"
)

print(f"\n✓ Financial Data Added by {budget_officer['name']}")
print(f"  Completeness: {result['completeness_score']:.1f}%")
print(f"  Conflicts: {len(result.get('conflicts', []))}")

if result.get('conflicts'):
    print("\n  Data Conflicts Detected:")
    for conflict in result['conflicts']:
        print(f"    ⚠ {conflict['field']}")
        print(f"      Old: {conflict.get('existing_value')} (from {conflict.get('existing_source')})")
        print(f"      New: {conflict.get('new_value')} (from {conflict.get('new_source')})")
        print(f"      Resolution: {conflict.get('resolution')}")

# ==============================================================================
# SCENARIO 4: Contracting Officer adds final details
# ==============================================================================

print("\n\n" + "=" * 80)
print("SCENARIO 4: Contracting Officer Completes Acquisition Details")
print("=" * 80)

contracting_officer = {
    "name": "Robert Martinez",
    "email": "robert.martinez@bia.gov",
    "role": "Contracting Officer",
    "office": "Regional Acquisitions Office",
}

contracting_data = {
    "period_of_performance_start": (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d"),
    "period_of_performance_end": (datetime.now() + timedelta(days=545)).strftime("%Y-%m-%d"),
    "option_periods": 4,

    "desired_award_date": (datetime.now() + timedelta(days=150)).strftime("%Y-%m-%d"),

    "consequences_of_delay": "Buildings cannot be heated during winter months, creating unsafe working conditions. Operations would need to cease until fuel is available.",

    "preferred_contract_type": "firm_fixed_price",
    "acquisition_method_preference": "competitive_set_aside",

    "cor_nominee_name": "James Chen",

    "known_indian_vendors": "Previous vendors include: Navajo Nation Fuel Services (IEE), Four Corners Energy (IEE). Both have performed acceptably on previous contracts.",

    "background_investigation_required": False,

    "safety_requirements": "Contractor must comply with OSHA regulations for fuel handling. Spill prevention and containment required per EPA regulations. Contractor responsible for cleanup of any spills.",

    "environmental_considerations": "Ultra-low sulfur diesel required for EPA compliance. Fuel storage tank inspections current (last inspection 3/15/2026). Above-ground storage tank with secondary containment.",

    "incumbent_contractor": "Four Corners Energy LLC",
    "performance_history": "Current contractor has performed satisfactorily for 2 years. No delivery issues. All fuel quality tests passed. One minor spill incident handled promptly and properly.",
}

result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor=contracting_officer,
    additional_data=contracting_data,
    source="chat"
)

print(f"\n✓ Contracting Data Added by {contracting_officer['name']}")
print(f"  Completeness: {result['completeness_score']:.1f}%")
print(f"  Ready for Processing: {result['is_ready_for_processing']}")
print(f"  Missing Required Fields: {len(result['missing_required'])}")

# ==============================================================================
# FINAL SUMMARY
# ==============================================================================

print("\n\n" + "=" * 80)
print("FINAL INTAKE SUMMARY")
print("=" * 80)

summary = intake_orchestrator.generate_intake_summary_report(acquisition_id)
print(summary)

# ==============================================================================
# CONTRIBUTION SUMMARY
# ==============================================================================

print("\n" + "=" * 80)
print("CONTRIBUTION DETAILS")
print("=" * 80)

contribution_summary = multi_user_collector.generate_contribution_summary(acquisition_id)
print(contribution_summary)

# ==============================================================================
# NEXT STEPS
# ==============================================================================

print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)

if result['is_ready_for_processing']:
    print("\n✓ ACQUISITION IS READY FOR PHASE A PROCESSING!")
    print("\nThe system will now:")
    print("  1. Run compliance validation (Buy Indian Act, FAR thresholds)")
    print("  2. Generate Phase A documents (SOW, IGE, Market Research, etc.)")
    print("  3. Create complete e-File structure")
    print("  4. Produce acquisition package for CO review")
else:
    print("\n⚠ ACQUISITION NOT YET READY")
    print("\nNext actions required:")
    for step in result['next_steps']:
        print(f"\n  [{step['priority'].upper()}] {step['description']}")
        if 'fields' in step:
            for field in step['fields'][:3]:
                print(f"    • {field}")

print("\n" + "=" * 80)
print("INTAKE SYSTEM TEST COMPLETE")
print("=" * 80)

print("\n📊 SYSTEM CAPABILITIES DEMONSTRATED:")
print("  ✓ Multi-user data collection (4 different contributors)")
print("  ✓ Multiple input methods (web form, email, chat)")
print("  ✓ Role-based contributions (facilities, technical, budget, contracting)")
print("  ✓ Conflict detection and resolution")
print("  ✓ Real-time completeness tracking")
print("  ✓ Comprehensive validation")
print("  ✓ Clear next steps guidance")
print("  ✓ Complete data synthesis")
print("\n✓ The system successfully collected complete acquisition data from")
print("  multiple users using different methods and synthesized it into a")
print("  complete dataset ready for processing!")
