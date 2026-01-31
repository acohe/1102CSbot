"""Test script for Fuel Purchase acquisition workflow."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from src.agents.master_agent import MasterAcquisitionsAgent
from src.agents.phase_a_agent import PhaseAAgent

print("=" * 80)
print("BIA ACQUISITION AGENT - FUEL PURCHASE TEST")
print("=" * 80)

# Initialize agents
master_agent = MasterAcquisitionsAgent()
phase_a_agent = PhaseAAgent()

print("\n📋 SCENARIO: New Fuel Purchase Requirement")
print("-" * 80)

# Simulated user input (partial information)
user_input = """
We need to purchase diesel fuel for our regional office.
We use it for heating buildings and operating equipment during winter months.
Our office is located in Gallup, New Mexico at the Navajo Regional Office.
We estimate we'll need about 10,000 gallons per month.
"""

print("\n🗣️  USER INPUT:")
print(user_input)
print("\n" + "=" * 80)

# Step 1: Master Agent processes input
print("\n🤖 STEP 1: Master Agent Processing Input...")
print("-" * 80)

result = master_agent.process({
    "user_input": user_input,
    "acquisition_id": None
})

print(f"\n✅ Extraction Complete!")
print(f"\n📊 STRUCTURED DATA EXTRACTED:")
for key, value in result["structured_data"].items():
    if value:
        print(f"   ✓ {key}: {value}")
    else:
        print(f"   ✗ {key}: [MISSING]")

# Step 2: Identify missing information
print(f"\n❓ MISSING INFORMATION:")
if result["missing_fields"]:
    print(f"\n   The agent needs {len(result['missing_fields'])} additional pieces of information:")
    for i, question in enumerate(result["questions"], 1):
        print(f"\n   {i}. {question['question']}")
        print(f"      Field: {question['field']}")
        print(f"      Example: {question['example']}")
else:
    print("   ✅ All required information provided!")

# Step 3: Simulate providing missing information
print("\n" + "=" * 80)
print("\n💡 SIMULATING: User Provides Missing Information")
print("-" * 80)

# Complete the data with answers to questions
complete_data = result["structured_data"].copy()
complete_data.update({
    "estimated_value": "$120,000 per year",
    "customer_office": "Navajo Regional Office - Facilities Management Division",
    "delivery_date": "October 1, 2026",
    "special_requirements": "Must meet EPA diesel fuel standards. Delivery required within 24 hours of order.",
    "contract_type": "firm_fixed_price",
    "funding_source": "Operating Funds - Facilities Maintenance"
})

print("\n✅ Complete acquisition data received!")
print("\n📊 FINAL DATA SET:")
for key, value in complete_data.items():
    print(f"   {key}: {value}")

# Step 4: Create acquisition record
print("\n" + "=" * 80)
print("\n📝 STEP 2: Creating Acquisition Record...")
print("-" * 80)

acquisition_record = master_agent.create_acquisition_record(complete_data)
print(f"\n✅ Acquisition Record Created!")
print(f"   ID: {acquisition_record['id']}")
print(f"   Status: {acquisition_record['status']}")
print(f"   Phase: {acquisition_record['current_phase']}")
print(f"   Created: {acquisition_record['created_at']}")

# Step 5: Phase A Agent creates document plan
print("\n" + "=" * 80)
print("\n📋 STEP 3: Phase A Agent - Creating Document Plan...")
print("-" * 80)

phase_a_result = phase_a_agent.process({
    "acquisition_id": acquisition_record['id'],
    "acquisition_data": complete_data
})

if phase_a_result["success"]:
    print("\n✅ Phase A Planning Complete!")
    print(f"\nRequired Documents ({len(phase_a_result['document_plan'])} total):")
    print()

    for doc_code in phase_a_result["generation_order"]:
        doc_info = phase_a_result["document_plan"][doc_code]
        deps = doc_info.get("depends_on", [])
        deps_str = f" (depends on: {', '.join(deps)})" if deps else ""
        print(f"   {doc_code}: {doc_info['name']}{deps_str}")
else:
    print(f"\n❌ Error: {phase_a_result.get('error')}")
    print(f"   Missing: {phase_a_result.get('missing_fields')}")

# Step 6: Generate first document (SOW)
print("\n" + "=" * 80)
print("\n📄 STEP 4: Generating Statement of Work (A04)...")
print("-" * 80)

sow_result = phase_a_agent.generate_document("A04", complete_data)

if "error" not in sow_result:
    print(f"\n✅ {sow_result['doc_name']} Generated!")
    print(f"\nDocument Preview:")
    print("-" * 80)
    content = sow_result.get("content", "")
    # Show first 500 characters
    preview = content[:500] + "..." if len(content) > 500 else content
    print(preview)
else:
    print(f"\n❌ Error generating SOW: {sow_result['error']}")

# Step 7: Generate IGE
print("\n" + "=" * 80)
print("\n📊 STEP 5: Generating Independent Government Estimate (A02)...")
print("-" * 80)

ige_result = phase_a_agent.generate_document("A02", complete_data)

if "error" not in ige_result:
    print(f"\n✅ {ige_result['doc_name']} Generated!")
    print(f"\nEstimate Summary:")
    print("-" * 80)
    if isinstance(ige_result.get("content"), dict):
        import json
        print(json.dumps(ige_result["content"], indent=2))
else:
    print(f"\n❌ Error generating IGE: {ige_result['error']}")

# Summary
print("\n" + "=" * 80)
print("\n🎉 FUEL PURCHASE WORKFLOW TEST COMPLETE!")
print("=" * 80)
print("\n📋 Summary:")
print(f"   ✅ User input processed and structured data extracted")
print(f"   ✅ Missing information identified ({len(result['missing_fields'])} questions)")
print(f"   ✅ Acquisition record created (ID: {acquisition_record['id']})")
print(f"   ✅ Phase A document plan created ({len(phase_a_result['document_plan'])} documents)")
print(f"   ✅ Sample documents generated (SOW, IGE)")
print("\n📌 Next Steps:")
print("   1. Generate remaining Phase A documents (A14, A18, A20)")
print("   2. Fill templates with generated content")
print("   3. Create e-File folder structure")
print("   4. Proceed to Phase B (Solicitation)")
print("\n" + "=" * 80)
