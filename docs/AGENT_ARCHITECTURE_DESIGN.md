# BIA Acquisition Agent - Detailed Architecture Design

**Version**: 2.0
**Date**: January 30, 2026
**Status**: Ready for Implementation

---

## Executive Summary

This document defines the multi-agent architecture for the BIA Acquisition AI Agent system, based on comprehensive analysis of BIA acquisition workflows, templates, and sample contract files. The architecture uses a **coordinator-specialist pattern** where a Master Agent orchestrates specialized phase-specific agents to automate the complete acquisition lifecycle.

**Key Innovation**: Phase-aware agents that understand document dependencies, FAR compliance requirements, and can generate complete, audit-ready acquisition packages.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Agent Definitions](#agent-definitions)
3. [Data Flow & State Management](#data-flow--state-management)
4. [RAG Integration Strategy](#rag-integration-strategy)
5. [Document Generation Engine](#document-generation-engine)
6. [Compliance Validation System](#compliance-validation-system)
7. [Implementation Roadmap](#implementation-roadmap)

---

## Architecture Overview

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│          (Web UI / Chat Interface / API)                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│              MASTER ACQUISITIONS OFFICER AGENT                  │
│  • Intake & Classification                                      │
│  • Workflow Orchestration                                       │
│  • State Management                                             │
│  • Question Generation                                          │
└────┬────────────────┬─────────────┬───────────────┬────────────┘
     │                │             │               │
     ↓                ↓             ↓               ↓
┌─────────┐   ┌───────────┐  ┌──────────┐   ┌───────────────┐
│ Phase A │   │ Phase B   │  │ Phase C  │   │  Phase D-F    │
│  Agent  │   │  Agent    │  │  Agent   │   │    Agent      │
│         │   │           │  │          │   │               │
│Planning │   │Solicit.   │  │Award Dec.│   │Award & Mods   │
└────┬────┘   └─────┬─────┘  └────┬─────┘   └───────┬───────┘
     │              │              │                  │
     └──────────────┴──────────────┴──────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                   COMPLIANCE AGENT                              │
│  • Buy Indian Act Validation                                    │
│  • FAR/DIAR Rule Enforcement                                    │
│  • Threshold Checking                                           │
│  • Clause Validation                                            │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│              DOCUMENT GENERATION ENGINE                         │
│  • Template Loading & Parsing                                   │
│  • Field Mapping & Extraction                                   │
│  • Content Generation (AI-assisted)                             │
│  • DOCX/XLSX/PDF Creation                                       │
│  • e-File Organization                                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                    RAG KNOWLEDGE SYSTEM                         │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐ │
│  │   Sample     │  Templates   │  FAR Rules   │  Training    │ │
│  │ Acquisitions │              │  & Clauses   │  Materials   │ │
│  └──────────────┴──────────────┴──────────────┴──────────────┘ │
│                     Pinecone Vector Store                       │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ↓
┌─────────────────────────────────────────────────────────────────┐
│                     DATA PERSISTENCE LAYER                      │
│  ┌─────────────────┬─────────────────┬─────────────────────┐   │
│  │   PostgreSQL    │    MongoDB      │      S3 Storage     │   │
│  │ (Structured)    │  (Documents)    │  (Files & e-Files)  │   │
│  └─────────────────┴─────────────────┴─────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Agent Interaction Flow

```
User Request
      │
      ↓
Master Agent: Intake
      │
      ├─> Extract: What, Who, When, Where, Why, How Much
      ├─> Classify: Micropurchase / SAP / Formal
      ├─> Determine: Current Phase
      ├─> Ask: Clarifying Questions
      │
      ↓
Master Agent: Delegate to Phase Agent
      │
      ↓
Phase Agent: Generate Documents
      │
      ├─> Query RAG for Examples & Guidance
      ├─> Extract Required Data
      ├─> Call Document Generation Engine
      ├─> Fill Templates
      ├─> Generate AI Content (narratives)
      │
      ↓
Compliance Agent: Validate
      │
      ├─> Check FAR Rules
      ├─> Validate Buy Indian Act
      ├─> Verify Thresholds
      ├─> Check Completeness
      │
      ↓
Master Agent: Return to User
      │
      ├─> Present Documents
      ├─> Show Compliance Status
      ├─> Request Missing Info (if any)
      ├─> Transition to Next Phase (if ready)
```

---

## Agent Definitions

### 1. Master Acquisitions Officer Agent

**File**: `backend/src/agents/master_agent.py`

**Role**: Coordinator and orchestrator for entire acquisition lifecycle

#### Responsibilities

1. **Requirement Intake**:
   - Accept user input (natural language or structured)
   - Extract key parameters using Claude
   - Classify acquisition type

2. **Workflow Orchestration**:
   - Determine current phase
   - Route to appropriate specialist agent
   - Manage phase transitions
   - Track overall progress

3. **Question Generation**:
   - Identify missing information
   - Generate contextual clarifying questions
   - Present options to user

4. **State Management**:
   - Maintain acquisition record in PostgreSQL
   - Track document completion status
   - Monitor compliance checkpoints

#### Key Methods

```python
class MasterAcquisitionsAgent:
    def __init__(self, claude_client, rag_system, db):
        self.claude = claude_client
        self.rag = rag_system
        self.db = db
        self.phase_agents = {
            "A": PhaseAAgent(claude_client, rag_system),
            "B": PhaseBAgent(claude_client, rag_system),
            "C": PhaseCAgent(claude_client, rag_system),
            "D-F": PhaseDFAgent(claude_client, rag_system)
        }
        self.compliance_agent = ComplianceAgent(rag_system)

    def process_requirement(self, user_input: str, acquisition_id: int = None):
        """
        Main entry point for processing user requests.

        Args:
            user_input: Natural language requirement or question
            acquisition_id: Existing acquisition ID (if continuing)

        Returns:
            Response dict with generated documents, questions, or status
        """
        # 1. Determine intent and context
        context = self._determine_context(user_input, acquisition_id)

        # 2. Extract structured data
        structured_data = self._extract_requirement_data(user_input, context)

        # 3. Identify missing information
        missing_info = self._identify_gaps(structured_data, context.phase)

        if missing_info:
            # Generate clarifying questions
            questions = self._generate_questions(missing_info)
            return {
                "status": "needs_clarification",
                "questions": questions,
                "context": context
            }

        # 4. Delegate to appropriate phase agent
        result = self._delegate_to_phase_agent(context.phase, structured_data)

        # 5. Validate compliance
        compliance_result = self.compliance_agent.validate(result)

        # 6. Prepare response
        return {
            "status": "success",
            "phase": context.phase,
            "documents": result.documents,
            "compliance": compliance_result,
            "next_steps": self._determine_next_steps(context.phase, compliance_result)
        }

    def _extract_requirement_data(self, user_input: str, context: dict):
        """
        Use Claude to extract structured data from natural language.
        """
        system_prompt = """You are an expert BIA acquisitions officer.
        Extract structured acquisition data from the user's requirement.
        Focus on: What (item/service), Who (customer), When (need date),
        Where (location), Why (purpose), How Much (estimated cost)."""

        extraction_prompt = f"""
        Extract acquisition parameters from this requirement:

        {user_input}

        Return JSON with these fields:
        {{
            "description": "brief description",
            "requirement_type": "supplies|services|construction",
            "estimated_cost": number or "unknown",
            "delivery_date": "date or unknown",
            "delivery_location": "address or unknown",
            "customer_office": "office name",
            "special_requirements": ["brand name", "sole source", "urgent", etc.],
            "confidence": 0.0-1.0
        }}
        """

        response = self.claude.generate_structured_output(
            prompt=extraction_prompt,
            system_prompt=system_prompt
        )

        return response

    def _generate_questions(self, missing_fields: list) -> list:
        """
        Generate contextual questions for missing information.
        """
        question_templates = {
            "estimated_cost": "What is the estimated cost for this requirement? (If unknown, provide your best guess)",
            "delivery_date": "When do you need this delivered or service performed?",
            "delivery_location": "Where should this be delivered or performed?",
            "customer_office": "Which office or division is this for?",
            "quantity": "What quantity do you need?",
            "brand_requirement": "Do you have a specific brand requirement? If yes, why is this brand necessary?",
            "incumbent_contractor": "Is there a current contractor performing this work? If yes, who?"
        }

        questions = []
        for field in missing_fields:
            if field in question_templates:
                questions.append({
                    "field": field,
                    "question": question_templates[field],
                    "required": self._is_field_required(field)
                })

        return questions

    def _delegate_to_phase_agent(self, phase: str, data: dict):
        """
        Route request to appropriate phase-specific agent.
        """
        agent = self.phase_agents.get(phase)
        if not agent:
            raise ValueError(f"No agent configured for phase {phase}")

        return agent.execute(data)

    def _determine_next_steps(self, current_phase: str, compliance_result: dict) -> list:
        """
        Determine what actions user should take next.
        """
        next_steps = []

        if not compliance_result["compliant"]:
            # Address compliance issues first
            for issue in compliance_result["issues"]:
                next_steps.append({
                    "action": "resolve_issue",
                    "description": issue["description"],
                    "severity": issue["severity"]
                })
        else:
            # Phase-specific next steps
            phase_transitions = {
                "A": "Review Phase A documents and approve to proceed to solicitation",
                "B": "Post solicitation to SAM.gov and wait for quotes",
                "C": "Evaluate quotes and proceed to award",
                "D-F": "Issue award to contractor and appoint COR"
            }

            next_steps.append({
                "action": "proceed",
                "description": phase_transitions.get(current_phase, "Continue to next phase")
            })

        return next_steps
```

#### Example Usage

```python
# Initialize Master Agent
master_agent = MasterAcquisitionsAgent(claude_client, rag_system, db)

# User provides requirement
user_input = """
We need to purchase diesel fuel for our vehicle fleet at the Navajo Regional Office.
Estimated need is 10,000 gallons per month for 12 months.
We need this contract to start by March 1, 2026.
Estimated total cost is around $40,000.
"""

# Process requirement
result = master_agent.process_requirement(user_input)

if result["status"] == "needs_clarification":
    # Present questions to user
    for q in result["questions"]:
        user_answer = present_question_to_user(q["question"])
        # Store answer and retry
else:
    # Documents generated successfully
    for doc in result["documents"]:
        display_document(doc)
```

---

### 2. Phase A Agent (Acquisition Planning)

**File**: `backend/src/agents/planning_agent.py`

**Role**: Generate complete Phase A acquisition planning package

#### Responsibilities

1. Generate Purchase Requisition (A01)
2. Create IGE/IGCE (A02) with cost calculations
3. Develop SOW/PWS (A04) with AI-generated content
4. Conduct Market Research (A14) using SAM.gov data
5. Generate Acquisition Plan (A20) with proper approvals
6. Create Justifications (A15/A16/A17/A18) when needed
7. Prepare BSR/Approvals (A22)

#### Implementation

```python
class PhaseAAgent:
    def __init__(self, claude_client, rag_system):
        self.claude = claude_client
        self.rag = rag_system
        self.doc_generator = DocumentGenerator()

    def execute(self, requirement_data: dict) -> dict:
        """
        Generate complete Phase A package.

        Returns:
            Dict containing all Phase A documents
        """
        documents = {}

        # 1. Purchase Requisition (A01)
        documents["A01_PR"] = self._generate_pr(requirement_data)

        # 2. Independent Government Estimate (A02)
        documents["A02_IGE"] = self._generate_ige(requirement_data)

        # 3. Statement of Work (A04)
        documents["A04_SOW"] = self._generate_sow(requirement_data)

        # 4. Market Research (A14)
        market_research = self._generate_market_research(requirement_data)
        documents["A14_Market_Research"] = market_research

        # 5. Acquisition Plan (A20)
        documents["A20_Acquisition_Plan"] = self._generate_acquisition_plan(
            requirement_data,
            documents["A02_IGE"],
            market_research
        )

        # 6. Justifications (conditional)
        justifications = self._generate_justifications(requirement_data, market_research)
        documents.update(justifications)

        # 7. BSR Approvals (A22)
        documents["A22_BSR"] = self._generate_bsr_approvals(requirement_data, market_research)

        return {
            "phase": "A",
            "documents": documents,
            "status": "complete"
        }

    def _generate_sow(self, requirement_data: dict) -> dict:
        """
        Generate Statement of Work with AI-assisted content.
        """
        # 1. Retrieve similar SOW examples from RAG
        similar_sows = self.rag.retrieve(
            query=f"Statement of Work for {requirement_data['description']}",
            filters={
                "phase": "A",
                "document_code": "A04",
                "requirement_type": requirement_data["requirement_type"],
                "is_sample": True
            },
            top_k=3
        )

        # 2. Use Claude to generate SOW content
        sow_content_prompt = f"""
        Generate a professional Statement of Work for the following requirement:

        Description: {requirement_data['description']}
        Type: {requirement_data['requirement_type']}
        Quantity: {requirement_data.get('quantity', 'TBD')}
        Delivery Location: {requirement_data['delivery_location']}
        Performance Period: {requirement_data['delivery_date']}

        Use these example SOWs as guidance for style and structure:

        {self._format_examples(similar_sows)}

        Include these sections:
        1. Scope of Work
        2. Detailed Requirements/Specifications
        3. Deliverables Schedule
        4. Quality Standards
        5. Contractor Responsibilities
        6. Government Responsibilities
        7. Invoicing Requirements

        Write in professional government contracting language.
        Be specific and measurable where possible.
        """

        ai_content = self.claude.generate_text(
            prompt=sow_content_prompt,
            system_prompt="You are an expert government contract writer specializing in Statements of Work."
        )

        # 3. Fill template with structured data + AI content
        sow_data = {
            "customer_region": requirement_data.get("customer_office", "TBD"),
            "customer_division": requirement_data.get("division", "TBD"),
            "technical_poc": requirement_data.get("poc_name", "TBD"),
            "description": requirement_data["description"],
            "detailed_requirements": ai_content,  # AI-generated section
            "delivery_address": requirement_data["delivery_location"],
            "delivery_date": requirement_data["delivery_date"],
            "clins": self._generate_clins(requirement_data),
            "special_considerations": requirement_data.get("special_requirements", [])
        }

        # 4. Generate DOCX from template
        sow_document = self.doc_generator.fill_template(
            template_name="A04_SOW_Supplies.docx",
            data=sow_data,
            output_filename=f"A04_SOW_{self._sanitize_filename(requirement_data['description'])}.docx"
        )

        return sow_document

    def _generate_ige(self, requirement_data: dict) -> dict:
        """
        Generate Independent Government Cost Estimate.
        """
        # Determine template based on requirement type
        if requirement_data["requirement_type"] == "supplies":
            template = "A02_IGE_Supplies.xlsx"
        else:
            template = "A02_IGE_BSS.xlsx"  # Base, Schedule, Staffing

        # Build line items
        line_items = []

        if requirement_data["requirement_type"] == "supplies":
            # For supplies: use market research for pricing
            market_prices = self._get_market_prices(requirement_data["description"])

            line_items.append({
                "clin": "0001",
                "description": requirement_data["description"],
                "quantity": requirement_data.get("quantity", 1),
                "unit": requirement_data.get("unit_of_measure", "EA"),
                "unit_price": market_prices.get("avg_price", 0),
                "extended_price": "=C*E"  # Formula for Excel
            })

            # Add option years if multi-year
            if requirement_data.get("option_years", 0) > 0:
                for year in range(1, requirement_data["option_years"] + 1):
                    escalated_price = market_prices.get("avg_price", 0) * (1.04 ** year)  # 4% escalation
                    line_items.append({
                        "clin": f"00{year+1}1",
                        "description": f"{requirement_data['description']} - Option Year {year}",
                        "quantity": requirement_data.get("quantity", 1),
                        "unit": requirement_data.get("unit_of_measure", "EA"),
                        "unit_price": escalated_price,
                        "extended_price": "=C*E"
                    })

        else:  # Services
            # For services: estimate labor hours and rates
            labor_estimate = self._estimate_labor(requirement_data)

            for labor_category in labor_estimate:
                line_items.append({
                    "labor_category": labor_category["category"],
                    "hours": labor_category["hours"],
                    "rate": labor_category["rate"],
                    "burden": labor_category["burden"],
                    "total": "=hours * rate * (1 + burden)"
                })

        # Generate Excel file
        ige_document = self.doc_generator.fill_excel_template(
            template_name=template,
            line_items=line_items,
            output_filename=f"A02_IGE_{self._sanitize_filename(requirement_data['description'])}.xlsx"
        )

        # Calculate total for use in Acquisition Plan
        total_cost = sum(item.get("extended_price", 0) for item in line_items if isinstance(item.get("extended_price"), (int, float)))
        ige_document["total_cost"] = total_cost

        return ige_document

    def _generate_market_research(self, requirement_data: dict) -> dict:
        """
        Generate Market Research document with IEE vendor search.
        """
        # 1. Determine NAICS code using Claude + FAR knowledge
        naics_determination_prompt = f"""
        Determine the most appropriate NAICS code for this requirement:

        Description: {requirement_data['description']}
        Type: {requirement_data['requirement_type']}

        Return JSON:
        {{
            "naics_code": "6-digit code",
            "naics_title": "NAICS title",
            "size_standard": "dollar amount or employee count",
            "rationale": "brief explanation"
        }}
        """

        naics_result = self.claude.generate_structured_output(naics_determination_prompt)

        # 2. Search SAM.gov for IEE vendors (simulated - would call actual SAM.gov API)
        iee_vendors = self._search_sam_gov(
            naics_code=naics_result["naics_code"],
            iee_only=True,
            location_preference="BIA regions"
        )

        # 3. Assess competition
        competition_assessment = {
            "num_iee_vendors": len(iee_vendors),
            "set_aside_recommendation": "100% ISBEE" if len(iee_vendors) >= 2 else "Unrestricted with IEE preference",
            "buy_indian_applicable": True,
            "deviation_required": len(iee_vendors) < 2
        }

        # 4. Fill template
        market_research_data = {
            "ia_acquisition_office": requirement_data.get("customer_office", "TBD"),
            "requirement_category": requirement_data["requirement_type"],
            "delivery_performance_dates": requirement_data["delivery_date"],
            "options": requirement_data.get("option_years", 0) > 0,
            "num_options": requirement_data.get("option_years", 0),
            "naics_code": naics_result["naics_code"],
            "naics_title": naics_result["naics_title"],
            "size_standard": naics_result["size_standard"],
            "psc_code": self._determine_psc(requirement_data["description"]),
            "ige_amount": requirement_data.get("estimated_cost", "TBD"),
            "detailed_description": requirement_data["description"],
            "iee_research_findings": self._format_iee_findings(iee_vendors),
            "competition_assessment": competition_assessment,
            "prepared_by": requirement_data.get("prepared_by", "System Generated")
        }

        market_research_doc = self.doc_generator.fill_template(
            template_name="A14_Market_Research_SAP.docx",
            data=market_research_data,
            output_filename="A14_Market_Research.docx"
        )

        # Attach metadata for use by other agents
        market_research_doc["metadata"] = {
            "naics_code": naics_result["naics_code"],
            "iee_vendors_found": len(iee_vendors),
            "set_aside_recommendation": competition_assessment["set_aside_recommendation"],
            "deviation_required": competition_assessment["deviation_required"]
        }

        return market_research_doc

    def _generate_acquisition_plan(self, requirement_data: dict, ige: dict, market_research: dict) -> dict:
        """
        Generate Acquisition Plan with appropriate approval routing.
        """
        # 1. Determine plan type based on cost
        total_cost = ige.get("total_cost", requirement_data.get("estimated_cost", 0))

        if total_cost < 10000:
            template = "A20_Acquisition_Plan_Micropurchase.docx"
        elif total_cost < 250000:
            template = "A20_Acquisition_Plan_SAP.docx"
        else:
            template = "A20_Acquisition_Plan_Formal.docx"

        # 2. Recommend contract type
        contract_type = self._recommend_contract_type(requirement_data)

        # 3. Recommend evaluation method
        evaluation_method = self._recommend_evaluation_method(requirement_data)

        # 4. Determine approval authorities
        approval_authorities = self._determine_approval_authorities(total_cost)

        # 5. Fill template
        acq_plan_data = {
            "ia_acquisition_office": requirement_data.get("customer_office", "TBD"),
            "requirement_category": requirement_data["requirement_type"],
            "delivery_performance_dates": requirement_data["delivery_date"],
            "options": requirement_data.get("option_years", 0) > 0,
            "naics_code": market_research["metadata"]["naics_code"],
            "size_standard": market_research["metadata"].get("size_standard", "TBD"),
            "psc_code": self._determine_psc(requirement_data["description"]),
            "ige_base": ige.get("base_cost", total_cost),
            "ige_total": total_cost,
            "detailed_description": requirement_data["description"],
            "buy_indian_applicable": True,
            "buy_indian_deviation": market_research["metadata"]["deviation_required"],
            "deviation_control_number": requirement_data.get("deviation_number", "TBD") if market_research["metadata"]["deviation_required"] else "N/A",
            "contract_type": contract_type,
            "set_aside": market_research["metadata"]["set_aside_recommendation"],
            "evaluation_method": evaluation_method,
            "sam_posting": "Yes" if total_cost > 10000 else "Exempt - Micropurchase",
            "approval_authorities": approval_authorities
        }

        acq_plan_doc = self.doc_generator.fill_template(
            template_name=template,
            data=acq_plan_data,
            output_filename="A20_Acquisition_Plan.docx"
        )

        return acq_plan_doc

    def _generate_justifications(self, requirement_data: dict, market_research: dict) -> dict:
        """
        Generate justification documents when needed.
        """
        justifications = {}

        # Brand Name Justification (A15)
        if "brand_name" in requirement_data.get("special_requirements", []):
            justifications["A15_Brand_Name"] = self._generate_brand_name_justification(requirement_data)

        # Sole Source Justification (A16 JOFOC or A17 J&A)
        if market_research["metadata"]["iee_vendors_found"] <= 1:
            if requirement_data.get("estimated_cost", 0) < 250000:
                justifications["A17_JA"] = self._generate_ja_under_sat(requirement_data, market_research)
            else:
                justifications["A16_JOFOC"] = self._generate_jofoc(requirement_data, market_research)

        # LPTA D&F (A18)
        if self._recommend_evaluation_method(requirement_data) == "LPTA":
            justifications["A18_DF_LPTA"] = self._generate_lpta_df(requirement_data)

        return justifications
```

---

### 3. Phase B Agent (Solicitation)

**File**: `backend/src/agents/solicitation_agent.py`

**Role**: Create and manage solicitation process

#### Implementation

```python
class PhaseBAgent:
    def __init__(self, claude_client, rag_system):
        self.claude = claude_client
        self.rag = rag_system
        self.doc_generator = DocumentGenerator()

    def execute(self, data: dict) -> dict:
        """
        Generate Phase B solicitation package.

        Requires Phase A documents as input.
        """
        phase_a_docs = data.get("phase_a_documents")
        if not phase_a_docs:
            raise ValueError("Phase A documents required to generate solicitation")

        documents = {}

        # 1. Main Solicitation (B08)
        documents["B08_Solicitation"] = self._generate_solicitation(phase_a_docs)

        # 2. SAM.gov Posting (B10)
        documents["B10_SAM_Posting"] = self._generate_sam_posting_instructions(documents["B08_Solicitation"])

        return {
            "phase": "B",
            "documents": documents,
            "status": "complete"
        }

    def _generate_solicitation(self, phase_a_docs: dict) -> dict:
        """
        Generate comprehensive solicitation document.
        """
        sow = phase_a_docs["A04_SOW"]
        ige = phase_a_docs["A02_IGE"]
        acq_plan = phase_a_docs["A20_Acquisition_Plan"]

        # 1. Get applicable FAR/DIAR clauses
        clauses = self._get_applicable_clauses(
            contract_type=acq_plan.get("contract_type"),
            set_aside=acq_plan.get("set_aside"),
            is_service_contract=sow.get("is_service", False)
        )

        # 2. Calculate quote due date (15 days from posting)
        quote_due_date = self._calculate_quote_due_date(days=15)

        # 3. Fill solicitation template
        solicitation_data = {
            "award_type": acq_plan.get("contract_type", "FFP"),
            "set_aside": acq_plan.get("set_aside", "Unrestricted"),
            "naics_code": acq_plan.get("naics_code"),
            "size_standard": acq_plan.get("size_standard"),
            "period_of_performance": self._calculate_performance_period(sow),
            "delivery_address": sow.get("delivery_address"),
            "poc_name": acq_plan.get("contracting_officer", "TBD"),
            "poc_email": self._get_co_email(acq_plan.get("contracting_officer")),
            "poc_phone": self._get_co_phone(acq_plan.get("contracting_officer")),
            "quote_due_date": quote_due_date,
            "evaluation_method": acq_plan.get("evaluation_method", "LPTA"),
            "line_items": ige.get("line_items", []),
            "clauses": clauses,
            "sow_attachment_reference": "Attachment 1 - Statement of Work"
        }

        solicitation_doc = self.doc_generator.fill_template(
            template_name="B08_Solicitation_SAP.docx",
            data=solicitation_data,
            output_filename="B08_Solicitation.docx"
        )

        return solicitation_doc
```

---

### 4. Phase C Agent (Award Decision)

**File**: `backend/src/agents/award_decision_agent.py`

**Role**: Evaluate quotes and document award decision

#### Implementation

```python
class PhaseCAgent:
    def __init__(self, claude_client, rag_system):
        self.claude = claude_client
        self.rag = rag_system
        self.doc_generator = DocumentGenerator()

    def execute(self, data: dict) -> dict:
        """
        Generate Phase C award decision package.

        Requires Phase A/B documents and vendor quotes as input.
        """
        quotes = data.get("vendor_quotes", [])
        if not quotes:
            raise ValueError("Vendor quotes required for award decision")

        phase_ab_docs = data.get("previous_phase_documents")

        documents = {}

        # 1. Abstract of Quotes (C01)
        abstract = self._generate_abstract_of_quotes(quotes, phase_ab_docs)
        documents["C01_Abstract"] = abstract

        # 2. TEP Report (C15) if not LPTA
        if phase_ab_docs["A20_Acquisition_Plan"].get("evaluation_method") != "LPTA":
            documents["C15_TEP_Report"] = self._generate_tep_report(quotes, phase_ab_docs)

        # 3. Responsibility Determination (C26)
        awardee = abstract["recommended_awardee"]
        documents["C26_Responsibility"] = self._generate_responsibility_determination(awardee)

        # 4. Pre-Award Internal Review (C34)
        documents["C34_Pre_Award"] = self._generate_pre_award_review(
            abstract, phase_ab_docs
        )

        # 5. Store unsuccessful and successful quotes
        documents["C04_Unsuccessful_Quotes"] = [q for q in quotes if q != awardee]
        documents["C06_Successful_Quote"] = awardee

        return {
            "phase": "C",
            "documents": documents,
            "status": "complete"
        }

    def _generate_abstract_of_quotes(self, quotes: list, phase_ab_docs: dict) -> dict:
        """
        Create Excel spreadsheet comparing all quotes.
        """
        ige = phase_ab_docs["A02_IGE"]
        solicitation = phase_ab_docs["B08_Solicitation"]

        # Build comparison data
        comparison_data = []
        for quote in quotes:
            comparison_data.append({
                "vendor_name": quote["vendor_name"],
                "duns_uei": quote.get("duns_uei"),
                "iee_status": quote.get("iee_certified", False),
                "quote_date": quote["date_received"],
                "line_item_pricing": quote["pricing"],
                "total_price": sum(quote["pricing"].values()),
                "technical_acceptable": self._evaluate_technical_acceptability(quote, solicitation),
                "notes": quote.get("notes", "")
            })

        # Sort by price (LPTA)
        comparison_data.sort(key=lambda x: x["total_price"])

        # Assign rankings
        for i, quote_data in enumerate(comparison_data):
            quote_data["rank"] = i + 1

        # Determine recommended awardee
        for quote_data in comparison_data:
            if quote_data["technical_acceptable"] and quote_data["rank"] == 1:
                recommended_awardee = quote_data
                break

        # Generate Excel
        abstract_doc = self.doc_generator.fill_excel_template(
            template_name="C01_Abstract_of_Quotes.xlsx",
            comparison_data=comparison_data,
            output_filename="C01_Abstract_of_Quotes.xlsx"
        )

        abstract_doc["recommended_awardee"] = recommended_awardee
        abstract_doc["num_quotes"] = len(quotes)

        return abstract_doc
```

---

### 5. Phase D-F Agent (Award & Modifications)

**File**: `backend/src/agents/award_modifications_agent.py`

**Role**: Generate award documents and handle modifications

#### Implementation

```python
class PhaseDFAgent:
    def __init__(self, claude_client, rag_system):
        self.claude = claude_client
        self.rag = rag_system
        self.doc_generator = DocumentGenerator()

    def execute(self, data: dict) -> dict:
        """
        Generate award or modification documents.
        """
        action_type = data.get("action_type")  # "award" or "modification"

        if action_type == "award":
            return self._generate_award_package(data)
        elif action_type == "modification":
            return self._generate_modification_package(data)
        else:
            raise ValueError(f"Unknown action type: {action_type}")

    def _generate_award_package(self, data: dict) -> dict:
        """
        Generate Phase D award package.
        """
        phase_abc_docs = data.get("previous_phase_documents")

        documents = {}

        # 1. Final Award (D01) - SF1449
        documents["D01_Award"] = self._generate_sf1449_award(phase_abc_docs)

        # 2. COR Appointment Letter (E02)
        documents["E02_COR"] = self._generate_cor_appointment(
            documents["D01_Award"],
            data.get("cor_nominee")
        )

        # 3. Award Notice (E03)
        documents["E03_Award_Notice"] = self._generate_award_notice(
            documents["D01_Award"]
        )

        return {
            "phase": "D-F",
            "documents": documents,
            "status": "complete"
        }

    def _generate_sf1449_award(self, phase_abc_docs: dict) -> dict:
        """
        Generate SF1449 Contract Award document.
        """
        solicitation = phase_abc_docs["B08_Solicitation"]
        pre_award = phase_abc_docs["C34_Pre_Award"]
        successful_quote = phase_abc_docs["C06_Successful_Quote"]
        sow = phase_abc_docs["A04_SOW"]

        # Generate contract number
        pr_number = phase_abc_docs["A01_PR"]["pr_number"]
        contract_number = self._generate_contract_number(pr_number)

        # Build SF1449 data
        award_data = {
            "contract_number": contract_number,
            "requisition_number": pr_number,
            "solicitation_number": solicitation["solicitation_number"],
            "award_date": self._today(),
            "contractor_name": successful_quote["vendor_name"],
            "contractor_address": successful_quote["address"],
            "contractor_duns": successful_quote["duns_uei"],
            "contractor_poc": successful_quote["poc"],
            "delivery_address": sow["delivery_address"],
            "line_items": successful_quote["pricing"],
            "total_amount": pre_award["award_price"],
            "period_of_performance": solicitation["period_of_performance"],
            "set_aside": solicitation["set_aside"],
            "naics_code": solicitation["naics_code"],
            "payment_terms": "Net 30 via Invoice Processing Platform (IPP)",
            "accounting_info": self._get_accounting_strings(pr_number),
            "clauses": solicitation["clauses"],
            "attachments": [
                {"number": 1, "title": "Statement of Work", "reference": "A04_SOW"}
            ]
        }

        # Add wage determination if service contract
        if sow.get("is_service"):
            wage_det = self._get_wage_determination(solicitation["naics_code"])
            award_data["attachments"].append({
                "number": 2,
                "title": "Wage Determination",
                "reference": wage_det["filename"]
            })

        award_doc = self.doc_generator.fill_template(
            template_name="D01_SF1449_Award.docx",
            data=award_data,
            output_filename=f"D01_Award_{contract_number}.docx"
        )

        return award_doc
```

---

### 6. Compliance Agent

**File**: `backend/src/agents/compliance_agent.py`

**Role**: Validate acquisition compliance with FAR, DIAR, Buy Indian Act

#### Implementation

```python
class ComplianceAgent:
    def __init__(self, rag_system):
        self.rag = rag_system
        self.far_rules = FARRuleEngine()

    def validate(self, acquisition_data: dict) -> dict:
        """
        Comprehensive compliance validation.

        Returns:
            Dict with compliance status and any issues found
        """
        issues = []

        # 1. Buy Indian Act Validation
        buy_indian_issues = self._validate_buy_indian_act(acquisition_data)
        issues.extend(buy_indian_issues)

        # 2. Dollar Threshold Validation
        threshold_issues = self._validate_dollar_thresholds(acquisition_data)
        issues.extend(threshold_issues)

        # 3. Competition Validation
        competition_issues = self._validate_competition(acquisition_data)
        issues.extend(competition_issues)

        # 4. Contract Type Validation
        contract_type_issues = self._validate_contract_type(acquisition_data)
        issues.extend(contract_type_issues)

        # 5. Clause Validation
        clause_issues = self._validate_required_clauses(acquisition_data)
        issues.extend(clause_issues)

        # 6. Document Completeness
        completeness_issues = self._validate_document_completeness(acquisition_data)
        issues.extend(completeness_issues)

        # Categorize by severity
        critical_issues = [i for i in issues if i["severity"] == "critical"]
        high_issues = [i for i in issues if i["severity"] == "high"]
        medium_issues = [i for i in issues if i["severity"] == "medium"]

        return {
            "compliant": len(critical_issues) == 0 and len(high_issues) == 0,
            "issues": issues,
            "summary": {
                "critical": len(critical_issues),
                "high": len(high_issues),
                "medium": len(medium_issues),
                "total": len(issues)
            }
        }

    def _validate_buy_indian_act(self, acquisition_data: dict) -> list:
        """
        Validate Buy Indian Act compliance.
        """
        issues = []

        market_research = acquisition_data.get("A14_Market_Research")
        if not market_research:
            return issues  # Can't validate without market research

        iee_vendors_found = market_research.get("metadata", {}).get("iee_vendors_found", 0)
        set_aside = acquisition_data.get("A20_Acquisition_Plan", {}).get("set_aside")

        # Rule: If ≥2 IEE vendors available, must set aside for ISBEE
        if iee_vendors_found >= 2:
            if set_aside != "100% ISBEE":
                issues.append({
                    "type": "buy_indian_violation",
                    "severity": "critical",
                    "description": f"Buy Indian Act requires 100% ISBEE set-aside when ≥2 IEE vendors available (found {iee_vendors_found})",
                    "required_action": "Change set-aside to 100% ISBEE in Acquisition Plan",
                    "far_reference": "25 CFR 84"
                })

        # Rule: If <2 IEE vendors, deviation required
        elif iee_vendors_found < 2:
            deviation_doc = acquisition_data.get("A22_BSR_Deviation")
            if not deviation_doc:
                issues.append({
                    "type": "missing_deviation",
                    "severity": "high",
                    "description": f"Buy Indian Act deviation required when <2 IEE vendors (found {iee_vendors_found})",
                    "required_action": "Complete A22 BSR Deviation form and obtain approval",
                    "far_reference": "25 CFR 84"
                })

        return issues
```

---

## Document Generation Engine

**File**: `backend/src/generation/document_generator.py`

### Core Capabilities

1. **DOCX Template Filling** (python-docx)
2. **Excel Manipulation** (openpyxl)
3. **PDF Generation** (reportlab or DOCX→PDF conversion)
4. **AI Content Generation** (Claude for narratives)
5. **e-File Organization** (S3 structure creation)

### Implementation

```python
class DocumentGenerator:
    def __init__(self, claude_client, template_dir: str):
        self.claude = claude_client
        self.template_dir = Path(template_dir)

    def fill_template(self, template_name: str, data: dict, output_filename: str) -> dict:
        """
        Fill DOCX template with provided data.
        """
        template_path = self.template_dir / template_name
        doc = docx.Document(template_path)

        # 1. Replace placeholders in paragraphs
        for paragraph in doc.paragraphs:
            for key, value in data.items():
                placeholder = f"{{{key}}}"
                if placeholder in paragraph.text:
                    paragraph.text = paragraph.text.replace(placeholder, str(value))

        # 2. Replace placeholders in tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for key, value in data.items():
                        placeholder = f"{{{key}}}"
                        if placeholder in cell.text:
                            cell.text = cell.text.replace(placeholder, str(value))

        # 3. Save to output
        output_path = self.template_dir.parent / "generated" / output_filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output_path)

        return {
            "filename": output_filename,
            "path": str(output_path),
            "size": output_path.stat().st_size
        }

    def fill_excel_template(self, template_name: str, line_items: list, output_filename: str) -> dict:
        """
        Fill Excel template with line items and formulas.
        """
        template_path = self.template_dir / template_name
        wb = openpyxl.load_workbook(template_path)
        ws = wb.active

        # Find the starting row for line items (usually row 5-10)
        start_row = self._find_line_item_start_row(ws)

        # Insert line items
        for i, item in enumerate(line_items):
            row_num = start_row + i
            ws[f"A{row_num}"] = item.get("clin", "")
            ws[f"B{row_num}"] = item.get("description", "")
            ws[f"C{row_num}"] = item.get("quantity", 0)
            ws[f"D{row_num}"] = item.get("unit", "EA")
            ws[f"E{row_num}"] = item.get("unit_price", 0)
            ws[f"F{row_num}"] = f"=C{row_num}*E{row_num}"  # Extended price formula

        # Calculate totals
        total_row = start_row + len(line_items) + 1
        ws[f"F{total_row}"] = f"=SUM(F{start_row}:F{start_row + len(line_items) - 1})"

        # Save
        output_path = self.template_dir.parent / "generated" / output_filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(output_path)

        return {
            "filename": output_filename,
            "path": str(output_path),
            "size": output_path.stat().st_size,
            "total_cost": ws[f"F{total_row}"].value
        }
```

---

## Implementation Roadmap

### Phase 1: Core Infrastructure (Weeks 1-2)
- Set up project structure
- Implement Master Agent skeleton
- Create Phase A Agent basic structure
- Template library setup
- Document Generator for DOCX

**Deliverable**: Working intake flow + basic Phase A document generation

### Phase 2: Phase A Complete (Weeks 3-4)
- Complete all Phase A documents (A01-A22)
- Excel IGE generation
- AI-powered SOW generation
- Market research with NAICS determination
- Justification generation

**Deliverable**: Complete Phase A package generation

### Phase 3: Phases B-C (Weeks 5-6)
- Phase B Agent (solicitation generation)
- Phase C Agent (award decision)
- Abstract of Quotes (Excel)
- Pre-Award Review

**Deliverable**: End-to-end through award decision

### Phase 4: Award & Compliance (Weeks 7-8)
- Phase D-F Agent (award + modifications)
- SF1449 generation
- COR Letter
- Compliance Agent with all validation rules

**Deliverable**: Complete lifecycle + compliance validation

### Phase 5: Testing & Refinement (Weeks 9-10)
- End-to-end testing with Fuel Purchase test case
- Bug fixes and refinements
- Performance optimization
- Documentation

**Deliverable**: Production-ready system

---

## Summary

This architecture provides a **robust, scalable, and compliant** AI agent system for automating BIA acquisitions. Key innovations:

1. **Phase-aware agents** that understand document dependencies
2. **Compliance-first approach** with built-in validation
3. **Template-driven generation** reducing hallucination risk
4. **RAG-enhanced content** using actual BIA examples
5. **Modular design** allowing incremental development and testing

The system is designed to handle the **Fuel Purchase test case** and can be extended to support all acquisition types across the complete lifecycle.

---

**END OF ARCHITECTURE DOCUMENT**

*Ready for implementation based on insights from sample acquisitions and templates.*
