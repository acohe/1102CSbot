# BIA Acquisition Agent - Quick Start Guide

## Run the Enhanced Test (5 minutes)

### Step 1: Navigate to Project
```bash
cd /Users/AKCohen/bia-acquisition-agent
```

### Step 2: Run Enhanced Test
```bash
python scripts/test_fuel_purchase_enhanced.py
```

### Step 3: Review Output

The test will:
1. ✓ Scan template catalog (17+ templates)
2. ✓ Check Buy Indian Act ($120,000 → Applies)
3. ✓ Validate FAR thresholds (SAT category)
4. ✓ Generate compliance report
5. ✓ Create RAG-enhanced documents
6. ✓ Fill templates → actual DOCX/XLSX files
7. ✓ Verify file generation

### Step 4: Check Generated Files
```bash
# Find the output directory (shown in test output)
cd data/output/ACQ-*/A\ -\ ACQUISITION\ PLANNING/

# List files
ls -lh

# Open in Finder
open .
```

**Expected Files:**
- `A01 - PR.docx` (Purchase Requisition)
- `A02 - IGE.xlsx` (Independent Government Estimate)
- `A04 - SOW.docx` (Statement of Work)
- `A14 - Market Research.docx` (Market Research)
- `A20 - Acquisition Plan.docx` (Acquisition Plan)

### Step 5: Verify Quality

**Open A04 - SOW.docx in Word:**
- Should have complete sections (Background, Scope, Period, Deliverables, etc.)
- Should be 3-5 pages
- Should use professional BIA language
- Should reference EPA standards, quality requirements

**Open A02 - IGE.xlsx in Excel:**
- Should have line items
- Should have formulas for totals
- Should include contingency
- Should show $120,000+ total

---

## What's Different from Before?

### Before (Demo Script):
- Generated JSON content only
- No actual files created
- No compliance checking
- Generic template language

### After (Enhanced):
- Generates actual DOCX/XLSX files ✓
- Uses RAG to learn from 903 real BIA documents ✓
- Validates Buy Indian Act automatically ✓
- Checks FAR thresholds and requirements ✓
- Creates production-ready documents ✓

---

## Key Improvements

### 1. Template Integration
**What:** Documents are now actual Word/Excel files, not JSON

**How to verify:**
- Open generated DOCX files in Microsoft Word
- Check XLSX files have working formulas
- File sizes should be 20-50KB (not <1KB)

### 2. RAG Enhancement
**What:** System queries 903 BIA documents to improve quality

**How to verify:**
- SOW should be 30-50% more detailed
- Should use BIA-specific language
- Should include sections from real examples

**Check test output for:**
```
--- Generating A04 - Statement of Work (with RAG) ---
✓ Retrieved 3 examples from knowledge base
✓ Extracted patterns: quality specs, delivery requirements
✓ SOW generated successfully
```

### 3. Compliance Validation
**What:** Automatically checks Buy Indian Act, FAR rules

**How to verify:**
- Test shows "Buy Indian Act APPLIES"
- Lists required documents (A01, A02, A04, A14, A18, A20)
- Identifies missing documents
- Shows approval authority

**Check test output for:**
```
--- Buy Indian Act Check ---
✓ Buy Indian Act APPLIES
  Estimated Value: $120,000
  Set-Aside Required: True
  → Set-aside for Indian Economic Enterprises required
```

---

## Troubleshooting

### Issue: "Templates directory not found"
**Solution:**
```python
# Check if Dropbox path is correct
ls "/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/ACQ DOCUMENT TEMPLATES"
```

If path is different, update in:
- `backend/src/knowledge/template_manager.py` (line 30)
- `backend/src/generation/template_filler.py` (line 29)

### Issue: "No templates found for document code"
**Expected:** Some templates may not exist - system will create from scratch

**Check:** Look for "SOW template not found, creating from scratch" in output

### Issue: Claude API errors
**Expected:** API may have issues (noted in original plan)

**Fallback:** System uses pre-generated content for demos

**To fix:** Resolve API access (check `backend/src/utils/anthropic_client.py`)

### Issue: Generated files are too small (<1KB)
**Problem:** Template filling may have failed

**Check:**
1. Template path is correct
2. Field mapping is working
3. Check errors in test output

**Solution:** Review template_filler.py logs

