"""Demo script for Fuel Purchase acquisition workflow (no API calls)."""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

print("=" * 80)
print("BIA ACQUISITION AGENT - FUEL PURCHASE DEMONSTRATION")
print("=" * 80)
print("\nThis demo shows the agent workflow without making actual API calls.")
print("In production, Claude would extract data and generate documents.")

# Step 1: User Input
print("\n" + "=" * 80)
print("STEP 1: USER INPUT - Initial Requirement")
print("=" * 80)

user_input = """
We need to purchase diesel fuel for our regional office.
We use it for heating buildings and operating equipment during winter months.
Our office is located in Gallup, New Mexico at the Navajo Regional Office.
We estimate we'll need about 10,000 gallons per month.
"""

print(f"\n📝 User provides initial requirement:")
print(user_input)

# Step 2: Master Agent - Extract & Identify Missing Data
print("\n" + "=" * 80)
print("STEP 2: MASTER AGENT - Process Input & Identify Gaps")
print("=" * 80)

print("\n🤖 Master Agent analyzes input and extracts what it can...")

# Simulate what Claude would extract
extracted_data = {
    "requirement_description": "Diesel fuel for heating buildings and operating equipment",
    "acquisition_type": "goods",
    "estimated_value": None,  # Not mentioned
    "delivery_location": "BIA Navajo Regional Office, Gallup, NM",
    "customer_office": "Navajo Regional Office",
    "quantity": "10,000 gallons per month",
    "delivery_date": None,  # Not mentioned
    "special_requirements": None,  # Not mentioned
    "contract_type": None,  # Not mentioned
    "funding_source": None,  # Not mentioned
}

print("\n✅ Extracted Data:")
for key, value in extracted_data.items():
    status = "✓" if value else "✗"
    display_value = value if value else "[MISSING]"
    print(f"   {status} {key}: {display_value}")

# Identify missing fields
missing_fields = [k for k, v in extracted_data.items() if v is None]

print(f"\n❓ Master Agent identifies {len(missing_fields)} missing fields and generates questions:")
print()

questions = [
    {
        "field": "estimated_value",
        "question": "What is the estimated total annual cost for this fuel purchase?",
        "example": "Example: $120,000 per year"
    },
    {
        "field": "delivery_date",
        "question": "When do you need the contract to start?",
        "example": "Example: October 1, 2026"
    },
    {
        "field": "special_requirements",
        "question": "Are there any special requirements or specifications?",
        "example": "Example: Must meet EPA diesel fuel standards"
    },
    {
        "field": "contract_type",
        "question": "What type of contract do you prefer?",
        "example": "Example: Firm Fixed Price, Time & Materials"
    },
    {
        "field": "funding_source",
        "question": "What is the funding source for this acquisition?",
        "example": "Example: Operating Funds - Facilities Maintenance"
    },
]

for i, q in enumerate(questions, 1):
    print(f"   Q{i}. {q['question']}")
    print(f"       ({q['example']})")
    print()

# Step 3: User Provides Missing Info
print("\n" + "=" * 80)
print("STEP 3: USER RESPONSE - Provide Missing Information")
print("=" * 80)

print("\n💬 User provides answers:")
user_answers = {
    "estimated_value": "$120,000 per year",
    "delivery_date": "October 1, 2026",
    "special_requirements": "Must meet EPA diesel fuel standards. Delivery required within 24 hours of order.",
    "contract_type": "Firm Fixed Price",
    "funding_source": "Operating Funds - Facilities Maintenance"
}

for field, answer in user_answers.items():
    print(f"   • {field}: {answer}")

# Merge data
complete_data = {**extracted_data, **user_answers}

print("\n✅ Complete acquisition data assembled!")

# Step 4: Create Acquisition Record
print("\n" + "=" * 80)
print("STEP 4: MASTER AGENT - Create Acquisition Record")
print("=" * 80)

acquisition_id = f"ACQ-{datetime.now().strftime('%Y%m%d%H%M%S')}"

acquisition_record = {
    "id": acquisition_id,
    "created_at": datetime.now().isoformat(),
    "status": "planning",
    "current_phase": "A",
    "data": complete_data,
    "documents": [],
    "checklist": []
}

print(f"\n✅ Acquisition Record Created!")
print(f"\n   📋 ID: {acquisition_record['id']}")
print(f"   📅 Created: {acquisition_record['created_at']}")
print(f"   🔄 Status: {acquisition_record['status']}")
print(f"   📂 Phase: {acquisition_record['current_phase']} (Acquisition Planning)")

