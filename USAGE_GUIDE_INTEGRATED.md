# BIA Acquisition Agent - Usage Guide (Integrated System)

## Quick Start: Creating an Acquisition with Complete Data

### Step 1: Start Intake Process

```python
from src.intake.intake_orchestrator import intake_orchestrator

# User starts the acquisition (Facilities Manager in this example)
result = intake_orchestrator.start_acquisition_intake(
    initiator={
        "name": "Maria Rodriguez",
        "email": "maria@bia.gov",
        "role": "Facilities Manager"
    },
    initial_data={
        "requesting_office": "Navajo Regional Office",
        "requirement_title": "Diesel Fuel for Heating",
        "requirement_description": "Diesel fuel for heating buildings...",
        "acquisition_type": "goods",
        "delivery_location_name": "BIA Navajo Regional Office",
        "delivery_city": "Gallup",
        "delivery_state": "NM",
        # ... add as many fields as you know
    },
    intake_method="web_form"
)

acquisition_id = result["acquisition_id"]  # e.g., "ACQ-20260131120000"
print(f"Completeness: {result['completeness_score']:.1f}%")
print(f"Missing: {len(result['missing_required'])} fields")
```

### Step 2: Add More Data from Other Users

```python
# Technical expert adds specifications
result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor={
        "name": "James Chen",
        "email": "james@bia.gov",
        "role": "Technical POC"
    },
    additional_data={
        "technical_poc_name": "James Chen",
        "quantity": "10,000 gallons/month",
        "quality_standards": "Must meet EPA ULSD specs...",
        "delivery_special_instructions": "Mon-Fri 8AM-4PM only...",
        # ... technical fields
    },
    source="email"
)

print(f"Completeness: {result['completeness_score']:.1f}%")

# Budget analyst adds financial data
result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor={
        "name": "Sarah Thompson",
        "email": "sarah@bia.gov",
        "role": "Budget Analyst"
    },
    additional_data={
        "estimated_total_value": "$120,000",
        "funding_source": "Operating Funds Account 12345",
        "funds_certified": True,
        # ... financial fields
    },
    source="web_form"
)

print(f"Completeness: {result['completeness_score']:.1f}%")
```

### Step 3: Check if Ready for Phase A

```python
# System automatically validates completeness
if result['is_ready_for_processing']:
    print("✓ 100% COMPLETE - Ready for Phase A!")
else:
    print(f"⚠ NOT READY - {len(result['missing_required'])} fields still needed:")
    for field in result['missing_required'][:5]:
        print(f"  • {field}")
```

### Step 4: Generate Phase A Documents (Automatic when Complete)

```python
from src.agents.phase_a_agent import PhaseAAgent

# Initialize Phase A Agent
phase_a_agent = PhaseAAgent()

# Process from intake (RECOMMENDED - ensures complete data)
phase_a_result = phase_a_agent.process_from_intake(acquisition_id)

if phase_a_result['success']:
    print(f"✓ Phase A Initialized")
    print(f"  Documents planned: {len(phase_a_result['document_plan'])}")
    
    # Document plan shows what will be generated
    for doc_code in phase_a_result['generation_order']:
        doc_info = phase_a_result['document_plan'][doc_code]
        print(f"  {doc_code}: {doc_info['name']}")
else:
    print(f"❌ Error: {phase_a_result['error']}")
    print(f"Recommendation: {phase_a_result['recommendation']}")
```

---

## Complete Example: Diesel Fuel Purchase

