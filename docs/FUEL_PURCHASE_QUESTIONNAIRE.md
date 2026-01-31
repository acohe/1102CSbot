# Fuel Purchase Acquisition - Data Collection Questionnaire

**Purpose**: This document shows the questions the AI agent would ask to gather complete information for a fuel purchase acquisition.

**Scenario**: User wants to purchase diesel fuel for their BIA regional office.

---

## Initial User Input (What You Provided)

```
"We need to purchase diesel fuel for our regional office.
We use it for heating buildings and operating equipment during winter months.
Our office is located in Gallup, New Mexico at the Navajo Regional Office.
We estimate we'll need about 10,000 gallons per month."
```

---

## Agent-Generated Clarifying Questions

Based on your initial input, the agent would ask these follow-up questions to complete the acquisition:

### 1. **Cost Estimate**
**Question**: What is the estimated total annual cost for this fuel purchase?

**Why Needed**: Determines acquisition strategy and approval authority
- <$10,000 = Micro-purchase (simplified process)
- $10K-$250K = Simplified acquisition procedures
- $250K-$7M = Formal acquisition with streamlined plan
- >$7M = Formal acquisition plan required

**Example Answer**: "$120,000 per year"

**Your Answer**: _________________________

---

### 2. **Contract Start Date**
**Question**: When do you need the contract to start? (delivery date)

**Why Needed**:
- Determines timeline for procurement
- Affects period of performance in contract
- Helps prioritize workflow

**Example Answer**: "October 1, 2026"

**Your Answer**: _________________________

---

### 3. **Special Requirements**
**Question**: Are there any special requirements or specifications for the fuel?

**Why Needed**:
- Defines quality standards in SOW
- May affect competition (brand name, sole source)
- Determines if special J&A needed

**Example Answer**: "Must meet EPA diesel fuel standards. Delivery required within 24 hours of order."

**Your Answer**: _________________________

---

### 4. **Contract Type**
**Question**: What type of contract do you prefer?

**Why Needed**:
- Affects pricing structure
- Determines risk allocation
- May require specific justification

**Options**:
- Firm Fixed Price (FFP) - most common for fuel
- Time & Materials (T&M)
- Cost Reimbursement
- Requirements Contract
- Indefinite Delivery/Indefinite Quantity (IDIQ)

**Recommended for Fuel**: Firm Fixed Price or Requirements Contract

**Your Answer**: _________________________

---

### 5. **Funding Source**
**Question**: What is the funding source for this acquisition?

**Why Needed**:
- Required for PR (Purchase Requisition)
- Validates budget availability
- Determines fiscal year considerations

**Example Answer**: "Operating Funds - Facilities Maintenance"

**Your Answer**: _________________________

---

## Additional Information That May Be Requested

Depending on your answers above, the agent may ask these follow-up questions:

### 6. **Point of Contact**
**Question**: Who is the primary point of contact for this acquisition?

**Needed For**: Contract administration, COR assignment

**Format**: Name, Title, Phone, Email

**Your Answer**: _________________________

---

### 7. **Delivery Details**
**Question**: Please provide specific delivery details:
- Delivery days/hours?
- Minimum/maximum delivery quantities?
- Tank capacity?
- Any access restrictions?

**Needed For**: SOW delivery requirements section

**Your Answer**: _________________________

---

### 8. **Historical Usage**
**Question**: What has your historical fuel usage been?
- Average monthly consumption?
- Seasonal variations?
- Peak usage months?

**Needed For**: IGE (cost estimate) and contract quantity determination

**Your Answer**: _________________________

---

### 9. **Buy Indian Act Consideration**
**Question**: Are there any known Indian-owned fuel suppliers in the area?

**Needed For**:
- Buy Indian Act compliance
- Market research
- Set-aside determination

**Options**:
- Yes, I know of suppliers → Will require Buy Indian set-aside
- No, I don't know of any → May require deviation
- Unsure → Agent will help research

**Your Answer**: _________________________

---

### 10. **Option Years**
**Question**: Do you want to include option years to extend the contract?

**Needed For**: Period of performance planning

**Typical**: Base year + 4 option years (5 years total)

**Your Answer**: _________________________

---

## Complete Data Set for Fuel Purchase

Once all questions are answered, the agent will have:

```json
{
  "requirement_description": "Diesel fuel for heating buildings and operating equipment",
  "acquisition_type": "goods",
  "estimated_value": "$120,000 per year",
  "delivery_location": "BIA Navajo Regional Office, Gallup, NM",
  "customer_office": "Navajo Regional Office - Facilities Management Division",
  "quantity": "10,000 gallons per month (120,000 gallons per year)",
  "delivery_date": "October 1, 2026",
  "special_requirements": "Must meet EPA diesel fuel standards. Delivery required within 24 hours of order.",
  "contract_type": "Firm Fixed Price",
  "funding_source": "Operating Funds - Facilities Maintenance",

  "point_of_contact": {
    "name": "John Smith",
    "title": "Facilities Manager",
    "phone": "505-555-1234",
    "email": "john.smith@bia.gov"
  },

  "delivery_details": {
    "delivery_days": "Monday-Friday",
    "delivery_hours": "8:00 AM - 4:00 PM",
    "minimum_delivery": "500 gallons",
    "tank_capacity": "5,000 gallons",
    "access_notes": "Secure facility, 24-hour advance notice required"
  },

  "historical_usage": {
    "average_monthly": "10,000 gallons",
    "peak_months": "November through March",
    "off_peak_months": "April through October"
  },

  "buy_indian": {
    "known_suppliers": "To be researched",
    "set_aside_required": true
  },

  "option_years": "4 option years (base + 4 = 5 year contract)"
}
```