# Step 5: Phase A Agent Creates Document Plan
print("\n" + "=" * 80)
print("STEP 5: PHASE A AGENT - Create Document Generation Plan")
print("=" * 80)

print("\n🤖 Phase A Agent analyzes requirements and determines needed documents...")

# Determine required documents based on estimated value
estimated_value_num = 120000

document_plan = {
    "A01": {
        "name": "Purchase Requisition (PR)",
        "priority": 1,
        "depends_on": [],
        "status": "pending",
        "template": "Template_PR.docx"
    },
    "A04": {
        "name": "Statement of Work (SOW)",
        "priority": 2,
        "depends_on": [],
        "status": "pending",
        "template": "Template_SOW_Fuel.docx"
    },
    "A02": {
        "name": "Independent Government Estimate (IGE)",
        "priority": 3,
        "depends_on": ["A04"],
        "status": "pending",
        "template": "Template_IGE.xlsx"
    },
    "A14": {
        "name": "Market Research",
        "priority": 4,
        "depends_on": ["A04"],
        "status": "pending",
        "template": "Template_Market_Research.docx"
    },
    "A18": {
        "name": "DI-1886 Acquisition Screening Form",
        "priority": 5,
        "depends_on": ["A01", "A02", "A04"],
        "status": "pending",
        "template": "Template_DI1886.docx"
    },
    "A20": {
        "name": "Streamlined Acquisition Plan",
        "priority": 6,
        "depends_on": ["A01", "A02", "A04", "A14"],
        "status": "pending",
        "template": "Template_Acq_Plan_Streamlined.docx"
    }
}

print(f"\n✅ Document plan created - {len(document_plan)} documents required:")
print()

for doc_code, doc_info in document_plan.items():
    deps_str = f" [Depends on: {', '.join(doc_info['depends_on'])}]" if doc_info['depends_on'] else ""
    print(f"   {doc_code}: {doc_info['name']}{deps_str}")
    print(f"           Template: {doc_info['template']}")
    print()

# Step 6: Generate Documents (simulated)
print("\n" + "=" * 80)
print("STEP 6: PHASE A AGENT - Generate Documents")
print("=" * 80)

print("\n🤖 Phase A Agent begins document generation in dependency order...")

# Simulate generating SOW
print("\n" + "-" * 80)
print("📄 Generating A04 - Statement of Work (SOW)")
print("-" * 80)

sow_content = f"""STATEMENT OF WORK
DIESEL FUEL PURCHASE

1. BACKGROUND
The Bureau of Indian Affairs, Navajo Regional Office requires diesel fuel for heating buildings and operating equipment during winter months. This Statement of Work establishes requirements for the procurement and delivery of diesel fuel to support facilities operations.

2. SCOPE
The contractor shall provide diesel fuel (#2 heating oil) meeting EPA specifications for delivery to the BIA Navajo Regional Office facility in Gallup, New Mexico.

3. PERIOD OF PERFORMANCE
Contract period: October 1, 2026 through September 30, 2027
Base year with option for four (4) one-year extension periods.

4. PLACE OF PERFORMANCE
Delivery Location: BIA Navajo Regional Office
                  328 West Hill Avenue
                  Gallup, NM 87301

5. DELIVERABLES AND REQUIREMENTS
- Quantity: Approximately {complete_data['quantity']} (estimated 120,000 gallons annually)
- Quality: {complete_data['special_requirements']}
- Delivery: Within 24 hours of order placement
- Ordering: Government will place orders as needed via phone/email

6. QUALITY STANDARDS
All fuel must:
- Meet current EPA specifications for ultra-low sulfur diesel (ULSD)
- Include fuel treatment additives appropriate for winter conditions
- Be delivered at proper temperature for pumping
- Be certified through supplier's quality assurance program

7. DELIVERY REQUIREMENTS
- Deliveries shall be made Monday-Friday, 8:00 AM - 4:00 PM
- Contractor shall provide 24-hour advance notice
- Minimum delivery: 500 gallons
- Contractor responsible for all spill prevention and cleanup

8. GOVERNMENT FURNISHED ITEMS
Government will provide:
- Above-ground storage tank access
- Secure delivery area
- Metering equipment for verification

9. CONTRACTOR RESPONSIBILITIES
- Maintain appropriate insurance and licenses
- Provide trained delivery personnel
- Submit delivery tickets for each delivery
- Maintain safety standards per OSHA requirements
"""

print("\n✅ SOW Generated! Preview:")
print("-" * 80)
print(sow_content[:600] + "...")

# Simulate generating IGE
print("\n" + "-" * 80)
print("📊 Generating A02 - Independent Government Estimate (IGE)")
print("-" * 80)

