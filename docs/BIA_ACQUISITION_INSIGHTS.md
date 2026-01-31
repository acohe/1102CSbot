# BIA Acquisition System - Comprehensive Insights for Agent Development

**Document Version**: 1.0
**Last Updated**: January 30, 2026
**Source Analysis**: SAMPLE CONTRACT FILES (13 acquisitions) + AQN DOCUMENT TEMPLATES

---

## Executive Summary

This document captures critical insights from analyzing actual BIA acquisition files and templates to inform the development of an AI agent system. The analysis reveals a highly standardized, phase-based acquisition process with clear document dependencies, consistent naming conventions, and well-defined compliance requirements.

**Key Finding**: BIA acquisitions follow a predictable pattern that can be automated through intelligent agent orchestration, template filling, and compliance validation.

---

## Table of Contents

1. [Acquisition Lifecycle Structure](#acquisition-lifecycle-structure)
2. [Document Naming Conventions](#document-naming-conventions)
3. [Phase-by-Phase Analysis](#phase-by-phase-analysis)
4. [Template Analysis](#template-analysis)
5. [Document Dependencies & Information Flow](#document-dependencies--information-flow)
6. [Compliance Requirements](#compliance-requirements)
7. [Agent Architecture Recommendations](#agent-architecture-recommendations)
8. [Validation Rules](#validation-rules)
9. [FAR Knowledge Requirements](#far-knowledge-requirements)

---

## Acquisition Lifecycle Structure

### Standard Phase Organization

Every BIA acquisition follows this structure:

```
A - ACQUISITION PLANNING (Pre-solicitation)
B - SOLICITATION (Public notice & vendor outreach)
C - AWARD DECISION (Evaluation & selection)
D - AWARD (Contract execution)
E - POST AWARD (Administration)
F - MODIFICATIONS (Changes & option exercises)
L - CHECKLIST (Compliance verification)
Z - DRAFT DOCUMENTS (Working files & supporting docs)
```

### Document Count by Phase (Average)

| Phase | Typical Document Count | Critical Documents |
|-------|----------------------|-------------------|
| Phase A | 6-8 documents | PR, IGE, SOW, Market Research, Acq Plan |
| Phase B | 3-5 documents | Solicitation, SAM Posting, Amendments |
| Phase C | 8-12 documents | Abstract of Quotes, TEP Report, Pre-Award Review |
| Phase D | 2-4 documents | SF1449 Award, SOW Attachment, Award Letter |
| Phase E | Variable | COR Letter, Performance Reports |
| Phase F | 4-6 per mod | SF30, D&F, PR, Approval |
| Phase L | 1 document | Contract File Checklist |
| Phase Z | Variable | Vendor quotes, drafts, correspondence |

---

## Document Naming Conventions

### Contract Number Format

**Pattern**: `XXXXXXXXPXXXX`

**Example**: `140A0126P0002`
- **140A0126** = Base requisition number (8 digits)
- **P** = Purchase Order indicator
- **0002** = Sequential purchase number (4 digits)

**Variations**:
- **P-number**: Purchase Order
- **C-number**: Contract
- **A-number**: Agreement

### Document Code System

**Format**: `[Phase Letter][Sequential Number] - [Document Name]`

**Examples**:
- `A01 - PR.pdf` = Acquisition Planning, Purchase Requisition
- `A02 - IGE.xlsx` = Acquisition Planning, Independent Government Estimate
- `B08 - Solicitation.pdf` = Solicitation, Main Solicitation Document
- `C01 - Abstract of Quotes.xlsx` = Award Decision, Quote Comparison
- `D01 - FINAL AWARD.pdf` = Award, Executed Contract

### Sequential Numbering Patterns

| Phase | Common Codes | Meaning |
|-------|--------------|---------|
| A | A01, A02, A04, A14, A18, A20, A22 | Planning documents |
| B | B06, B08, B09, B10, B12 | Solicitation package |
| C | C01, C04, C06, C12, C15, C26, C34, C38, C54 | Evaluation & decision |
| D | D01 | Award document |
| E | E02, E03 | Post-award admin |
| F | F01, F02, F04, F07, F08, F10, F11 | Modifications |
| L | L01 | Checklist |
| Z | Various | Supporting files |

### Modification Numbering

**Format**: `P00001`, `P00002`, `P00003`...

**Common Modifications**:
- **P00001**: Administrative changes (invoicing, POC updates)
- **P00002**: Incremental funding
- **P00003**: Option year exercise

---

## Phase-by-Phase Analysis

### PHASE A: ACQUISITION PLANNING

**Purpose**: Establish requirement, develop cost estimate, plan procurement strategy

**Key Documents**:

#### A01 - Purchase Requisition (PR)
- **Purpose**: Initiates acquisition; establishes need and funding
- **Key Data**:
  - Requirement description
  - Estimated cost
  - Fund citation (accounting strings)
  - Requesting office
  - Desired delivery date
- **Dependencies**: None (start document)
- **Triggers**: Entire acquisition process

#### A02 - IGE/IGCE (Independent Government Cost/Estimate)
- **Purpose**: Establish cost baseline; price ceiling for evaluation
- **Format**: Excel spreadsheet (.xlsx)
- **Key Data**:
  - Line items with descriptions
  - Quantities and units
  - Unit prices
  - Extended totals
  - Labor rates (for services)
  - Escalation factors (typically 4% annually)
- **Calculation Methods**:
  - Supplies: Quantity × Unit Price
  - Services: Labor Hours × Hourly Rate × Burden
  - Multi-year: Base + Option Years with escalation
- **Dependencies**: Requires market research or historical pricing
- **Triggers**: Used in solicitation, price reasonableness analysis

#### A04 - Statement of Work (SOW) / Performance Work Statement (PWS)
- **Purpose**: Define detailed requirements, deliverables, performance standards
- **Key Sections**:
  - Scope of work/services
  - Specifications (for supplies)
  - Performance metrics (for services)
  - Deliverables schedule
  - Quality standards
  - Contractor responsibilities
  - Government-furnished property/information
  - Invoicing requirements
- **Fillable Fields**:
  - Customer details (Region, Office, Division, POC)
  - Requirement description
  - Delivery location and date
  - CLIN details (0001-0010)
  - Special considerations (Brand Name, Mandatory Source)
  - Approval signatures
- **Dependencies**: Market research informs specifications
- **Triggers**: Attached to solicitation as Attachment 1

#### A14 - Market Research
- **Purpose**: Document supplier availability, competition analysis
- **Key Sections**:
  - NAICS code and size standard
  - PSC (Product Service Code)
  - IEE (Indian Economic Enterprise) research findings
  - Sources contacted and responses
  - Competition assessment
  - Set-aside recommendation
- **Dependencies**: Completed before Acquisition Plan
- **Triggers**: Justifies competition approach in Acq Plan

#### A18 - Determinations & Findings (D&F)
- **Types**:
  - **LPTA (Lowest Price Technically Acceptable)**: FAR 15.101-2
  - **T&M Contract Type**: FAR 16.601
  - **Single vs Multiple Award IDIQ**: FAR 16.504
  - **Solicitation < 30 Days**: FAR 5.203
- **Structure**:
  - Findings (checkboxes for FAR requirements)
  - Determination (narrative justification)
  - Approval signatures
- **Dependencies**: Based on Acquisition Plan strategy
- **Triggers**: Included in contract file; justifies special procedures

#### A20 - Acquisition Plan
- **Versions**:
  - **Micropurchase** (<$10K): Minimal documentation
  - **SAP** ($10K-$250K): Simplified acquisition procedures
  - **Formal** (>$7M): Comprehensive planning
- **Key Sections**:
  - Requirement description
  - NAICS code and size standard
  - IGE reference
  - Buy Indian Act compliance determination
  - Contract type selection
  - Evaluation method
  - Set-aside determination
  - SAM.gov posting plan
  - Approval authority routing
- **Approval Requirements** (by value):
  - Under $250K: CO only
  - $250K-$7M: CO + One Level Above CO
  - $7M-$10M: CO + CCO + Competition Advocate
  - Over $10M: CO + HCA (Head of Contracting Activity)
- **Dependencies**: Requires PR, IGE, Market Research completed
- **Triggers**: Governs entire procurement approach

#### A15/A16/A17 - Justifications
- **A15 - Brand Name Justification**: FAR 13.106-1(b)(1)(i), FAR 6.302-1
  - Required when specifying brand name only
  - Must demonstrate unique features/compatibility requirements

- **A16 - JOFOC (Justification for Other Than Full and Open Competition)**: FAR 6.3
  - Required for sole source or limited competition
  - Seven authorities under FAR 6.302-1 through 6.302-7
  - Must document efforts to solicit multiple sources

- **A17 - J&A (Justification & Approval)**: FAR 13.106-1(b)(1)
  - For sole source under Simplified Acquisition Procedures
  - Under SAT (<$250K) or Over SAT versions

**Structure** (common to all justifications):
1. Identification block (PR/SOL/Contract #, Contracting Activity)
2. Requirement type and pricing structure
3. Estimated value
4. Authority citation
5. Narrative (Background, Alternatives Considered, Justification, Impact if not approved)
6. Procurement history
7. Approval signatures

#### A22 - BSR/Approvals
- **BSR**: Buy Smart Requirements approval
- **DI-1886**: Acquisition Screening & Review Form
- **Office Approvals**: Customer sign-offs
- **Buy Indian Deviation**: If waiving Buy Indian Act requirements

---

### PHASE B: SOLICITATION

**Purpose**: Publicly announce requirement, solicit quotations/proposals

**Key Documents**:

#### B08 - Solicitation
- **Format**: Combined Synopsis/Solicitation (for SAP) or full RFP
- **Standard Form**: Based on SF1449 structure
- **Key Sections**:

**Section 1 - Introduction**
- Award type (FFP, Cost-Plus, T&M)
- Set-aside designation (100% ISBEE, 8(a), HUBZone, SDVOSB, etc.)
- NAICS code with size standard
- Period of performance (Base + Options)
- Performance location/delivery address
- Point of Contact (Name, Phone, Email)

**Section 2 - Description/Specifications**
- Detailed requirements OR
- Reference to attached SOW/PWS
- Line items (CLINs) with quantities

**Section 3 - Terms & Conditions**
- FAR 52.212-4 (Contract Terms & Conditions)
- FAR 52.212-5 (Provisions)
- Service Contract Labor Standards (if applicable)
- DIAR clauses (Department of Interior specific)
- Indian Affairs-specific clauses:
  - Notification of Contract Expiration
  - IEE representation requirements
  - Buy Indian Act clauses

**Section 4 - Instructions to Quoters**
- Quote due date and time
- Quote submission method
- Required quote contents:
  - Technical approach (for services)
  - Pricing breakdown
  - IEE representation form
  - Past performance references
- Contractor inquiry procedures
- Evaluation method (LPTA, Best Value, etc.)

**Section 5 - Attachments**
- Attachment 1: SOW/PWS
- Attachment 2: SF1449 (for pricing)
- Attachment 3: IEE Representation Form
- Attachment 4: Wage Determination (if applicable)

- **Fillable Fields**:
  - All {placeholder text} fields
  - POC information
  - Due dates
  - Performance periods
  - Delivery locations
  - NAICS/PSC codes
- **Dependencies**: Requires completed SOW, IGE, Acquisition Plan
- **Triggers**: Posted to SAM.gov; initiates vendor response period

#### B10 - SAM.gov Posting
- **Purpose**: Evidence of public posting
- **Required Duration**:
  - Standard: 15 days minimum
  - Urgency: 10 days with D&F
  - Commercial items: 5 days with D&F
- **Content**: Screenshots or confirmation of SAM.gov posting

#### B09 - Solicitation Amendment
- **Purpose**: Modify solicitation after posting
- **Common Reasons**:
  - Extend quote due date
  - Clarify requirements
  - Answer vendor questions
  - Correct errors
- **Format**: Amendment number (A00001, A00002, etc.)

---

### PHASE C: AWARD DECISION

**Purpose**: Evaluate quotes/proposals, select awardee, document decision

**Key Documents**:

#### C01 - Abstract of Quotes
- **Format**: Excel spreadsheet comparing all quotes
- **Columns**:
  - Vendor name
  - Quote date
  - Line item pricing
  - Total evaluated price
  - IEE status (Yes/No)
  - Technical acceptability
  - Ranking
- **Purpose**: Side-by-side comparison for evaluation
- **Dependencies**: All vendor quotes received
- **Triggers**: Basis for award decision

#### C06 - Successful Quote
- **Content**: Selected vendor's complete quotation/proposal
- **Purpose**: Incorporated by reference into contract
- **Organization**: Full vendor response including technical and pricing

#### C04 - Unsuccessful Quotes
- **Content**: All non-selected quotations
- **Purpose**: Maintained for audit trail
- **Organization**: Separate folders or files per vendor

#### C15 - TEP Report (Technical Evaluation Panel)
- **Purpose**: Document technical evaluation process
- **Key Sections**:
  - Evaluation criteria
  - Technical evaluation scores
  - Panel member names and qualifications
  - Technical acceptability determination
  - Ranking methodology
  - Recommendations
- **Dependencies**: Requires evaluation criteria from solicitation
- **Triggers**: Supports award decision

#### C26 - Determination of Responsibility
- **Purpose**: Document that awardee is capable of performing
- **Key Assessments**:
  - Financial capability
  - Past performance record
  - Technical capability
  - Production capability
  - SAM.gov exclusions check
  - Business ethics/compliance
- **FAR Reference**: FAR 9.104 (Standards)
- **Dependencies**: Requires awardee information, SAM.gov check
- **Triggers**: Required before award

#### C34 - Pre-Award Internal Review
- **Purpose**: Comprehensive award decision documentation
- **Key Sections**:

**Competition Information**:
- Competitive procedures used
- Number of quotes received
- Evaluation method (LPTA, Best Value, etc.)

**Price Reasonableness Analysis**:
- Basis for price reasonableness (checkboxes):
  - ☐ Competitive quotations received
  - ☐ Market research conducted
  - ☐ Comparison to previous prices
  - ☐ Current price lists/catalogs
  - ☐ Comparison to related industry
  - ☐ Contracting Officer personal knowledge
  - ☐ Comparison to IGE
  - ☐ Other reasonable basis (explain)

**Award Decision**:
- Awardee name and DUNS/UEI
- Award price
- Rationale for selection
- Confirmation of all requirements met

**Approvals**:
- Prepared by (Contract Specialist)
- Approved by (Supervisor)
- Final approval (Contracting Officer)

- **Dependencies**: Requires Abstract, Quotes, TEP Report, Responsibility Check
- **Triggers**: Final gate before award; once signed, can issue contract

---

### PHASE D: AWARD

**Purpose**: Execute contract, notify contractor

**Key Documents**:

#### D01 - Final Award (SF1449)
- **Standard Form 1449**: Solicitation/Contract/Order for Commercial Items
- **Structure** (15-25 pages typical):

**Page 1-2: Contract Face Page**
- Block 1: Requisition number
- Block 2: Contract number
- Block 3: Award/effective date
- Block 4: Order number (if applicable)
- Block 5: Solicitation number
- Block 6: Solicitation issue date
- Block 7: Set-aside designation
- Block 8: Contractor information (Name, Address, DUNS/UEI)
- Block 9: Contractor POC
- Block 10: Delivery information
- Block 11: Line items

**Line Item Schedule**:
```
CLIN | Description | Quantity | Unit | Unit Price | Amount
0001 | [Item/Service Description] | XX | EA/HR | $XX.XX | $X,XXX.XX
0002 | [Option Year 1] | XX | EA/HR | $XX.XX | $X,XXX.XX
...
```

**Accounting Information**:
- Fund citation (G/L account strings)
- Cost center
- Project code
- Fiscal year
- Amount obligated by line

**Terms & Conditions** (Continuation Pages):
- FAR 52.212-4 incorporated by reference
- FAR 52.212-5 incorporated by reference
- DIAR clauses incorporated by reference
- Indian Affairs clauses (full text):
  - Notification of Contract Expiration
  - IEE Preference
  - Others as applicable
- Payment terms (Net 30 via IPP)
- Delivery/performance schedule
- Inspection & acceptance

**Signature Blocks**:
- Contractor acceptance (signature, date, name, title)
- Government acceptance (Contracting Officer signature, date)

**Attachments**:
- Attachment 1: SOW/PWS (incorporated by reference)
- Attachment 2: Wage Determination (if service contract)
- Attachment 3: [Other as applicable]

- **Critical Data Elements**:
  - **Contract Number**: Links all documents
  - **Period of Performance**: Exact start/end dates
  - **Award Amount**: Total contract value
  - **Set-Aside**: 100% ISBEE, 8(a), etc.
  - **NAICS**: Industry classification
  - **Payment Method**: IPP (Invoice Processing Platform)

- **Dependencies**: Requires C34 approval, successful quote, SOW
- **Triggers**: Legally binding contract; initiates performance

#### D01 - Award Email/Letter
- **Purpose**: Formal notification to contractor
- **Content**:
  - Contract number
  - Award amount
  - Period of performance
  - Next steps (insurance, bonds, etc.)
  - COR assignment (if applicable)
  - Invoicing instructions

---

### PHASE E: POST AWARD

**Purpose**: Administer contract, monitor performance

**Key Documents**:

#### E02 - COR Appointment Letter
- **Purpose**: Delegate monitoring authority to Contracting Officer Representative
- **Key Sections**:
  - COR name, title, office
  - Contract number(s)
  - Vendor name
  - Contract value
  - Effective date
  - Scope of COR authority:
    - ✓ Monitor technical performance
    - ✓ Verify deliverables
    - ✓ Approve/reject work
    - ✓ Communicate technical issues
    - ✗ Modify contract
    - ✗ Authorize additional work
    - ✗ Make payment decisions
  - COR responsibilities:
    - Maintain COR file
    - Monitor contractor performance
    - Review invoices for accuracy
    - Document deficiencies
    - Coordinate with CO on issues
- **Timing**: Issued immediately after award (within 5 days typical)
- **Dependencies**: Award executed (D01)
- **Triggers**: COR accepts appointment; begins monitoring

#### E03 - Award Letter (Post-Award)
- Alternative format for contractor notification

#### E## - Performance Reports
- Periodic reports on contractor performance
- Quality metrics
- Delivery timeliness
- Issue tracking

---

### PHASE F: MODIFICATIONS

**Purpose**: Document contract changes, exercise options, add funding

**Organization**: Separate folder per modification (P00001, P00002, etc.)

**Key Documents**:

#### F01 - SF30 (Modification Form)
- **Purpose**: Standard form for contract modifications
- **Key Sections**:
  - Modification number (P00001, P00002...)
  - Contract number (base)
  - Modification type:
    - Administrative (change POC, address, etc.)
    - Funding (add/decrease funds)
    - Scope (change requirements)
    - Option exercise
  - Description of change
  - Net change to contract value
  - New total contract value
  - Accounting information (if funding change)
  - Signatures (CO and contractor if bilateral)

#### F04 - D&F Exercise an Option
- **Purpose**: Justify exercising option period
- **FAR Requirements** (FAR 17.207(c) - checkboxes):
  1. ☐ Funds are available (PR number: _______)
  2. ☐ Requirement continues to fulfill existing need
  3. ☐ Exercise is most advantageous method
  4. ☐ Option was synopsized (or exempt under FAR 5.202)
  5. ☐ Contractor not on SAM exclusion list (checked: ______)
  6. ☐ Past performance considered (SAM review date: ______)
  7. ☐ Current performance is acceptable

**Determination Basis**:
- ☐ New solicitation would produce no better offer
- ☐ Market analysis shows option price is better value
- ☐ Time between award and exercise is short

- **Dependencies**: Requires PR for option year funding, performance assessment
- **Triggers**: Option exercise; creates modification

#### F02 - PR (for Modification)
- **Purpose**: Fund citation for modification funding changes
- **Content**: New funds or deobligations

#### F07 - Responsibility Determination (for Modification)
- **Purpose**: Re-verify contractor capability if material change
- **Timing**: Required for option exercises, scope changes

#### F08 - Mod Review and Approval
- **Purpose**: Internal approval routing for modification
- **Approvers**: Based on modification type and value

---

### PHASE L: CHECKLIST

**Purpose**: Verify completeness of contract file

#### L01 - Contract File Checklist
- **Format**: Excel spreadsheet
- **Structure**: Phase-by-phase checklist
- **Columns**:
  - Document name
  - Required (Yes/No)
  - Present (Yes/No/N/A)
  - Location (folder/file name)
  - Notes

**Typical Checklist Items**:

**Phase A:**
- ☐ A01 PR
- ☐ A02 IGE
- ☐ A04 SOW/PWS
- ☐ A14 Market Research
- ☐ A18 D&F (if applicable)
- ☐ A20 Acquisition Plan
- ☐ A22 BSR Approvals

**Phase B:**
- ☐ B08 Solicitation
- ☐ B10 SAM Posting
- ☐ B09 Amendments (if any)

**Phase C:**
- ☐ C01 Abstract of Quotes
- ☐ C06 Successful Quote
- ☐ C04 Unsuccessful Quotes
- ☐ C15 TEP Report
- ☐ C26 Responsibility Determination
- ☐ C34 Pre-Award Review

**Phase D:**
- ☐ D01 Final Award (SF1449)
- ☐ SOW Attachment
- ☐ Award Notice

**Phase E:**
- ☐ E02 COR Appointment

**Phase F (if applicable):**
- ☐ F01 SF30 per modification
- ☐ F04 D&F per option exercise

---

### PHASE Z: DRAFT DOCUMENTS

**Purpose**: Working files, vendor quotes, supporting materials

**Organization Patterns**:

**By Quote Round**:
```
Z - DRAFT DOCUMENTS/
  Quotes A0001/
    Vendor 1/
    Vendor 2/
    C01 Abstract A0001.xlsx
  Quotes Sol/
    Vendor 1/
    Vendor 2/
    C01 Abstract Final.xlsx
```

**By Document Type**:
```
Z - DRAFT DOCUMENTS/
  Draft SOW v1.docx
  Draft SOW v2.docx
  Draft Acquisition Plan.docx
  Market Research Notes.docx
  Vendor Correspondence/
  IEE Forms/
```

**Typical Contents**:
- Vendor quotations (before moving to C04/C06)
- Draft versions of planning documents
- Email correspondence with vendors
- IEE representation forms
- Green forms (environmental)
- Quote evaluation worksheets
- Meeting notes
- Alternative approaches considered

---

## Template Analysis

### Template Inventory Summary

**Total Templates**: 40+ templates across all phases

**By Phase**:
- Phase A: 20 templates (planning, justifications, estimates)
- Phase B: 5 templates (solicitations, amendments)
- Phase C: 2 templates (pre-award reviews)
- Phase D: 0 templates (use SF1449 standard form)
- Phase E: 1 template (COR letter)
- Phase F: 3 templates (modifications, option exercise)
- Phase L: 1 template (checklist)

### Fillable Field Conventions

**1. Placeholder Marking Styles**:
- `{text to insert}` - Main solicitation template
- `[INSERT text]` - Justification templates
- `______` - Signature lines and date fields
- `☐` - Checkboxes for selection
- `Red instructional text` - Temporary guidance (delete before submission)
- Dropdown fields - Predefined options

**2. Common Field Types**:

**Identification Block** (in most templates):
- PR/SOL/CONTRACT # [varies by phase]
- Control # (tracking number)
- Contracting Activity
  - BIA Regional/Central Office
  - Division
  - Customer Office

**Dates**:
- Requirement date / Delivery date
- Period of Performance (Start/End)
- Quote Due Date
- Award Date
- Option Period dates

**Financial**:
- Estimated value
- Base year cost
- Option year costs
- Total contract value
- Fund citations (G/L accounts)

**Classification**:
- NAICS code with size standard
- PSC (Product Service Code)
- Contract type (FFP, T&M, Cost-Plus)
- Set-aside designation

**People**:
- POC Name, Phone, Email
- CO Name and Signature
- COR Name and Office
- Approver names by level

**Narrative Sections**:
- Background
- Alternatives Considered
- Justification
- Impact if Not Approved
- Detailed Description of Requirement

### Template Dependencies

**Critical Sequence**:

```
REQUIRED FIRST:
A20 Acquisition Plan (establishes strategy)
  ↓
REQUIRES FOR CONTENT:
A02 IGE (cost baseline)
A14 Market Research (supplier analysis)
  ↓
BUILDS ON ABOVE:
A04 SOW (detailed specs)
  ↓
CONDITIONAL (if needed):
A15 Brand Name Justification
A16 JOFOC
A17 J&A
A18 D&F variants
  ↓
INCORPORATES ALL ABOVE:
B08 Solicitation
  ↓
EVALUATES RESPONSES:
C34 Pre-Award Review
  ↓
POST-AWARD:
E02 COR Appointment
  ↓
IF MODIFICATIONS:
F04 D&F Option Exercise
```

### Template Complexity Levels

**Level 1 - Simple** (5-10 fillable fields):
- A01 PR
- E02 COR Letter
- F08 Mod Review

**Level 2 - Moderate** (10-20 fillable fields):
- A14 Market Research
- A20 Acquisition Plan (SAP)
- C34 Pre-Award Review

**Level 3 - Complex** (20+ fillable fields):
- A02 IGE (Excel with formulas)
- A04 SOW (detailed specifications)
- B08 Solicitation (comprehensive)
- A16 JOFOC (extensive narrative)

**Level 4 - Expert** (40+ fields + calculations):
- A02 IGE with multi-year labor rates
- A20 Acquisition Plan (Formal >$7M)
- D01 SF1449 Award (assembled from multiple sources)

---

## Document Dependencies & Information Flow

### Primary Data Flow

```mermaid
graph TD
    A[User Requirement] --> B[A01 PR]
    B --> C[A02 IGE]
    B --> D[A14 Market Research]
    C --> E[A04 SOW]
    D --> E
    D --> F[A20 Acquisition Plan]
    E --> F
    C --> F
    F --> G{Justification Needed?}
    G -->|Brand Name| H[A15 Brand Name J]
    G -->|Sole Source| I[A16 JOFOC]
    G -->|SAP Sole| J[A17 J&A]
    G -->|Special Eval| K[A18 D&F]
    F --> L[B08 Solicitation]
    E --> L
    C --> L
    H --> L
    I --> L
    J --> L
    K --> L
    L --> M[SAM.gov Posting]
    M --> N[Vendor Quotes]
    N --> O[C01 Abstract]
    O --> P[C15 TEP Report]
    N --> P
    P --> Q[C26 Responsibility]
    O --> Q
    Q --> R[C34 Pre-Award Review]
    R --> S[D01 Award SF1449]
    S --> T[E02 COR Letter]
    S --> U[E03 Award Notice]
    T --> V[Performance Monitoring]
    V --> W{Modification?}
    W -->|Yes| X[F04 D&F + F01 SF30]
    X --> V
```

### Information Extraction Points

**From PR to IGE**:
- Requirement description → Line item descriptions
- Estimated budget → Cost baseline
- Delivery date → Performance period

**From IGE to SOW**:
- Line items → CLIN structure
- Quantities → Delivery schedule
- Cost elements → Scope definition

**From Market Research to Acquisition Plan**:
- Number of suppliers → Competition strategy
- IEE availability → Set-aside decision
- Pricing information → Cost reasonableness

**From Acquisition Plan to Solicitation**:
- Contract type → Terms & Conditions
- Evaluation method → Section 4 Instructions
- Set-aside → Section 1 designation
- Period of performance → Contract dates

**From Solicitation to Award**:
- Requirements → Incorporated into D01
- CLINs → Line Item Schedule
- Terms → Contract clauses
- Awardee quote → Pricing

**From Award to COR Letter**:
- Contract number → Reference
- Contractor name → Monitoring target
- SOW → Scope of COR authority

### Cross-Document Validation Rules

**Contract Number Consistency**:
- Must match across B08, C34, D01, E02, F01

**Cost Consistency**:
- IGE (A02) ≥ Award Amount (D01)
- Award Amount should be within 10-15% of IGE for reasonableness

**Date Consistency**:
- PR date ≤ Market Research date ≤ Acquisition Plan date
- Solicitation issue date ≤ SAM posting date
- Award date ≥ Quote due date + evaluation time

**Authority Consistency**:
- If A18 LPTA D&F present → Solicitation must state LPTA evaluation
- If A16 JOFOC present → Solicitation may be limited/sole source
- If set-aside in Acq Plan → Must appear in Solicitation and Award

**Signature Authority Consistency**:
- Approval levels in A20 must match dollar thresholds
- CO signature must appear on D01, C34, and modifications

---

## Compliance Requirements

### Buy Indian Act (BIA-Specific)

**Applicability**:
- All BIA acquisitions subject to Buy Indian Act
- Requires preference for Indian Economic Enterprises (IEEs)
- Set-aside: 100% ISBEE (Indian Small Business Economic Enterprise)

**Compliance Steps**:
1. Market research must document IEE availability
2. If ≥2 IEEs available → Mandatory set-aside
3. If <2 IEEs → Deviation required
4. Deviation documented in A22 BSR Deviation form
5. Deviation log maintained

**IEE Verification**:
- Contractor completes IEE Representation Form (Attachment 3 in solicitation)
- CO verifies with BIA Regional Offices
- Certificate must be current

### FAR Compliance Matrix

**By Dollar Threshold**:

| Amount | Designation | Key Requirements |
|--------|-------------|------------------|
| <$10,000 | Micro-purchase | Simplified documentation; seek competition |
| $10,000-$250,000 | SAP (Simplified Acquisition Procedures) | Market research; SAM posting; Acquisition Plan (SAP) |
| $250,000-$7M | Standard | Formal Acquisition Plan; approval one level above CO |
| $7M-$10M | Major | Formal Acquisition Plan; CCO approval; Competition Advocate |
| >$10M | Large | HCA approval; comprehensive planning |

**Competition Requirements** (FAR Part 6):

**Full and Open Competition** (default):
- SAM.gov posting: 15+ days
- Synopsis of award after selection
- Unrestricted bidding

**Exceptions** (require justification):
- **FAR 6.302-1**: Only one responsible source (most common for sole source)
- **FAR 6.302-2**: Unusual and compelling urgency
- **FAR 6.302-3**: Industrial mobilization
- **FAR 6.302-4**: International agreement
- **FAR 6.302-5**: Authorized by statute
- **FAR 6.302-6**: National security
- **FAR 6.302-7**: Public interest

**If exception used**: Requires A16 JOFOC or A17 J&A with detailed narrative justification

### Service Contract Requirements

**If labor services included**:

**1. Wage Determination** (FAR 22.10):
- Obtain from SAM.gov Wage Determinations
- Must be current (within 90 days of solicitation)
- Include as attachment to solicitation
- Incorporate into award

**2. Service Contract Labor Standards** (FAR 22.10):
- FAR 52.222-41 (Service Contract Labor Standards)
- FAR 52.222-42 (Statement of Equivalent Rates)
- FAR 52.222-43 (Fair Labor Standards Act)

**3. Contractor Performance Reporting**:
- CPARS (Contractor Performance Assessment Reporting System)
- Required for contracts >$150K

### Small Business Compliance

**Set-Aside Hierarchy** (applied in order):
1. 100% ISBEE (Buy Indian Act) - BIA specific
2. 8(a) (SBA Business Development)
3. HUBZone (Historically Underutilized Business Zone)
4. SDVOSB (Service-Disabled Veteran-Owned Small Business)
5. WOSB (Women-Owned Small Business)
6. Small Business Set-Aside
7. Unrestricted

**Small Business Clauses** (if set-aside):
- FAR 52.219-6 (Notice of Total Small Business Set-Aside)
- FAR 52.219-14 (Limitations on Subcontracting)
- FAR 52.219-28 (Post-Award Small Business Program Re-representation)

### Clauses Required in All Contracts

**Commercial Item Contracts** (most common):
- FAR 52.212-4 (Contract Terms and Conditions—Commercial Items)
- FAR 52.212-5 (Contract Terms and Conditions Required to Implement Statutes)
- FAR 52.204-19 (Incorporation by Reference)

**Payment**:
- FAR 52.232-40 (Providing Accelerated Payments to Small Business Subcontractors)
- Prompt Payment Act clauses

**Certifications**:
- FAR 52.204-7 (System for Award Management)
- FAR 52.209-5 (Representation Regarding Responsibility Matters)

**Indian Affairs Specific**:
- Notification of Contract Expiration
- IEE Preference clauses
- Buy Indian Act clauses

### Contract Type Selection (FAR 16)

**Firm-Fixed-Price (FFP)** - FAR 16.2:
- **Use when**: Requirements well-defined, risk assessable
- **Advantages**: Simplest, minimal admin
- **Example**: Supply purchases, routine services

**Time & Materials (T&M)** - FAR 16.601:
- **Use when**: Scope uncertain, duration uncertain
- **Requires**: D&F justification (A18)
- **Limitations**: Maximum contract value, surveillance
- **Example**: Repair services, IT support

**Cost-Plus-Fixed-Fee (CPFF)** - FAR 16.306:
- **Use when**: High uncertainty, R&D
- **Requires**: Detailed cost analysis, fee negotiation
- **Example**: Complex professional services

---

## Agent Architecture Recommendations

### Multi-Agent System Design

Based on the document analysis, the optimal architecture is a **coordinator-specialist model**:

```
┌─────────────────────────────────────┐
│   Master Acquisitions Officer Agent │
│         (Coordinator)                │
└──────────────┬──────────────────────┘
               │
       Delegates to ↓
               │
    ┌──────────┴────────┬───────────────┬─────────────┬──────────────┐
    ↓                   ↓               ↓             ↓              ↓
┌───────┐      ┌────────────┐  ┌──────────┐  ┌─────────┐  ┌──────────────┐
│Phase A│      │  Phase B   │  │ Phase C  │  │Phase D-F│  │  Compliance  │
│Agent  │      │   Agent    │  │  Agent   │  │ Agent   │  │    Agent     │
└───────┘      └────────────┘  └──────────┘  └─────────┘  └──────────────┘
    │                │              │             │               │
    ↓                ↓              ↓             ↓               ↓
┌────────────────────────────────────────────────────────────────────┐
│                   Document Generation Engine                       │
│         (Template filling, DOCX/XLSX/PDF generation)               │
└────────────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────────────┐
│                     RAG Knowledge System                           │
│         (Sample acquisitions + Templates + FAR rules)              │
└────────────────────────────────────────────────────────────────────┘
```

### Agent Responsibilities

#### Master Acquisitions Officer Agent

**Role**: Coordinator, intake, routing

**Responsibilities**:
1. Accept user requirement (natural language or structured)
2. Extract key parameters (What, Who, When, Where, Why, How Much)
3. Classify acquisition type (Micropurchase/SAP/Formal)
4. Determine current phase (A/B/C/D/E/F)
5. Route to appropriate specialist agent
6. Maintain acquisition state across workflow
7. Generate clarifying questions for missing information
8. Track document completion status

**Key Questions to Ask User**:
- What are you buying? (supplies/services/construction)
- Estimated cost?
- When do you need it? (delivery/performance date)
- Where delivered/performed?
- Any special requirements? (brand name, sole source, urgent)
- Who is the customer office?
- Do you have existing vendors in mind?

**Decision Logic**:
```python
if estimated_cost < 10000:
    acquisition_type = "Micropurchase"
    templates = ["A20 Micropurchase", "C34 Micropurchase"]
elif estimated_cost < 250000:
    acquisition_type = "SAP"
    templates = ["A20 SAP", "A02 IGE", "A04 SOW", "A14 Market Research", "B08 SAP", "C34 SAP"]
elif estimated_cost < 7000000:
    acquisition_type = "Standard"
    templates = ["A20 Formal", ...] # expanded list
else:
    acquisition_type = "Major"
    templates = ["A20 Formal", ...] # full formal process
```

#### Phase A Agent (Acquisition Planning)

**Role**: Create planning package (A01 through A22)

**Core Functions**:

**1. Purchase Requisition (A01)**:
```python
def generate_pr(requirement_description, estimated_cost, delivery_date, fund_citation, requesting_office):
    pr_data = {
        "description": requirement_description,
        "estimated_cost": estimated_cost,
        "delivery_date": delivery_date,
        "fund_citation": fund_citation,
        "requesting_office": requesting_office,
        "pr_date": today()
    }
    return fill_template("A01_PR.docx", pr_data)
```

**2. IGE Generation (A02)**:
```python
def generate_ige(requirement_type, line_items):
    if requirement_type == "supplies":
        template = "A02_IGE_Supplies.xlsx"
        for item in line_items:
            calculate_extended_price(item.quantity, item.unit_price)
    elif requirement_type == "services":
        template = "A02_IGE_BSS.xlsx"
        for labor_category in line_items:
            calculate_labor_cost(labor_category.hours, labor_category.rate, labor_category.burden)

    return fill_template(template, line_items)
```

**3. SOW Generation (A04)**:
```python
def generate_sow(requirement_details, market_research_findings):
    # Extract key information
    sow_data = {
        "customer_office": requirement_details.office,
        "technical_poc": requirement_details.poc,
        "description": requirement_details.description,
        "delivery_address": requirement_details.delivery_address,
        "delivery_date": requirement_details.delivery_date,
        "clins": requirement_details.line_items,
        "special_considerations": requirement_details.special_requirements
    }

    # Use RAG to find similar SOWs
    similar_sows = rag_retrieve(f"SOW for {requirement_details.description}", filters={"is_template": True})

    # Generate narrative sections using AI
    sow_data["detailed_requirements"] = generate_ai_content(
        f"Write detailed requirements for {requirement_details.description} based on these examples: {similar_sows}"
    )

    return fill_template("A04_SOW_Supplies.docx", sow_data)
```

**4. Market Research (A14)**:
```python
def generate_market_research(requirement, estimated_cost):
    # Determine NAICS code using AI + FAR knowledge
    naics_code = determine_naics(requirement.description)
    psc_code = determine_psc(requirement.description)

    # Search for IEE vendors
    iee_vendors = search_sam_gov(naics_code, iee=True, location="BIA regions")

    market_research_data = {
        "requirement": requirement.description,
        "naics_code": naics_code,
        "psc_code": psc_code,
        "estimated_cost": estimated_cost,
        "iee_vendors_found": len(iee_vendors),
        "iee_details": iee_vendors,
        "competition_assessment": assess_competition(len(iee_vendors)),
        "set_aside_recommendation": recommend_set_aside(len(iee_vendors))
    }

    return fill_template("A14_Market_Research_SAP.docx", market_research_data)
```

**5. Acquisition Plan (A20)**:
```python
def generate_acquisition_plan(requirement, ige, market_research):
    plan_type = determine_plan_type(ige.total_cost)

    plan_data = {
        "requirement_description": requirement.description,
        "naics_code": market_research.naics_code,
        "ige_base": ige.base_cost,
        "ige_total": ige.total_cost,
        "buy_indian_applicable": market_research.iee_vendors_found >= 2,
        "set_aside": market_research.set_aside_recommendation,
        "contract_type": recommend_contract_type(requirement.type),
        "evaluation_method": recommend_evaluation_method(requirement.complexity),
        "sam_posting": "Yes" if ige.total_cost > 10000 else "See Exemption",
        "approval_authorities": determine_approval_authorities(ige.total_cost)
    }

    template_name = f"A20_Acquisition_Plan_{plan_type}.docx"
    return fill_template(template_name, plan_data)
```

**6. Justification Generation (A15/A16/A17/A18)**:
```python
def generate_justifications(requirement, market_research, acquisition_plan):
    justifications = []

    # Brand Name Justification
    if requirement.brand_name_only:
        justifications.append(generate_brand_name_justification(requirement))

    # Sole Source Justification
    if market_research.vendors_found == 1:
        if acquisition_plan.estimated_cost < 250000:
            justifications.append(generate_ja_under_sat(requirement, market_research))
        else:
            justifications.append(generate_jofoc(requirement, market_research))

    # LPTA D&F
    if acquisition_plan.evaluation_method == "LPTA":
        justifications.append(generate_lpta_df(requirement))

    return justifications
```

**RAG Integration**:
```python
def enhance_with_rag(document_type, requirement_context):
    # Query similar documents
    similar_docs = rag_retrieve(
        query=f"{document_type} for {requirement_context}",
        filters={"category": document_type, "is_example": True},
        top_k=3
    )

    # Extract patterns and best practices
    patterns = extract_patterns(similar_docs)

    # Use patterns to guide generation
    return patterns
```

**Output**: Complete Phase A package (A01, A02, A04, A14, A20, A15/A16/A17/A18 if needed, A22)

#### Phase B Agent (Solicitation)

**Role**: Create and post solicitation

**Core Functions**:

**1. Solicitation Generation (B08)**:
```python
def generate_solicitation(phase_a_package):
    # Extract data from Phase A documents
    sow = phase_a_package.get_document("A04")
    ige = phase_a_package.get_document("A02")
    acq_plan = phase_a_package.get_document("A20")

    solicitation_data = {
        "award_type": acq_plan.contract_type,
        "set_aside": acq_plan.set_aside,
        "naics_code": acq_plan.naics_code,
        "period_of_performance": calculate_performance_period(sow.delivery_date),
        "delivery_address": sow.delivery_address,
        "poc_name": acq_plan.contracting_officer,
        "poc_email": get_co_email(acq_plan.contracting_officer),
        "quote_due_date": calculate_quote_due_date(sam_posting_date, 15),  # 15 days minimum
        "evaluation_method": acq_plan.evaluation_method,
        "sow_attachment": sow.filename,
        "line_items": ige.line_items
    }

    # Retrieve applicable FAR/DIAR clauses
    clauses = get_applicable_clauses(
        contract_type=acq_plan.contract_type,
        set_aside=acq_plan.set_aside,
        is_service_contract=sow.is_service
    )
    solicitation_data["clauses"] = clauses

    return fill_template("B08_Solicitation_SAP.docx", solicitation_data)
```

**2. SAM.gov Posting Automation**:
```python
def post_to_sam_gov(solicitation):
    posting_data = {
        "title": solicitation.title,
        "naics_code": solicitation.naics_code,
        "set_aside": solicitation.set_aside,
        "description": solicitation.description,
        "solicitation_number": solicitation.number,
        "response_date": solicitation.quote_due_date,
        "contact": solicitation.poc,
        "attachments": [solicitation.pdf, solicitation.sow_attachment]
    }

    # API call to SAM.gov (or manual posting instructions)
    posting_confirmation = sam_gov_api.post(posting_data)

    # Save confirmation as B10
    save_document("B10_SAM_Posting_Confirmation.pdf", posting_confirmation)

    return posting_confirmation
```

**3. Amendment Generation (B09)**:
```python
def generate_amendment(original_solicitation, changes):
    amendment_number = get_next_amendment_number(original_solicitation.number)

    amendment_data = {
        "solicitation_number": original_solicitation.number,
        "amendment_number": amendment_number,
        "changes_description": changes.description,
        "original_due_date": original_solicitation.quote_due_date,
        "new_due_date": changes.new_due_date if "due_date" in changes else original_solicitation.quote_due_date,
        "affected_sections": changes.affected_sections
    }

    return fill_template("B09_Amendment.docx", amendment_data)
```

**Output**: Complete Phase B package (B08, B10, B09 if amendments)

#### Phase C Agent (Award Decision)

**Role**: Evaluate quotes, document award decision

**Core Functions**:

**1. Abstract of Quotes Generation (C01)**:
```python
def generate_abstract_of_quotes(solicitation, received_quotes):
    abstract_data = []

    for quote in received_quotes:
        quote_analysis = {
            "vendor_name": quote.vendor_name,
            "quote_date": quote.date_received,
            "iee_status": quote.iee_representation,
            "technical_acceptability": evaluate_technical(quote, solicitation.requirements),
            "line_item_pricing": quote.pricing,
            "total_evaluated_price": calculate_evaluated_price(quote),
            "notes": quote.notes
        }
        abstract_data.append(quote_analysis)

    # Sort by evaluated price
    abstract_data.sort(key=lambda x: x["total_evaluated_price"])

    # Assign rankings
    for i, quote in enumerate(abstract_data):
        quote["rank"] = i + 1

    return fill_excel_template("C01_Abstract_of_Quotes.xlsx", abstract_data)
```

**2. Technical Evaluation (C15)**:
```python
def generate_tep_report(solicitation, quotes):
    evaluation_criteria = extract_evaluation_criteria(solicitation)

    tep_report_data = {
        "solicitation_number": solicitation.number,
        "evaluation_method": solicitation.evaluation_method,
        "evaluation_criteria": evaluation_criteria,
        "panel_members": get_tep_members(),
        "quotes_evaluated": []
    }

    for quote in quotes:
        quote_evaluation = {
            "vendor": quote.vendor_name,
            "technical_score": evaluate_technical_score(quote, evaluation_criteria),
            "acceptability": determine_acceptability(quote, solicitation.minimum_requirements),
            "strengths": identify_strengths(quote),
            "weaknesses": identify_weaknesses(quote),
            "recommendation": ""
        }
        tep_report_data["quotes_evaluated"].append(quote_evaluation)

    # Overall recommendation
    if solicitation.evaluation_method == "LPTA":
        tep_report_data["recommendation"] = "Award to lowest priced technically acceptable offer"
    else:
        tep_report_data["recommendation"] = "Award to best value offer"

    return fill_template("C15_TEP_Report.docx", tep_report_data)
```

**3. Responsibility Determination (C26)**:
```python
def generate_responsibility_determination(awardee):
    # Check SAM.gov
    sam_check = check_sam_exclusions(awardee.duns_uei)
    past_performance = get_past_performance(awardee.duns_uei)

    responsibility_data = {
        "contractor_name": awardee.name,
        "duns_uei": awardee.duns_uei,
        "sam_check_date": today(),
        "sam_exclusions": sam_check.exclusions,
        "financial_capability": assess_financial_capability(awardee),
        "past_performance": past_performance,
        "technical_capability": assess_technical_capability(awardee),
        "production_capability": assess_production_capability(awardee),
        "determination": "RESPONSIBLE" if all_criteria_met else "NOT RESPONSIBLE"
    }

    return fill_template("C26_Responsibility_Determination.docx", responsibility_data)
```

**4. Pre-Award Internal Review (C34)**:
```python
def generate_pre_award_review(solicitation, abstract, tep_report, responsibility_check, ige):
    awardee = get_successful_quote(abstract)

    # Price reasonableness analysis
    price_basis = []
    if abstract.num_competitive_quotes >= 2:
        price_basis.append("competitive_quotes")
    if abs(awardee.price - ige.estimated_cost) / ige.estimated_cost < 0.15:
        price_basis.append("comparison_to_ige")

    pre_award_data = {
        "requirement_title": solicitation.title,
        "pr_number": solicitation.pr_number,
        "solicitation_number": solicitation.number,
        "competitive_procedures": determine_competitive_procedures(solicitation),
        "evaluation_method": solicitation.evaluation_method,
        "abstract_included": True,
        "price_reasonableness_basis": price_basis,
        "awardee_name": awardee.vendor_name,
        "award_price": awardee.total_price,
        "justification": generate_award_justification(awardee, abstract, tep_report),
        "approvals": get_approval_signatures()
    }

    return fill_template("C34_Pre_Award_Review_SAP.docx", pre_award_data)
```

**Output**: Complete Phase C package (C01, C04, C06, C15, C26, C34)

#### Phase D-F Agent (Award & Modifications)

**Role**: Generate award documents, COR letter, handle modifications

**Core Functions**:

**1. Award Document (D01)**:
```python
def generate_award_document(solicitation, pre_award_review, successful_quote, sow):
    contract_number = generate_contract_number(solicitation.pr_number)

    award_data = {
        "contract_number": contract_number,
        "requisition_number": solicitation.pr_number,
        "solicitation_number": solicitation.number,
        "award_date": today(),
        "contractor_name": successful_quote.vendor_name,
        "contractor_address": successful_quote.address,
        "contractor_duns": successful_quote.duns_uei,
        "contractor_poc": successful_quote.poc,
        "delivery_address": sow.delivery_address,
        "line_items": successful_quote.line_items,
        "accounting_info": get_accounting_strings(solicitation.pr_number),
        "total_amount": successful_quote.total_price,
        "period_of_performance": calculate_performance_period(),
        "set_aside": solicitation.set_aside,
        "naics_code": solicitation.naics_code,
        "clauses": get_final_clauses(solicitation.contract_type),
        "attachments": [{"number": 1, "title": "Statement of Work", "filename": sow.filename}]
    }

    # Add wage determination if service contract
    if sow.is_service:
        wage_det = get_wage_determination(solicitation.naics_code, sow.location)
        award_data["attachments"].append({"number": 2, "title": "Wage Determination", "filename": wage_det.filename})

    return fill_template("D01_SF1449_Award.docx", award_data)
```

**2. COR Appointment (E02)**:
```python
def generate_cor_appointment(award, cor_nominee):
    cor_data = {
        "cor_name": cor_nominee.name,
        "cor_title": cor_nominee.title,
        "cor_office": cor_nominee.office,
        "co_name": award.contracting_officer,
        "contract_number": award.contract_number,
        "contract_title": award.title,
        "contract_value": award.total_amount,
        "vendor_name": award.contractor_name,
        "effective_date": award.award_date,
        "cor_responsibilities": get_standard_cor_responsibilities(),
        "cor_limitations": get_standard_cor_limitations()
    }

    return fill_template("E02_COR_Appointment.docx", cor_data)
```

**3. Modification (F01 + F04)**:
```python
def generate_modification(contract, modification_type, modification_details):
    mod_number = get_next_mod_number(contract.contract_number)

    if modification_type == "option_exercise":
        # Generate D&F for option exercise
        df_data = {
            "pr_number": modification_details.new_pr_number,
            "funds_available": True,
            "requirement_continues": True,
            "requirement_description": contract.sow_description,
            "most_advantageous": generate_most_advantageous_narrative(contract),
            "synopsized": contract.option_was_synopsized,
            "sam_exclusion_check_date": today(),
            "no_sam_exclusions": check_sam_exclusions(contract.contractor_duns),
            "past_performance_date": today(),
            "performance_acceptable": get_cor_performance_assessment(contract)
        }
        df_document = fill_template("F04_DF_Exercise_Option.docx", df_data)

    # Generate SF30
    mod_data = {
        "modification_number": mod_number,
        "contract_number": contract.contract_number,
        "modification_type": modification_type,
        "description": modification_details.description,
        "net_change": modification_details.amount_change,
        "new_total_value": contract.total_amount + modification_details.amount_change,
        "accounting_info": modification_details.accounting_strings if modification_details.amount_change != 0 else None,
        "signatures_required": determine_signatures_required(modification_type)
    }
    sf30_document = fill_template("F01_SF30.docx", mod_data)

    return {"SF30": sf30_document, "D&F": df_document if modification_type == "option_exercise" else None}
```

**Output**:
- Phase D: D01 (Award), E02 (COR Letter), E03 (Award Notice)
- Phase F: F01 (SF30), F04 (D&F if option), F08 (Mod Review)

#### Compliance Agent

**Role**: Validate compliance with FAR, DIAR, Buy Indian Act

**Core Functions**:

**1. Buy Indian Act Validation**:
```python
def validate_buy_indian_act(acquisition):
    # Check if Buy Indian Act applies
    if not acquisition.is_bia_funded:
        return {"compliant": True, "reason": "Not BIA-funded"}

    # Check IEE availability from market research
    market_research = acquisition.get_document("A14")
    iee_vendors_found = market_research.iee_vendors_found

    if iee_vendors_found >= 2:
        # Mandatory set-aside required
        if acquisition.set_aside != "100% ISBEE":
            return {
                "compliant": False,
                "issue": "Buy Indian Act requires 100% ISBEE set-aside when ≥2 IEE vendors available",
                "required_action": "Change set-aside to 100% ISBEE or document deviation"
            }
    elif iee_vendors_found < 2:
        # Deviation required
        deviation_doc = acquisition.get_document("A22_BSR_Deviation")
        if not deviation_doc:
            return {
                "compliant": False,
                "issue": "Buy Indian Act deviation required when <2 IEE vendors",
                "required_action": "Complete A22 BSR Deviation form"
            }

    return {"compliant": True}
```

**2. Dollar Threshold Validation**:
```python
def validate_dollar_thresholds(acquisition):
    estimated_cost = acquisition.ige.total_cost
    issues = []

    # Check approval authorities
    required_approvals = determine_approval_authorities(estimated_cost)
    actual_approvals = acquisition.acquisition_plan.approvals

    for required_approval in required_approvals:
        if required_approval not in actual_approvals:
            issues.append({
                "type": "missing_approval",
                "severity": "high",
                "description": f"Missing required approval: {required_approval}",
                "threshold": get_threshold_for_approval(required_approval)
            })

    # Check documentation requirements
    if estimated_cost >= 250000:
        if not acquisition.has_document("A20_Formal"):
            issues.append({
                "type": "missing_document",
                "severity": "high",
                "description": "Formal Acquisition Plan required for acquisitions ≥$250K"
            })

    # Check SAM posting duration
    if estimated_cost > 10000:
        solicitation = acquisition.get_document("B08")
        sam_posting = acquisition.get_document("B10")
        posting_duration = (solicitation.quote_due_date - sam_posting.posting_date).days

        if posting_duration < 15:
            if not acquisition.has_document("A18_DF_Posting_Less_30_Days"):
                issues.append({
                    "type": "missing_justification",
                    "severity": "high",
                    "description": f"Solicitation posted for {posting_duration} days (< 15 days required); D&F required"
                })

    return {"compliant": len(issues) == 0, "issues": issues}
```

**3. Competition Validation**:
```python
def validate_competition_requirements(acquisition):
    abstract = acquisition.get_document("C01")
    num_quotes = abstract.num_quotes_received

    issues = []

    # If only 1 or 0 quotes received
    if num_quotes < 2:
        # Check if justification present
        has_justification = (
            acquisition.has_document("A16_JOFOC") or
            acquisition.has_document("A17_JA")
        )

        if not has_justification:
            issues.append({
                "type": "insufficient_competition",
                "severity": "critical",
                "description": f"Only {num_quotes} quote(s) received; JOFOC or J&A required for sole source",
                "required_document": "A16 JOFOC or A17 J&A"
            })

    # Check if fair and reasonable opportunity provided
    solicitation = acquisition.get_document("B08")
    sam_posting = acquisition.get_document("B10")

    if not sam_posting and acquisition.ige.total_cost > 10000:
        # No SAM posting for >$10K acquisition
        issues.append({
            "type": "inadequate_notice",
            "severity": "critical",
            "description": "SAM.gov posting required for acquisitions >$10K",
            "required_action": "Post to SAM.gov or document exemption"
        })

    return {"compliant": len(issues) == 0, "issues": issues}
```

**4. Contract Type Validation**:
```python
def validate_contract_type(acquisition):
    contract_type = acquisition.acquisition_plan.contract_type
    issues = []

    # Time & Materials requires D&F
    if contract_type in ["T&M", "Labor Hour"]:
        if not acquisition.has_document("A18_DF_TM_Contract"):
            issues.append({
                "type": "missing_justification",
                "severity": "high",
                "description": "T&M contract type requires D&F justification per FAR 16.601",
                "required_document": "A18 D&F Use of T&M Contract Type"
            })

    # Cost-Plus contracts require detailed cost analysis
    if "Cost-Plus" in contract_type:
        if acquisition.ige.cost_breakdown_detail != "detailed":
            issues.append({
                "type": "insufficient_analysis",
                "severity": "medium",
                "description": "Cost-Plus contracts require detailed cost breakdown in IGE"
            })

    return {"compliant": len(issues) == 0, "issues": issues}
```

**5. Clause Validation**:
```python
def validate_required_clauses(acquisition):
    contract_type = acquisition.acquisition_plan.contract_type
    set_aside = acquisition.acquisition_plan.set_aside
    is_service = acquisition.sow.is_service

    required_clauses = []

    # Always required for commercial items
    required_clauses.extend([
        "FAR 52.212-4 (Contract Terms and Conditions)",
        "FAR 52.212-5 (Provisions)",
    ])

    # Service contract requirements
    if is_service:
        required_clauses.extend([
            "FAR 52.222-41 (Service Contract Labor Standards)",
            "FAR 52.222-42 (Statement of Equivalent Rates)",
        ])

        # Check for wage determination
        if not acquisition.has_document("Wage_Determination"):
            return {
                "compliant": False,
                "issue": "Service contract requires current wage determination",
                "required_action": "Obtain wage determination from SAM.gov"
            }

    # Small business set-aside clauses
    if "ISBEE" in set_aside or "8(a)" in set_aside or "Small Business" in set_aside:
        required_clauses.append("FAR 52.219-14 (Limitations on Subcontracting)")

    # Verify clauses in solicitation
    solicitation = acquisition.get_document("B08")
    missing_clauses = []
    for clause in required_clauses:
        if clause not in solicitation.clauses:
            missing_clauses.append(clause)

    return {
        "compliant": len(missing_clauses) == 0,
        "missing_clauses": missing_clauses
    }
```

**6. Checklist Generation (L01)**:
```python
def generate_contract_file_checklist(acquisition):
    checklist_items = []

    # Phase A requirements
    checklist_items.extend([
        {"phase": "A", "doc": "A01 PR", "required": True, "present": acquisition.has_document("A01")},
        {"phase": "A", "doc": "A02 IGE", "required": True, "present": acquisition.has_document("A02")},
        {"phase": "A", "doc": "A04 SOW", "required": True, "present": acquisition.has_document("A04")},
        {"phase": "A", "doc": "A14 Market Research", "required": acquisition.ige.total_cost > 10000, "present": acquisition.has_document("A14")},
        {"phase": "A", "doc": "A20 Acquisition Plan", "required": True, "present": acquisition.has_document("A20")},
    ])

    # Conditional Phase A requirements
    if acquisition.brand_name_only:
        checklist_items.append({"phase": "A", "doc": "A15 Brand Name Justification", "required": True, "present": acquisition.has_document("A15")})

    if acquisition.is_sole_source:
        checklist_items.append({"phase": "A", "doc": "A16 JOFOC or A17 J&A", "required": True, "present": acquisition.has_document("A16") or acquisition.has_document("A17")})

    # Phase B requirements
    checklist_items.extend([
        {"phase": "B", "doc": "B08 Solicitation", "required": True, "present": acquisition.has_document("B08")},
        {"phase": "B", "doc": "B10 SAM Posting", "required": acquisition.ige.total_cost > 10000, "present": acquisition.has_document("B10")},
    ])

    # Phase C requirements
    checklist_items.extend([
        {"phase": "C", "doc": "C01 Abstract of Quotes", "required": True, "present": acquisition.has_document("C01")},
        {"phase": "C", "doc": "C06 Successful Quote", "required": True, "present": acquisition.has_document("C06")},
        {"phase": "C", "doc": "C15 TEP Report", "required": acquisition.evaluation_method != "LPTA", "present": acquisition.has_document("C15")},
        {"phase": "C", "doc": "C26 Responsibility Determination", "required": True, "present": acquisition.has_document("C26")},
        {"phase": "C", "doc": "C34 Pre-Award Review", "required": True, "present": acquisition.has_document("C34")},
    ])

    # Phase D requirements
    checklist_items.extend([
        {"phase": "D", "doc": "D01 Final Award (SF1449)", "required": True, "present": acquisition.has_document("D01")},
        {"phase": "D", "doc": "Attachment 1 - SOW", "required": True, "present": True},  # Should be attached to D01
    ])

    # Phase E requirements
    checklist_items.extend([
        {"phase": "E", "doc": "E02 COR Appointment", "required": acquisition.ige.total_cost > 50000, "present": acquisition.has_document("E02")},
    ])

    # Calculate completeness
    required_items = [item for item in checklist_items if item["required"]]
    present_items = [item for item in required_items if item["present"]]
    completeness_percentage = (len(present_items) / len(required_items)) * 100 if required_items else 0

    return {
        "checklist": checklist_items,
        "completeness": completeness_percentage,
        "missing_required": [item["doc"] for item in required_items if not item["present"]]
    }
```

**Output**: Compliance report with pass/fail and actionable issues

---

## Validation Rules

### Phase Transition Gates

**A → B Transition** (Planning to Solicitation):
```python
def validate_phase_a_to_b_transition(acquisition):
    required_documents = ["A01", "A02", "A04", "A20"]
    if acquisition.ige.total_cost > 10000:
        required_documents.append("A14")

    missing_docs = [doc for doc in required_documents if not acquisition.has_document(doc)]

    if missing_docs:
        return {
            "can_transition": False,
            "reason": f"Missing required Phase A documents: {', '.join(missing_docs)}"
        }

    # Validate Buy Indian Act compliance
    buy_indian_check = validate_buy_indian_act(acquisition)
    if not buy_indian_check["compliant"]:
        return {
            "can_transition": False,
            "reason": buy_indian_check["issue"]
        }

    # Validate approvals
    acq_plan = acquisition.get_document("A20")
    required_approvals = determine_approval_authorities(acquisition.ige.total_cost)
    if not all(approval in acq_plan.approvals for approval in required_approvals):
        return {
            "can_transition": False,
            "reason": "Acquisition Plan missing required approvals"
        }

    return {"can_transition": True}
```

**B → C Transition** (Solicitation to Award Decision):
```python
def validate_phase_b_to_c_transition(acquisition):
    # Check solicitation posted
    if not acquisition.has_document("B10") and acquisition.ige.total_cost > 10000:
        return {
            "can_transition": False,
            "reason": "Solicitation must be posted to SAM.gov for acquisitions >$10K"
        }

    # Check minimum posting period elapsed
    solicitation = acquisition.get_document("B08")
    sam_posting = acquisition.get_document("B10")
    if sam_posting:
        posting_duration = (datetime.now() - sam_posting.posting_date).days
        if posting_duration < 15 and not acquisition.has_document("A18_DF_Posting_Less_30_Days"):
            return {
                "can_transition": False,
                "reason": "Solicitation must be posted for minimum 15 days (or D&F required for shorter period)"
            }

    # Check quotes received
    if not acquisition.has_quotes_received():
        return {
            "can_transition": False,
            "reason": "Cannot proceed to award decision without any quotes received"
        }

    return {"can_transition": True}
```

**C → D Transition** (Award Decision to Award):
```python
def validate_phase_c_to_d_transition(acquisition):
    required_docs = ["C01", "C06", "C26", "C34"]
    missing_docs = [doc for doc in required_docs if not acquisition.has_document(doc)]

    if missing_docs:
        return {
            "can_transition": False,
            "reason": f"Missing required Phase C documents: {', '.join(missing_docs)}"
        }

    # Check Pre-Award Review approved
    pre_award = acquisition.get_document("C34")
    if not pre_award.is_approved():
        return {
            "can_transition": False,
            "reason": "Pre-Award Internal Review must be approved by Contracting Officer"
        }

    # Check Responsibility Determination is favorable
    responsibility = acquisition.get_document("C26")
    if responsibility.determination != "RESPONSIBLE":
        return {
            "can_transition": False,
            "reason": "Contractor determined NOT RESPONSIBLE; cannot award"
        }

    # Check competition compliance
    competition_check = validate_competition_requirements(acquisition)
    if not competition_check["compliant"]:
        return {
            "can_transition": False,
            "reason": competition_check["issues"][0]["description"]
        }

    return {"can_transition": True}
```

### Data Consistency Rules

**Cost Consistency**:
```python
def validate_cost_consistency(acquisition):
    ige_total = acquisition.ige.total_cost
    award_amount = acquisition.award.total_amount if acquisition.award else None

    if award_amount:
        variance_percentage = abs(award_amount - ige_total) / ige_total * 100

        if variance_percentage > 15:
            return {
                "consistent": False,
                "warning": f"Award amount (${award_amount:,.2f}) varies {variance_percentage:.1f}% from IGE (${ige_total:,.2f})",
                "severity": "high" if variance_percentage > 25 else "medium",
                "required_action": "Document price reasonableness analysis in C34"
            }

    return {"consistent": True}
```

**Date Consistency**:
```python
def validate_date_consistency(acquisition):
    issues = []

    pr_date = acquisition.pr.date
    market_research_date = acquisition.market_research.date if acquisition.market_research else None
    acq_plan_date = acquisition.acquisition_plan.date
    solicitation_issue_date = acquisition.solicitation.issue_date if acquisition.solicitation else None
    award_date = acquisition.award.date if acquisition.award else None

    # Market research should be after PR
    if market_research_date and market_research_date < pr_date:
        issues.append("Market research date precedes PR date")

    # Acquisition plan should be after market research
    if market_research_date and acq_plan_date < market_research_date:
        issues.append("Acquisition plan date precedes market research date")

    # Solicitation should be after acquisition plan
    if solicitation_issue_date and solicitation_issue_date < acq_plan_date:
        issues.append("Solicitation issue date precedes acquisition plan date")

    # Award should be after solicitation
    if award_date and solicitation_issue_date and award_date < solicitation_issue_date:
        issues.append("Award date precedes solicitation issue date")

    return {"consistent": len(issues) == 0, "issues": issues}
```

**Contract Number Consistency**:
```python
def validate_contract_number_consistency(acquisition):
    # Extract contract number from all documents that reference it
    contract_numbers = []

    if acquisition.solicitation:
        contract_numbers.append(("B08 Solicitation", acquisition.solicitation.solicitation_number))

    if acquisition.pre_award_review:
        contract_numbers.append(("C34 Pre-Award", acquisition.pre_award_review.solicitation_number))

    if acquisition.award:
        contract_numbers.append(("D01 Award", acquisition.award.contract_number))

    if acquisition.cor_letter:
        contract_numbers.append(("E02 COR", acquisition.cor_letter.contract_number))

    # Check all match
    unique_numbers = set(num for _, num in contract_numbers)
    if len(unique_numbers) > 1:
        return {
            "consistent": False,
            "issue": "Contract/Solicitation number mismatch across documents",
            "details": contract_numbers
        }

    return {"consistent": True}
```

---

## FAR Knowledge Requirements

### Key FAR Parts for Agent Knowledge

**FAR Part 6 - Competition Requirements**:
- 6.101: Full and open competition required
- 6.102: Competitive procedures
- 6.302-1 through 6.302-7: Exceptions to competition (7 authorities)
- 6.304: Approval requirements for J&As

**FAR Part 8 - Required Sources**:
- 8.002: Priorities for satisfying requirements (GSA, Federal Prison Industries, etc.)
- 8.405-6: Limiting sources (J&A for limited sources under FSS)

**FAR Part 13 - Simplified Acquisition Procedures**:
- 13.003: Policy (micro-purchases, SAP thresholds)
- 13.106-1(b): Soliciting competition (brand name justification)
- 13.501: Special documentation requirements

**FAR Part 15 - Contracting by Negotiation**:
- 15.101-2: LPTA evaluation
- 15.305: Evaluation factors

**FAR Part 16 - Types of Contracts**:
- 16.2: Firm-Fixed-Price
- 16.3: Cost-Reimbursement
- 16.601: Time-and-Materials (requires D&F)

**FAR Part 17 - Special Contracting Methods**:
- 17.2: Options (17.207 - exercise requirements)
- 17.5: Interagency acquisitions

**FAR Part 19 - Small Business Programs**:
- 19.5: Set-asides for small business
- 19.8: Contracting with the SBA (8(a) program)

**FAR Part 22 - Labor Standards**:
- 22.10: Service Contract Labor Standards
- 22.1003: Applicability (contracts >$2,500 for services)

**FAR Part 52 - Solicitation Provisions and Contract Clauses**:
- 52.212-4: Contract Terms and Conditions—Commercial Items
- 52.212-5: Provisions for Commercial Items
- 52.219-6: Notice of Total Small Business Set-Aside
- 52.222-41: Service Contract Labor Standards
- Dozens of others

### FAR Rules to Encode

**1. Dollar Threshold Rules**:
```python
FAR_THRESHOLDS = {
    "micro_purchase": 10000,
    "sap_threshold": 250000,
    "formal_acquisition_plan": 7000000,
    "cco_approval": 7000000,
    "hca_approval": 10000000,
    "sam_posting_required": 10000,
    "service_contract_labor_standards": 2500
}
```

**2. Competition Rules**:
```python
def determine_competition_requirements(estimated_cost):
    if estimated_cost < FAR_THRESHOLDS["micro_purchase"]:
        return {
            "competition_required": "Seek competition to extent practicable",
            "posting_required": False,
            "justification_required": False
        }
    elif estimated_cost < FAR_THRESHOLDS["sap_threshold"]:
        return {
            "competition_required": "Full and open competition or SAP competition",
            "posting_required": True,
            "minimum_posting_days": 15,
            "justification_required": "If sole source"
        }
    else:
        return {
            "competition_required": "Full and open competition",
            "posting_required": True,
            "minimum_posting_days": 30,
            "justification_required": "If other than full and open"
        }
```

**3. Evaluation Method Rules**:
```python
def validate_lpta_use(requirement):
    """FAR 15.101-2 and McCain NDAA requirements for LPTA"""

    # LPTA is appropriate when:
    lpta_appropriate = (
        requirement.minimum_requirements_well_defined and
        requirement.minimal_value_exceeding_minimums and
        requirement.minimal_subjective_judgment and
        requirement.high_confidence_reviewing_proposals and
        requirement.lowest_price_reflects_total_cost
    )

    if lpta_appropriate:
        return {
            "appropriate": True,
            "requires_df": True,  # D&F required per McCain NDAA
            "df_template": "A18_DF_LPTA"
        }
    else:
        return {
            "appropriate": False,
            "recommended_method": "Best Value Trade-off",
            "reason": "LPTA not appropriate when evaluation requires subjective judgment or value beyond minimums"
        }
```

**4. Clause Selection Rules**:
```python
def get_applicable_clauses(contract_type, set_aside, is_service_contract):
    clauses = []

    # Base clauses for commercial items
    clauses.extend([
        {"number": "52.212-4", "title": "Contract Terms and Conditions—Commercial Items", "prescription": "FAR 12.301(b)(3)"},
        {"number": "52.212-5", "title": "Contract Terms and Conditions Required to Implement Statutes or Executive Orders", "prescription": "FAR 12.301(b)(4)"},
    ])

    # Service contract clauses
    if is_service_contract:
        clauses.extend([
            {"number": "52.222-41", "title": "Service Contract Labor Standards", "prescription": "FAR 22.1006"},
            {"number": "52.222-42", "title": "Statement of Equivalent Rates for Federal Hires", "prescription": "FAR 22.1006"},
            {"number": "52.222-43", "title": "Fair Labor Standards Act and Service Contract Labor Standards—Price Adjustment", "prescription": "FAR 22.1006"},
        ])

    # Small business set-aside clauses
    if set_aside in ["100% ISBEE", "8(a)", "Small Business", "HUBZone", "SDVOSB", "WOSB"]:
        clauses.append({"number": "52.219-14", "title": "Limitations on Subcontracting", "prescription": "FAR 19.507"})

    # Time & Materials clauses
    if contract_type in ["T&M", "Labor Hour"]:
        clauses.extend([
            {"number": "52.232-7", "title": "Payments under Time-and-Materials and Labor-Hour Contracts", "prescription": "FAR 16.307(e)"},
            {"number": "52.216-29", "title": "Time-and-Materials/Labor-Hour Proposal Requirements", "prescription": "FAR 16.601(e)(3)"},
        ])

    return clauses
```

**5. Approval Authority Rules**:
```python
def determine_approval_authorities(estimated_cost):
    """Returns list of required approval levels based on dollar thresholds"""

    approvals = ["Contracting Officer"]

    if estimated_cost >= 250000:
        approvals.append("One Level Above Contracting Officer")

    if estimated_cost >= 7000000:
        approvals.extend([
            "Chief of Contracting Office (CCO)",
            "Competition Advocate"
        ])

    if estimated_cost >= 10000000:
        approvals.append("Head of Contracting Activity (HCA)")

    return approvals
```

---

## Recommendations for RAG Enhancement

### Document Indexing Strategy

**Metadata Schema for Pinecone**:
```python
{
    "chunk_id": "uuid",
    "document_id": "uuid",
    "file_path": "path/to/file",
    "file_name": "A04 SOW - Fuel Purchase.docx",
    "phase": "A",  # A/B/C/D/E/F/L/Z
    "document_code": "A04",
    "document_type": "SOW",
    "acquisition_number": "140A0126P0002",
    "is_template": true/false,
    "is_sample": true/false,
    "is_guide": true/false,
    "requirement_type": "supplies",  # supplies/services/construction
    "contract_type": "FFP",  # FFP/T&M/Cost-Plus
    "estimated_value": 50000,
    "set_aside": "100% ISBEE",
    "naics_code": "324110",
    "text_preview": "first 500 chars",
    "chunk_index": 0
}
```

**Query Patterns for RAG**:

**1. Template Retrieval**:
```python
def get_template_for_requirement(requirement_type, document_type):
    query = f"Template for {document_type} for {requirement_type} purchase"
    filters = {
        "is_template": True,
        "document_type": document_type,
        "requirement_type": requirement_type
    }
    return rag_retrieve(query, filters, top_k=1)
```

**2. Example Retrieval**:
```python
def get_similar_acquisitions(requirement_description, estimated_cost):
    query = f"Acquisition for {requirement_description}"
    filters = {
        "is_sample": True,
        "estimated_value_min": estimated_cost * 0.5,
        "estimated_value_max": estimated_cost * 2.0
    }
    return rag_retrieve(query, filters, top_k=3)
```

**3. Clause Lookup**:
```python
def get_far_clause_text(clause_number):
    query = f"FAR {clause_number} full text"
    filters = {
        "document_type": "FAR",
        "is_guide": True
    }
    return rag_retrieve(query, filters, top_k=1)
```

**4. Justification Examples**:
```python
def get_justification_examples(justification_type, situation):
    query = f"{justification_type} justification for {situation}"
    filters = {
        "document_code": get_justification_code(justification_type),  # A15/A16/A17/A18
        "is_sample": True
    }
    return rag_retrieve(query, filters, top_k=2)
```

### Sample Queries for Training

Train and test the RAG system with these queries:

1. "How do I write a Statement of Work for fuel delivery?"
2. "What is required in an IGCE for supply purchases?"
3. "Show me examples of Brand Name Justifications"
4. "What clauses are required for service contracts?"
5. "How do I justify sole source under $250K?"
6. "What approval signatures are needed for $500K acquisition?"
7. "What documents are required in Phase A?"
8. "How long must a solicitation be posted on SAM.gov?"
9. "What is the process for exercising an option year?"
10. "When is LPTA evaluation appropriate?"

### Expected RAG Performance

**Success Metrics**:
- Precision: >85% (returned documents are relevant)
- Recall: >80% (finds relevant documents when they exist)
- Response Time: <2 seconds for query
- Context Length: 3,000-5,000 characters optimal for generation

---

## Implementation Recommendations

### Development Sequence

**Sprint 1-2: Core Infrastructure**
1. Template library setup (all 40+ templates indexed)
2. RAG system with sample acquisitions indexed
3. Master Agent with intake flow
4. Phase A Agent (basic)

**Sprint 3-4: Phase A Completion**
1. IGE generation (Excel manipulation)
2. SOW generation with AI content
3. Market Research automation
4. Justification generation (all types)
5. Acquisition Plan with approval routing

**Sprint 5-6: Phase B-C**
1. Solicitation generation
2. SAM.gov posting automation
3. Abstract of Quotes
4. Pre-Award Review

**Sprint 7-8: Award & Post-Award**
1. SF1449 Award generation
2. COR Letter
3. Modification generation

**Sprint 9-10: Compliance & Testing**
1. Compliance Agent
2. Validation rules
3. Checklist generation
4. End-to-end testing with real scenarios

### Testing Strategy

**Unit Tests**:
- Template filling with sample data
- FAR rule validation logic
- Data extraction from documents
- Clause selection logic

**Integration Tests**:
- Phase A complete package generation
- Phase transitions
- Cross-document data flow
- RAG retrieval accuracy

**End-to-End Tests**:
- **Test Case 1**: Fuel Purchase (Supplies, $50K, SAP)
- **Test Case 2**: IT Services (Services, $150K, T&M)
- **Test Case 3**: Construction (Services, $2M, FFP with options)
- **Test Case 4**: Sole Source (Supplies, $75K, Brand Name)
- **Test Case 5**: Option Exercise (Modification)

Each test case should:
1. Start with user requirement
2. Generate complete acquisition package
3. Validate all compliance rules
4. Verify document consistency
5. Check checklist completeness

### Key Success Factors

1. **Template Quality**: Ensure all templates have correct fillable fields mapped
2. **RAG Accuracy**: Train on diverse examples; validate retrieval quality
3. **FAR Knowledge**: Encode critical FAR rules correctly
4. **User Experience**: Ask right questions at right time; minimize user burden
5. **Compliance First**: Never generate non-compliant packages
6. **Audit Trail**: Every decision documented and traceable

---

## Appendices

### Appendix A: Document Code Reference

[See "Document Naming Conventions" section for complete list]

### Appendix B: FAR Citation Index

[See "FAR Knowledge Requirements" section for key FAR parts]

### Appendix C: Template Inventory

[See "Template Analysis" section for complete template list]

### Appendix D: Sample Acquisition File Structures

[See "Phase-by-Phase Analysis" section for detailed structures]

---

**END OF DOCUMENT**

*This document represents the comprehensive knowledge base for developing the BIA Acquisition Agent system. All insights are derived from analysis of actual BIA acquisition files and templates.*

*Version: 1.0 | Date: January 30, 2026 | Status: Ready for Agent Development*