---

## Documents Generated from This Data

With the complete data set above, the agent will generate:

### Phase A Documents:

1. **A01 - Purchase Requisition (PR)**
   - Requisition number: [Auto-generated]
   - Description: Diesel fuel
   - Estimated value: $120,000/year
   - Funding: Operating Funds - Facilities Maintenance
   - Requester: John Smith, Facilities Manager

2. **A02 - Independent Government Estimate (IGE)**
   ```
   Line Item                    Unit    Qty/Year    Unit Price    Extended
   ─────────────────────────────────────────────────────────────────────────
   Diesel Fuel #2              Gallon   120,000      $3.50        $420,000
   Delivery Fee                Each     120          $50.00       $6,000
   Winter Fuel Additives       Gallon   2,400        $0.50        $1,200
                                                     Subtotal:     $427,200
                                                     Contingency:  $42,720
                                                     Total:        $469,920
   ```

3. **A04 - Statement of Work (SOW)**
   - Background: BIA Navajo Regional Office needs diesel fuel
   - Scope: Diesel fuel #2 meeting EPA standards
   - Period: Oct 1, 2026 - Sep 30, 2027 (base + 4 options)
   - Deliverables: ~10,000 gallons/month, 24-hour delivery
   - Quality: EPA ULSD standards, winter additives
   - Delivery: M-F 8AM-4PM, 500-gal minimum

4. **A14 - Market Research**
   - Industry analysis: Multiple diesel suppliers in Gallup, NM area
   - Buy Indian suppliers: [Research results]
   - Price reasonableness: Based on DOE average diesel prices
   - Competition: Expected 3-5 quotes
   - Small business: Multiple small business suppliers available
   - Recommendation: Competitive procurement under Buy Indian Act

5. **A18 - DI-1886 Acquisition Screening Form**
   - Acquisition value: $469,920 (with options)
   - Competition required: Yes (Full and Open under Buy Indian)
   - J&A required: No (competitive)
   - Approval level: Contracting Officer
   - Buy Indian: Set-aside required

6. **A20 - Streamlined Acquisition Plan**
   - Acquisition background and authority
   - Competition strategy: Full and open (Buy Indian set-aside)
   - Source selection: Lowest Price Technically Acceptable (LPTA)
   - Contract type: Firm Fixed Price (FFP) justified
   - Bundling analysis: Not bundled or consolidated
   - Milestones:
     * Solicitation: [Date]
     * Quotes due: [Date + 14 days]
     * Award: [Date + 30 days]
   - Risk assessment: Low risk, established requirement

---

## How the Agent Asks Questions

The agent uses a conversational approach:

### ❌ NOT Like This (form-filling):
```
Field 1: _________________
Field 2: _________________
Field 3: _________________
```

### ✅ Like This (conversational):
```
Agent: "Thanks for that information! I can see you need diesel fuel
        for the Navajo Regional Office in Gallup. To help you create
        the acquisition package, I need a few more details.

        First, what's your estimated annual cost for this fuel purchase?
        This helps me determine the right procurement approach."

User: "I think around $120,000 per year"

Agent: "Got it - $120,000 annually. That puts you in the simplified
        acquisition range, so we'll use streamlined procedures.

        Next, when do you need the contract to start?"

User: "October 1, 2026"

Agent: "Perfect. Are there any special requirements for the fuel itself?
        For example, specific EPA standards, delivery timeframes, or
        quality specifications?"
```

---

## Time Required

**User Time**: 5-10 minutes to answer questions

**Agent Processing Time**:
- Extract initial data: <30 seconds
- Generate questions: <30 seconds
- Create acquisition plan: <1 minute
- Generate all 6 documents: <3 minutes
- **Total: <5 minutes**

**Traditional Manual Process**: 8-16 hours

**Time Saved**: >90%

---

## What Happens Next

After collecting all information:

1. ✅ **Master Agent** creates acquisition record
2. ✅ **Phase A Agent** generates document plan
3. ✅ **Phase A Agent** generates all 6 documents
4. ✅ **Compliance Agent** validates Buy Indian Act compliance
5. ✅ **Document Generator** fills templates and creates files
6. ✅ **e-File Generator** creates folder structure
7. ✅ System presents documents for your review
8. 👤 You review, edit if needed, and approve
9. ✅ System moves to Phase B (Solicitation)

---

## Questions You Can Ask the Agent

While providing information, you can ask:

- "Why do you need this information?"
- "What happens if I don't know the exact cost?"
- "Can I change this later?"
- "What documents will this generate?"
- "How long will this take?"
- "What if I have special requirements?"
- "Do I need Buy Indian Act approval?"
- "Can you explain the acquisition process?"

The agent will provide context-aware answers based on your specific situation.

---

## Bottom Line

**What You Provide**:
- Initial requirement description (1 paragraph)
- Answers to 5-10 clarifying questions (5-10 minutes)

**What You Get**:
- Complete Phase A acquisition package (6 documents)
- Professional, compliant, ready-to-use documents
- Proper e-File folder structure
- Validated compliance
- Ready to proceed to solicitation

**Time Saved**: 8-16 hours reduced to <15 minutes