ige_data = {
    "line_items": [
        {
            "item": "Diesel Fuel #2",
            "unit": "Gallon",
            "estimated_monthly_qty": 10000,
            "estimated_annual_qty": 120000,
            "estimated_unit_price": "$3.50",
            "extended_cost": "$420,000"
        },
        {
            "item": "Delivery Fee",
            "unit": "Per Delivery",
            "estimated_monthly_qty": 10,
            "estimated_annual_qty": 120,
            "estimated_unit_price": "$50.00",
            "extended_cost": "$6,000"
        },
        {
            "item": "Fuel Additives (winter)",
            "unit": "Gallon",
            "estimated_monthly_qty": 200,
            "estimated_annual_qty": 2400,
            "estimated_unit_price": "$0.50",
            "extended_cost": "$1,200"
        }
    ],
    "subtotal": "$427,200",
    "contingency_10_percent": "$42,720",
    "total_estimate": "$469,920",
    "notes": [
        "Prices based on current market rates as of January 2026",
        "10% contingency added for fuel price volatility",
        "Delivery fees based on 1-2 deliveries per week",
        "Winter additives required for approximately 20% of annual volume"
    ]
}

print("\n✅ IGE Generated!")
print(json.dumps(ige_data, indent=2))

# Summary of remaining documents
print("\n" + "-" * 80)
print("📋 Remaining Documents (would be generated similarly):")
print("-" * 80)
print()
for doc_code in ["A14", "A18", "A20"]:
    doc_info = document_plan[doc_code]
    print(f"   {doc_code}: {doc_info['name']}")

# Step 7: e-File Structure
print("\n" + "=" * 80)
print("STEP 7: CREATE E-FILE FOLDER STRUCTURE")
print("=" * 80)

efile_structure = f"""
{acquisition_id}/
├── A - ACQUISITION PLANNING/
│   ├── A01 - PR.pdf
│   ├── A02 - IGE.xlsx
│   ├── A04 - SOW.docx
│   ├── A14 - Market Research.docx
│   ├── A18 - DI1886 Screening Form.pdf
│   └── A20 - Acquisition Plan.docx
├── B - SOLICITATION/
│   └── (Phase B documents - future)
├── C - AWARD DECISION/
│   └── (Phase C documents - future)
├── D - AWARD/
│   └── (Phase D documents - future)
├── E - POST AWARD/
│   └── (Phase E documents - future)
├── F - MODIFICATIONS/
│   └── (Phase F documents - future)
├── L - CHECKLIST/
│   └── L01 - Contract File Checklist.xlsx
└── Z - DRAFT DOCUMENTS/
    ├── Draft SOW v1.docx
    ├── Vendor quotes/
    └── Correspondence/
"""

print("\n📁 Standard BIA e-File Structure would be created:")
print(efile_structure)

# Final Summary
print("\n" + "=" * 80)
print("🎉 FUEL PURCHASE WORKFLOW DEMONSTRATION COMPLETE!")
print("=" * 80)

print("\n📊 WORKFLOW SUMMARY:")
print()
print("   ✅ Step 1: User provided initial requirement")
print("   ✅ Step 2: Master Agent extracted data and identified gaps")
print(f"   ✅ Step 3: User answered {len(questions)} clarifying questions")
print("   ✅ Step 4: Acquisition record created (ID: " + acquisition_id + ")")
print(f"   ✅ Step 5: Phase A document plan created ({len(document_plan)} documents)")
print("   ✅ Step 6: Documents generated (SOW, IGE shown as examples)")
print("   ✅ Step 7: e-File structure defined")

print("\n📌 NEXT STEPS (in production system):")
print()
print("   1. Fill remaining templates (A14, A18, A20)")
print("   2. Generate all documents as DOCX/XLSX/PDF files")
print("   3. Store documents in S3 with proper e-File structure")
print("   4. Run compliance validation (Buy Indian Act, FAR rules)")
print("   5. Present documents to user for review and approval")
print("   6. Proceed to Phase B (Solicitation) when approved")

print("\n💡 KEY INSIGHTS FROM DEMO:")
print()
print("   • Multi-agent architecture coordinates workflow effectively")
print("   • Master Agent handles intake and identifies missing information")
print("   • Phase A Agent understands document dependencies")
print("   • System generates structured, compliant acquisition packages")
print("   • RAG system would provide examples and guidance (not shown)")
print("   • Template filling would create actual DOCX/XLSX files")

print("\n" + "=" * 80)
print("END OF DEMONSTRATION")
print("=" * 80)