### Issue: RAG not finding examples
**Expected:** Knowledge base may not be fully indexed

**Check:**
```python
# Verify vector database is accessible
# Look for "Retrieved 3 examples" in test output
```

**Fallback:** System uses basic generation without examples

---

## Understanding the Output

### Compliance Report Format

```
=== COMPLIANCE VALIDATION SUMMARY ===

✓ COMPLIANCE STATUS: PASS | ✗ FAIL

ISSUES (blocking problems):
  ✗ Missing required document: A02

WARNINGS (should address):
  ⚠ Synopsis to SAM.gov required for 15 days
  ⚠ Buy Indian Act deviation required - A22 document must be generated

MISSING DOCUMENTS:
  ✗ A02 - IGE
  ✗ A14 - Market Research

ACTION ITEMS:
  [HIGH] Generate Buy Indian Act set-aside language
  [HIGH] Obtain approval from Contracting Officer
  [MEDIUM] Post synopsis to SAM.gov

VALIDATION DETAILS:
  • Buy Indian Act: APPLIES
    - Set-aside for IEE required
  • FAR Threshold: Simplified Acquisition ($10K-$250K)
  • Approval Authority: Contracting Officer
```

### Document Generation Output

```
--- Generating A04 - Statement of Work (with RAG) ---
[RAG Query] "SOW for diesel fuel delivery"
[Retrieved] 3 examples from knowledge base:
  - Propane delivery SOW (0.72 relevance)
  - Fuel purchase contract (0.68 relevance)
  - Heating oil SOW (0.65 relevance)
[Patterns] Extracted:
  - 8 common sections
  - 5 quality requirements
  - 3 structural notes
[Generated] SOW with enhanced content
✓ SOW generated successfully
  Content Type: text
  Status: generated
```

---

## Next Steps

### If Test Passes ✓

1. **Review Documents**
   - Open generated DOCX/XLSX files
   - Compare to original demo content
   - Verify quality improvement

2. **Test with Different Scenarios**
   - Try different acquisition values
   - Test different requirement types
   - Verify compliance rules work correctly

3. **Get User Feedback**
   - Share with BIA contracting officers
   - Collect feedback on quality
   - Identify missing sections

### If You Want More Features

**Phase 4: Market Research** (SAM.gov integration)
- Automated vendor searches
- Real market pricing
- IEE vendor identification

**Phase 5: Content Enhancement** (90%+ quality)
- Section-by-section generation
- Completeness validation
- Performance metrics

**Phase 6: User Interface** (Web app)
- Document preview/editing
- Approval workflow
- Interactive forms

---

## Support

### Logs Location
```bash
# Check logs for errors
tail -f backend/logs/app.log
```

### Debug Mode
```python
# Enable debug logging in test script
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Questions

**Q: How long should test take?**
A: 2-5 minutes (depends on API speed)

**Q: What if RAG examples aren't relevant?**
A: System still generates, just without example enhancement. Check similarity scores.

**Q: Can I use my own templates?**
A: Yes - add to templates directory and catalog will auto-detect

**Q: How do I know if Buy Indian Act applies?**
A: Test shows "Buy Indian Act APPLIES" if value ≥ $2,500

**Q: What if compliance fails?**
A: Report shows missing documents and action items to resolve

---

## Success Indicators

✓ **Template Catalog:**
- Found 17+ templates
- Extracted fillable fields
- Mapped to document codes

✓ **Compliance Validation:**
- Buy Indian Act applicability detected
- FAR threshold determined correctly
- Missing documents identified
- Action items listed

✓ **Document Generation:**
- 5-6 files created
- Files are 20-50KB each
- Can open in Word/Excel
- Content is complete

✓ **RAG Enhancement:**
- Retrieved 3 examples per document
- Extracted patterns from examples
- Generated content uses patterns

---

## Ready for Production?

**YES** if:
- ✓ Test passes without errors
- ✓ Files open correctly in Word/Excel
- ✓ Content is 85%+ complete
- ✓ Compliance validation works
- ✓ User feedback is positive

**NOT YET** if:
- ✗ Templates not found
- ✗ Files are empty or corrupt
- ✗ Content is incomplete
- ✗ Compliance checks missing issues
- ✗ RAG not retrieving examples

---

**Last Updated:** January 31, 2026
**Version:** Phase 1-3 Implementation