```python
import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path.cwd() / "backend"))

from src.intake.intake_orchestrator import intake_orchestrator
from src.agents.phase_a_agent import PhaseAAgent

# ==============================================================================
# STEP 1: Facilities Manager starts acquisition
# ==============================================================================

facilities_mgr = {
    "name": "Maria Rodriguez",
    "email": "maria@bia.gov",
    "role": "Facilities Manager"
}

initial_data = {
    # WHO
    "requesting_office": "Navajo Regional Office",
    "requesting_official_name": "Maria Rodriguez",
    "requesting_official_email": "maria@bia.gov",
    "requesting_official_phone": "(505) 863-8314",
    
    # WHAT
    "requirement_title": "Diesel Fuel for Heating and Equipment",
    "requirement_description": "Diesel fuel (#2 heating oil) for heating...",
    "acquisition_type": "goods",
    
    # WHERE
    "delivery_location_name": "BIA Navajo Regional Office",
    "delivery_street_address": "328 West Hill Avenue",
    "delivery_city": "Gallup",
    "delivery_state": "NM",
    "delivery_zip": "87301",
    
    # WHEN
    "need_by_date": (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d"),
    "urgency_level": "priority",
}

result = intake_orchestrator.start_acquisition_intake(
    initiator=facilities_mgr,
    initial_data=initial_data,
    intake_method="web_form"
)

acquisition_id = result["acquisition_id"]
print(f"Started: {acquisition_id} - {result['completeness_score']:.1f}% complete")

# ==============================================================================
# STEP 2: Technical POC adds specifications
# ==============================================================================

technical_data = {
    "technical_poc_name": "James Chen",
    "technical_poc_email": "james@bia.gov",
    "quantity": "10,000 gallons/month",
    "quality_standards": "EPA ULSD specs (15 ppm sulfur max)...",
    "site_visit_required": False,
}

result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor={"name": "James Chen", "email": "james@bia.gov", "role": "Technical POC"},
    additional_data=technical_data,
    source="email"
)

print(f"After technical: {result['completeness_score']:.1f}% complete")

# ==============================================================================
# STEP 3: Budget Analyst adds financial data
# ==============================================================================

financial_data = {
    "estimated_total_value": "$120,000",
    "funding_source": "Operating Funds Account 12345",
    "funds_certified": True,
    "budget_poc_name": "Sarah Thompson",
    "budget_poc_email": "sarah@bia.gov",
}

result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor={"name": "Sarah Thompson", "email": "sarah@bia.gov", "role": "Budget Analyst"},
    additional_data=financial_data,
    source="web_form"
)

print(f"After budget: {result['completeness_score']:.1f}% complete")

# ==============================================================================
# STEP 4: Contracting Officer completes remaining fields
# ==============================================================================

contracting_data = {
    "period_of_performance_start": (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d"),
    "period_of_performance_end": (datetime.now() + timedelta(days=545)).strftime("%Y-%m-%d"),
    "preferred_contract_type": "firm_fixed_price",
    "acquisition_method_preference": "competitive_set_aside",
    "background_investigation_required": False,
    "safety_requirements": "OSHA fuel handling regulations...",
}

result = intake_orchestrator.continue_acquisition_intake(
    acquisition_id=acquisition_id,
    contributor={"name": "Robert Martinez", "email": "robert@bia.gov", "role": "Contracting Officer"},
    additional_data=contracting_data,
    source="chat"
)

print(f"Final: {result['completeness_score']:.1f}% complete")

# ==============================================================================
# STEP 5: Automatically trigger Phase A if 100% complete
# ==============================================================================

if result['is_ready_for_processing']:
    print("\n✓ 100% COMPLETE - Starting Phase A Processing...")
    
    phase_a_agent = PhaseAAgent()
    phase_a_result = phase_a_agent.process_from_intake(acquisition_id)
    
    if phase_a_result['success']:
        print(f"\n✓ Phase A Initialized Successfully")
        print(f"  Acquisition ID: {phase_a_result['acquisition_id']}")
        print(f"  Documents Planned: {len(phase_a_result['document_plan'])}")
        
        print("\n  Document Plan:")
        for doc_code in phase_a_result['generation_order']:
            doc_info = phase_a_result['document_plan'][doc_code]
            print(f"    {doc_code}: {doc_info['name']}")
            
        print("\n  Next: Generate documents using template_filler.py")
else:
    print(f"\n⚠ NOT READY - {len(result['missing_required'])} fields still needed")
    for field in result['missing_required']:
        print(f"  • {field}")
```

---

## API Usage (REST Endpoints)

### Start Acquisition

```http
POST /api/acquisitions/intake/start

{
  "initiator": {
    "name": "Maria Rodriguez",
    "email": "maria@bia.gov",
    "role": "Facilities Manager"
  },
  "initial_data": {
    "requirement_title": "Diesel Fuel",
    "requesting_office": "Navajo Regional Office",
    ...
  },
  "intake_method": "web_form"
}

Response:
{
  "acquisition_id": "ACQ-20260131120000",
  "completeness_score": 43.2,
  "is_ready_for_processing": false,
  "missing_required": ["quantity", "estimated_total_value", ...],
  "next_steps": [...]
}
```

### Continue Acquisition

```http
POST /api/acquisitions/intake/{acquisition_id}/continue

{
  "contributor": {
    "name": "James Chen",
    "email": "james@bia.gov",
    "role": "Technical POC"
  },
  "additional_data": {
    "quantity": "10,000 gallons/month",
    "quality_standards": "EPA ULSD specs...",
    ...
  },
  "source": "email"
}

Response:
{
  "acquisition_id": "ACQ-20260131120000",
  "completeness_score": 67.6,
  "is_ready_for_processing": false,
  "missing_required": ["estimated_total_value", ...],
  "conflicts": []
}
```

### Trigger Phase A

