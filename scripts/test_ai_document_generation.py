"""Test AI-generated document creation with working Claude API."""

import sys
from pathlib import Path
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from src.agents.phase_a_agent import PhaseAAgent
from src.generation.template_filler import template_filler
from src.efile.structure_generator import efile_generator

print("=" * 80)
print("BIA ACQUISITION AGENT - AI DOCUMENT GENERATION TEST")
print("Using Claude 3 Haiku for real AI generation")
print("=" * 80)

# Fuel purchase data
acquisition_data = {
    "requirement_description": "Diesel fuel #2 for heating buildings and operating equipment during winter months",
    "acquisition_type": "goods",
    "estimated_value": "$120,000 per year",
    "delivery_location": "BIA Navajo Regional Office, 328 West Hill Avenue, Gallup, NM 87301",
    "customer_office": "Navajo Regional Office - Facilities Management Division",
    "quantity": "10,000 gallons per month (120,000 gallons per year)",
    "delivery_date": "October 1, 2026",
    "special_requirements": "Must meet EPA diesel fuel standards (ULSD). Delivery required within 24 hours of order. Winter fuel additives required November through March.",
    "contract_type": "Firm Fixed Price",
    "funding_source": "Operating Funds - Facilities Maintenance",
}

acquisition_id = f"ACQ-{datetime.now().strftime('%Y%m%d%H%M%S')}"

print(f"\n📋 Acquisition ID: {acquisition_id}")
print(f"📝 Requirement: {acquisition_data['requirement_description']}")

# Initialize Phase A Agent
phase_a_agent = PhaseAAgent()

print("\n" + "=" * 80)
print("GENERATING AI CONTENT FOR DOCUMENTS")
print("=" * 80)

# Generate SOW with AI
print("\n📄 1. Generating SOW (Statement of Work)...")
sow_result = phase_a_agent.generate_document("A04", acquisition_data)

if "error" not in sow_result:
    print("   ✅ SOW generated successfully!")
    print(f"\n   Preview:")
    print("   " + "-" * 76)
    content = sow_result.get("content", "")[:400]
    print("   " + content.replace("\n", "\n   "))
    print("   ...")
else:
    print(f"   ❌ Error: {sow_result['error']}")
    sow_result = None

# Generate IGE with AI
print("\n📊 2. Generating IGE (Independent Government Estimate)...")
ige_result = phase_a_agent.generate_document("A02", acquisition_data)

if "error" not in ige_result:
    print("   ✅ IGE generated successfully!")
    print(f"\n   Cost Breakdown:")
    print("   " + "-" * 76)
    if isinstance(ige_result.get("content"), dict):
        import json
        print("   " + json.dumps(ige_result["content"], indent=2).replace("\n", "\n   "))
else:
    print(f"   ❌ Error: {ige_result['error']}")
    ige_result = None

# Generate Market Research with AI
print("\n🔍 3. Generating Market Research...")
mr_result = phase_a_agent.generate_document("A14", acquisition_data)

if "error" not in mr_result:
    print("   ✅ Market Research generated successfully!")
    print(f"\n   Preview:")
    print("   " + "-" * 76)
    content = mr_result.get("content", "")[:300]
    print("   " + content.replace("\n", "\n   "))
    print("   ...")
else:
    print(f"   ❌ Error: {mr_result['error']}")
    mr_result = None

# Generate Acquisition Plan with AI
print("\n📋 4. Generating Acquisition Plan...")
ap_result = phase_a_agent.generate_document("A20", acquisition_data)

if "error" not in ap_result:
    print("   ✅ Acquisition Plan generated successfully!")
    print(f"\n   Preview:")
    print("   " + "-" * 76)
    content = ap_result.get("content", "")[:300]
    print("   " + content.replace("\n", "\n   "))
    print("   ...")
else:
    print(f"   ❌ Error: {ap_result['error']}")
    ap_result = None

# Now create actual documents
print("\n" + "=" * 80)
print("CREATING ACTUAL DOCUMENT FILES")
print("=" * 80)

# Prepare content for template filler
generated_content = {}

if sow_result:
    generated_content["A04"] = sow_result

if ige_result:
    generated_content["A02"] = ige_result

if mr_result:
    generated_content["A14"] = mr_result

if ap_result:
    generated_content["A20"] = ap_result

# Generate documents
temp_output = Path(__file__).parent.parent / "data" / "ai_generated" / acquisition_id
temp_output.mkdir(parents=True, exist_ok=True)

doc_result = template_filler.generate_phase_a_package(
    acquisition_data,
    generated_content,
    temp_output
)

print(f"\n✅ Documents Created: {len(doc_result['documents_generated'])}")
for doc in doc_result['documents_generated']:
    file_path = temp_output / doc
    file_size = file_path.stat().st_size
    print(f"   • {doc} ({file_size:,} bytes)")

if doc_result['errors']:
    print(f"\n❌ Errors: {len(doc_result['errors'])}")
    for error in doc_result['errors']:
        print(f"   • {error}")

# Create e-File structure
print("\n" + "=" * 80)
print("ORGANIZING IN E-FILE STRUCTURE")
print("=" * 80)

base_path = Path(__file__).parent.parent / "data" / "ai_acquisitions"
base_path.mkdir(parents=True, exist_ok=True)

efile_result = efile_generator.create_acquisition_package(
    base_path,
    acquisition_id,
    {"A": temp_output}
)

print(f"\n✅ e-File Structure Created")
print(f"   Location: {efile_result['acquisition_path']}")
print(f"   Documents: {efile_result['total_documents']}")

print("\n" + efile_generator.generate_folder_tree(efile_result['acquisition_path']))

# Summary
print("\n" + "=" * 80)
print("🎉 AI DOCUMENT GENERATION COMPLETE!")
print("=" * 80)

print(f"\n✅ Results:")
print(f"   • AI-generated content: {len(generated_content)} documents")
print(f"   • Actual files created: {len(doc_result['documents_generated'])}")
print(f"   • e-File structure: Complete")
print(f"   • Claude model used: claude-3-haiku-20240307")

print(f"\n📂 Files Location:")
print(f"   {efile_result['acquisition_path']}/A - ACQUISITION PLANNING/")

print(f"\n💡 Next Steps:")
print(f"   • Open documents in Word/Excel to review AI-generated content")
print(f"   • Edit and refine as needed")
print(f"   • Compare with pre-defined content version")

print("\n" + "=" * 80)