```http
POST /api/acquisitions/phase-a/process

{
  "acquisition_id": "ACQ-20260131120000"
}

Response:
{
  "success": true,
  "acquisition_id": "ACQ-20260131120000",
  "phase": "A",
  "document_plan": {
    "A01": {...},
    "A02": {...},
    "A04": {...},
    ...
  },
  "generation_order": ["A01", "A04", "A02", "A18"]
}
```

---

## Important Notes

### ✅ RECOMMENDED Workflow

1. **Start with intake system** - Collect complete data first
2. **Multiple users contribute** - Each provides their expertise
3. **Validate completeness** - Ensure 100% before proceeding
4. **Trigger Phase A** - Uses complete data for high-quality documents

**Benefits:**
- No dummy data
- Documents 9/10+ quality
- Minimal editing required
- Faster overall process

### ⚠️ Legacy Workflow (Not Recommended)

```python
# Old way - direct Phase A call with incomplete data
phase_a_result = phase_a_agent.process({
    "acquisition_data": {
        "requirement_description": "Diesel fuel",  # Vague
        "estimated_value": "$120,000",  # Just a guess
        # Missing: WHO, WHERE, technical specs, etc.
    }
})
# ⚠️ System will issue warning
# ⚠️ Documents will be lower quality (7/10)
# ⚠️ Rework required
```

**Why not recommended:**
- Incomplete data = generic documents
- Requires manual editing (2-4 hours)
- Multiple review cycles
- Slower process overall

---

## Tips for Best Results

### 1. Collect Data in Parallel

Instead of sequential:
```
Facilities Manager → wait → Technical POC → wait → Budget → wait → CO
(5-7 days total)
```

Do parallel:
```
Facilities Manager ┐
Technical POC      ├→ All contribute data simultaneously
Budget Analyst     │
Contracting Officer┘
(Same day!)
```

### 2. Use Role-Based Contributions

- **Facilities Manager:** Basic needs, location, timeline
- **Technical POC:** Detailed specs, quality standards, delivery requirements
- **Budget Analyst:** Financial data, funding source, cost justification
- **Contracting Officer:** Contract type, compliance, final review

Each person contributes what they know best!

### 3. Check Completeness Often

```python
result = intake_orchestrator.continue_acquisition_intake(...)

# Check progress
print(f"Completeness: {result['completeness_score']:.1f}%")
print(f"Missing: {len(result['missing_required'])} fields")

if not result['is_ready_for_processing']:
    # Show what's still needed
    print("Still need:")
    for field in result['missing_required']:
        print(f"  • {field}")
```

### 4. Resolve Conflicts Promptly

```python
if result.get('conflicts'):
    print("⚠️ Data conflicts detected:")
    for conflict in result['conflicts']:
        print(f"  Field: {conflict['field']}")
        print(f"    Existing: {conflict['existing_value']} (from {conflict['existing_source']})")
        print(f"    New: {conflict['new_value']} (from {conflict['new_source']})")
        print(f"    Resolution: {conflict['resolution']}")
```

System auto-resolves using role-based trust:
- Financial fields → Budget Office trusted
- Technical specs → Technical POC trusted
- Contracting → Contracting Officer trusted

---

## Testing Your Integration

Run the comprehensive test:

```bash
python3 scripts/test_complete_workflow.py
```

Expected output:
```
✅ DATA COLLECTION: 100% COMPLETE
  Final Completeness: 100.0%
  Contributors: 4 users
  Missing Fields: 0
  Dummy Data Fields: 0 ✓

✓ Phase A Processing Initialized
  Documents Planned: 4
```

---

## Troubleshooting

### Problem: "NOT READY - Missing fields"

**Solution:** Check which fields are missing:
```python
print("Missing fields:")
for field in result['missing_required']:
    print(f"  • {field}")
```

Complete those fields before proceeding to Phase A.

### Problem: "Completeness stuck at 94-95%"

**Check:** Are you setting boolean fields to `False`?
```python
# ✓ CORRECT
"site_visit_required": False

# ✗ WRONG (will be treated as missing)
# "site_visit_required": None
# or omitting the field entirely
```

### Problem: "Data conflicts detected"

**Solution:** Review conflicts and either:
1. Let system auto-resolve (uses role-based trust)
2. Manually resolve via API:
```python
multi_user_collector.resolve_conflict(
    acquisition_id=acquisition_id,
    conflict_index=0,
    resolution="use_new",  # or "use_existing"
    resolver=contracting_officer
)
```

---

## Support

For issues or questions:
- Check documentation: `INTAKE_SYSTEM_GUIDE.md`, `INTEGRATION_COMPLETE.md`
- Run test: `python3 scripts/test_complete_workflow.py`
- Review code: `backend/src/intake/`, `backend/src/agents/phase_a_agent.py`

---

**Last Updated:** January 31, 2026  
**System Version:** 1.0 (Intake + Phase A Integration Complete)  
**Status:** Production-Ready ✅
