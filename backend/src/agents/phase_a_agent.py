"""Phase A Agent - Acquisition Planning."""

import logging
from typing import Any, Dict, List, Optional
from pathlib import Path

from src.agents.base_agent import BaseAgent
from src.utils.anthropic_client import claude_client
from src.knowledge.retrieval import rag_retriever
from src.generation.rag_content_generator import rag_content_generator
from src.intake.intake_orchestrator import intake_orchestrator
from src.intake.multi_user_collector import multi_user_collector

logger = logging.getLogger(__name__)


class PhaseAAgent(BaseAgent):
    """
    Phase A Agent - Handles acquisition planning (pre-solicitation).

    Responsibilities:
    - Generate acquisition plan (A20)
    - Create IGE/cost estimate (A02)
    - Develop market research (A14)
    - Create SOW/PWS (A04)
    - Generate PR (A01)
    - Complete screening form (A18)
    - Coordinate all Phase A documents
    """

    # Phase A required documents
    REQUIRED_DOCUMENTS = {
        "A01": {"name": "Purchase Requisition (PR)", "priority": 1},
        "A02": {"name": "Independent Government Estimate (IGE)", "priority": 2},
        "A04": {"name": "Statement of Work (SOW)", "priority": 3},
        "A14": {"name": "Market Research", "priority": 4},
        "A18": {"name": "DI-1886 Acquisition Screening Form", "priority": 5},
        "A20": {"name": "Acquisition Plan", "priority": 6},
        "A22": {"name": "Buy Indian Deviation (if applicable)", "priority": 7},
    }

    def __init__(self):
        super().__init__("PhaseAAgent")
        self.claude = claude_client
        self.retriever = rag_retriever
        self.rag_generator = rag_content_generator
        self.intake_orchestrator = intake_orchestrator

    def process_from_intake(self, acquisition_id: str) -> Dict[str, Any]:
        """
        Process Phase A using complete data from intake system.

        This is the RECOMMENDED way to start Phase A - ensures 100% complete data.

        Args:
            acquisition_id: Acquisition ID from intake system

        Returns:
            Phase A processing result with document plans
        """
        self.log_action("Loading acquisition from intake system", {"acquisition_id": acquisition_id})

        # Load intake session
        session = multi_user_collector._load_session(acquisition_id)

        if not session:
            return {
                "success": False,
                "error": f"Intake session not found: {acquisition_id}",
                "recommendation": "Use intake_orchestrator.start_acquisition_intake() first"
            }

        # Verify intake is complete
        intake_status = self.intake_orchestrator.continue_acquisition_intake(
            acquisition_id=acquisition_id,
            contributor={"name": "System", "role": "Phase A Agent"},
            additional_data={},  # No new data, just checking status
            source="system"
        )

        if not intake_status['is_ready_for_processing']:
            self.log_action("Intake not ready", {
                "completeness": intake_status['completeness_score'],
                "missing_fields": len(intake_status['missing_required'])
            })

            return {
                "success": False,
                "error": "Intake data collection incomplete",
                "completeness_score": intake_status['completeness_score'],
                "missing_required": intake_status['missing_required'],
                "next_steps": intake_status['next_steps'],
                "recommendation": "Complete data collection before starting Phase A"
            }

        # Get complete acquisition data from intake
        acquisition_data = session["data"]

        self.log_action("Intake data loaded - 100% complete", {
            "completeness": intake_status['completeness_score'],
            "fields_collected": len(acquisition_data),
            "contributors": len(session['contributors'])
        })

        # Process with complete data
        return self.process({
            "acquisition_id": acquisition_id,
            "acquisition_data": acquisition_data,
            "intake_session": session  # Include intake metadata for audit trail
        })

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process Phase A acquisition planning.

        NOTE: Direct use of this method may result in incomplete data.
        RECOMMENDED: Use process_from_intake() to ensure 100% complete data.

        Args:
            input_data: Acquisition data with all required fields

        Returns:
            Phase A package with document plans
        """
        acquisition_data = input_data.get("acquisition_data", {})
        acquisition_id = input_data.get("acquisition_id")
        intake_session = input_data.get("intake_session")

        self.log_action("Starting Phase A processing", {"acquisition_id": acquisition_id})

        # Check if this came from intake system (recommended path)
        if not intake_session:
            self.logger.warning(
                "⚠️  Phase A processing without complete intake data - may have gaps!\n"
                "   RECOMMENDATION: Use intake_orchestrator.start_acquisition_intake() first,\n"
                "   then phase_a_agent.process_from_intake(acquisition_id)"
            )

        # Map intake field names to legacy field names for backwards compatibility
        normalized_data = self._normalize_acquisition_data(acquisition_data)

        # Validate we have minimum required data
        # (If from intake, this will always pass; if direct call, may catch issues)
        minimum_fields = ["requirement_title", "estimated_total_value"]
        is_valid, missing = self.validate_required_fields(normalized_data, minimum_fields)

        if not is_valid:
            return {
                "success": False,
                "error": "Missing critical fields",
                "missing_fields": missing,
                "recommendation": "Use intake system for complete data collection"
            }

        # Generate Phase A document package plan
        document_plan = self._create_document_plan(normalized_data)

        # Determine document generation order
        generation_order = self._determine_generation_order(document_plan)

        return {
            "success": True,
            "acquisition_id": acquisition_id,
            "phase": "A",
            "document_plan": document_plan,
            "generation_order": generation_order,
            "ready_to_generate": True,
        }

    def _normalize_acquisition_data(self, acquisition_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize intake system field names to legacy field names.

        The intake system uses comprehensive field names (47 fields across 7 categories).
        This method maps them to the simplified field names used by document generation.

        Args:
            acquisition_data: Raw acquisition data (from intake or direct input)

        Returns:
            Normalized data with consistent field names
        """
        # If data already has legacy field names, pass through
        if "requirement_description" in acquisition_data:
            return acquisition_data

        # Map intake field names to legacy names
        normalized = {
            # Core requirement info
            "requirement_description": acquisition_data.get("requirement_description")
                                     or acquisition_data.get("requirement_title", ""),
            "requirement_title": acquisition_data.get("requirement_title", ""),
            "acquisition_type": acquisition_data.get("acquisition_type", ""),

            # Financial
            "estimated_value": acquisition_data.get("estimated_total_value", ""),
            "estimated_total_value": acquisition_data.get("estimated_total_value", ""),

            # Location
            "delivery_location": self._format_delivery_location(acquisition_data),
            "delivery_location_name": acquisition_data.get("delivery_location_name", ""),

            # Customer/Requesting Office
            "customer_office": acquisition_data.get("requesting_office", ""),
            "requesting_office": acquisition_data.get("requesting_office", ""),

            # Quantity and specifications
            "quantity": acquisition_data.get("quantity", ""),
            "unit_of_measure": acquisition_data.get("unit_of_measure", ""),
            "quality_standards": acquisition_data.get("quality_standards", ""),

            # Timeline
            "need_by_date": acquisition_data.get("need_by_date", ""),
            "period_of_performance_start": acquisition_data.get("period_of_performance_start", ""),
            "period_of_performance_end": acquisition_data.get("period_of_performance_end", ""),

            # Special requirements
            "special_requirements": acquisition_data.get("delivery_special_instructions", ""),

            # Contract details
            "preferred_contract_type": acquisition_data.get("preferred_contract_type", ""),
            "acquisition_method_preference": acquisition_data.get("acquisition_method_preference", ""),
        }

        # Add all original fields (to preserve intake data)
        for key, value in acquisition_data.items():
            if key not in normalized:
                normalized[key] = value

        return normalized

    def _format_delivery_location(self, acquisition_data: Dict[str, Any]) -> str:
        """
        Format delivery location from intake fields.

        Args:
            acquisition_data: Intake data

        Returns:
            Formatted location string
        """
        parts = []

        if acquisition_data.get("delivery_location_name"):
            parts.append(acquisition_data["delivery_location_name"])

        if acquisition_data.get("delivery_street_address"):
            parts.append(acquisition_data["delivery_street_address"])

        city = acquisition_data.get("delivery_city", "")
        state = acquisition_data.get("delivery_state", "")
        zip_code = acquisition_data.get("delivery_zip", "")

        if city and state:
            city_state_zip = f"{city}, {state} {zip_code}".strip()
            parts.append(city_state_zip)

        return "\n".join(parts) if parts else "Location not specified"

    def _create_document_plan(self, acquisition_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a plan for all Phase A documents.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Document generation plan
        """
        estimated_value = self._parse_dollar_value(acquisition_data.get("estimated_value", 0))

        # Determine which documents are required based on value
        required_docs = []

        # All acquisitions need these basics
        required_docs.extend(["A01", "A02", "A04"])

        # Simplified acquisitions ($250K-$7M) need market research
        if estimated_value >= 250000:
            required_docs.append("A14")

        # All need screening form
        required_docs.append("A18")

        # Acquisitions > $7M need formal acquisition plan
        if estimated_value > 7000000:
            required_docs.append("A20")
        elif estimated_value >= 250000:
            # Simplified acquisition plan for $250K-$7M
            required_docs.append("A20")

        # Check if Buy Indian Act applies
        if self._check_buy_indian_applies(acquisition_data):
            required_docs.append("A22")

        document_plan = {}
        for doc_code in required_docs:
            doc_info = self.REQUIRED_DOCUMENTS[doc_code]
            document_plan[doc_code] = {
                "name": doc_info["name"],
                "status": "pending",
                "priority": doc_info["priority"],
                "depends_on": self._get_dependencies(doc_code),
            }

        self.log_action("Created document plan", {"documents": len(document_plan)})
        return document_plan

    def _determine_generation_order(self, document_plan: Dict[str, Any]) -> List[str]:
        """
        Determine optimal order for document generation based on dependencies.

        Args:
            document_plan: Document plan dictionary

        Returns:
            Ordered list of document codes
        """
        # Sort by priority (which already accounts for dependencies)
        ordered = sorted(
            document_plan.items(),
            key=lambda x: x[1]["priority"]
        )

        return [doc_code for doc_code, _ in ordered]

    def _get_dependencies(self, doc_code: str) -> List[str]:
        """
        Get document dependencies.

        Args:
            doc_code: Document code (e.g., "A20")

        Returns:
            List of prerequisite document codes
        """
        dependencies = {
            "A01": [],  # PR can be created first
            "A02": ["A04"],  # IGE needs SOW for cost estimation
            "A04": [],  # SOW can be created early
            "A14": ["A04"],  # Market research uses SOW
            "A18": ["A01", "A02", "A04"],  # Screening needs basics
            "A20": ["A01", "A02", "A04", "A14"],  # Acquisition plan needs all above
            "A22": ["A20"],  # Buy Indian deviation needs acquisition plan
        }

        return dependencies.get(doc_code, [])

    def generate_document(self, doc_code: str, acquisition_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a specific Phase A document.

        Args:
            doc_code: Document code (e.g., "A20")
            acquisition_data: Acquisition information

        Returns:
            Generated document data
        """
        self.log_action(f"Generating document {doc_code}", {"name": self.REQUIRED_DOCUMENTS.get(doc_code, {}).get("name")})

        # Retrieve relevant examples from RAG
        doc_name = self.REQUIRED_DOCUMENTS.get(doc_code, {}).get("name", "")
        examples = self._retrieve_examples(doc_name, acquisition_data)

        # Generate document content based on type
        if doc_code == "A04":  # SOW
            return self._generate_sow(acquisition_data, examples)
        elif doc_code == "A02":  # IGE
            return self._generate_ige(acquisition_data, examples)
        elif doc_code == "A14":  # Market Research
            return self._generate_market_research(acquisition_data, examples)
        elif doc_code == "A20":  # Acquisition Plan
            return self._generate_acquisition_plan(acquisition_data, examples)
        elif doc_code == "A01":  # PR
            return self._generate_pr(acquisition_data, examples)
        elif doc_code == "A18":  # Screening Form
            return self._generate_screening_form(acquisition_data, examples)
        else:
            return {"error": f"Unknown document code: {doc_code}"}

    def _retrieve_examples(self, doc_name: str, acquisition_data: Dict[str, Any]) -> List[Dict]:
        """
        Retrieve relevant examples from RAG system.

        Args:
            doc_name: Document name
            acquisition_data: Acquisition data for context

        Returns:
            List of relevant examples
        """
        try:
            requirement = acquisition_data.get("requirement_description", "")
            query = f"{doc_name} for {requirement}"

            results = self.retriever.retrieve(
                query=query,
                top_k=3,
                filter_metadata={"category": "template"}
            )

            return results
        except Exception as e:
            self.logger.warning(f"Could not retrieve examples: {e}")
            return []

    def _generate_sow(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate Statement of Work using comprehensive intake data."""
        system_prompt = """You are a BIA acquisitions expert writing a Statement of Work (SOW).

The SOW must include:
1. Background - Why this is needed
2. Scope - What will be provided
3. Period of Performance - Contract duration
4. Place of Performance - Delivery location
5. Deliverables/Requirements - Specific items/services
6. Quality Standards - Acceptance criteria
7. Delivery Requirements - Schedule and special instructions
8. Government Furnished Items (if any)
9. Contractor Responsibilities
10. Performance Metrics (if applicable)

Write in clear, specific terms suitable for a government contract."""

        # Build comprehensive prompt using ALL intake data
        user_prompt = f"""Create a comprehensive Statement of Work for this acquisition:

=== REQUIREMENT ===
Title: {acquisition_data.get('requirement_title', 'N/A')}
Description: {acquisition_data.get('requirement_description', 'N/A')}
Purpose: {acquisition_data.get('purpose_and_justification', 'N/A')}
Type: {acquisition_data.get('acquisition_type', 'N/A')}

=== STAKEHOLDERS ===
Requesting Office: {acquisition_data.get('requesting_office', 'N/A')}
Requesting Official: {acquisition_data.get('requesting_official_name', 'N/A')} ({acquisition_data.get('requesting_official_title', 'N/A')})
Technical POC: {acquisition_data.get('technical_poc_name', 'N/A')} - {acquisition_data.get('technical_poc_email', 'N/A')}
End Users: {acquisition_data.get('end_users', 'N/A')}

=== DELIVERABLES ===
Quantity: {acquisition_data.get('quantity', 'N/A')}
Unit of Measure: {acquisition_data.get('unit_of_measure', 'N/A')}
Quality Standards: {acquisition_data.get('quality_standards', 'N/A')}
Brand Preference: {acquisition_data.get('brand_name_or_equal', 'no_preference')}

=== LOCATION ===
Delivery Location: {acquisition_data.get('delivery_location_name', 'N/A')}
Address: {acquisition_data.get('delivery_street_address', 'N/A')}
City/State/ZIP: {acquisition_data.get('delivery_city', 'N/A')}, {acquisition_data.get('delivery_state', 'N/A')} {acquisition_data.get('delivery_zip', 'N/A')}
Site Visit Required: {acquisition_data.get('site_visit_required', False)}
Special Instructions: {acquisition_data.get('delivery_special_instructions', 'None')}

=== TIMELINE ===
Need By Date: {acquisition_data.get('need_by_date', 'N/A')}
Desired Award Date: {acquisition_data.get('desired_award_date', 'N/A')}
Performance Period: {acquisition_data.get('period_of_performance_start', 'TBD')} to {acquisition_data.get('period_of_performance_end', 'TBD')}
Option Periods: {acquisition_data.get('option_periods', '0')}
Urgency: {acquisition_data.get('urgency_level', 'routine')}
Consequences of Delay: {acquisition_data.get('consequences_of_delay', 'N/A')}

=== COMPLIANCE ===
Background Investigation Required: {acquisition_data.get('background_investigation_required', False)}
Safety Requirements: {acquisition_data.get('safety_requirements', 'Standard safety protocols apply')}
Environmental Considerations: {acquisition_data.get('environmental_considerations', 'None specified')}

=== INCUMBENT (if applicable) ===
Incumbent Contractor: {acquisition_data.get('incumbent_contractor', 'N/A')}
Performance History: {acquisition_data.get('performance_history', 'N/A')}

Generate a complete, professional Statement of Work using ALL the information provided above.
Include specific details from each section. Make it production-ready for a federal acquisition."""

        try:
            # Use RAG-enhanced generation for better quality
            sow_text = self.rag_generator.generate_with_examples(
                doc_type="sow",
                acquisition_data=acquisition_data,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                top_k=3
            )

            return {
                "doc_code": "A04",
                "doc_name": "Statement of Work",
                "content": sow_text,
                "content_type": "text",
                "status": "generated"
            }
        except Exception as e:
            self.logger.error(f"Error generating SOW: {e}")
            return {"error": str(e)}

    def _generate_ige(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate Independent Government Estimate using comprehensive intake data."""
        system_prompt = """You are a BIA acquisitions expert creating an Independent Government Estimate (IGE).

The IGE must estimate costs for:
- Unit prices (with justification)
- Quantities
- Extended costs
- Contingencies
- Total estimated value

Base estimates on market research, historical data, and realistic pricing.
Include basis of estimate for transparency."""

        user_prompt = f"""Create a comprehensive Independent Government Estimate for this acquisition:

=== REQUIREMENT ===
Title: {acquisition_data.get('requirement_title', 'N/A')}
Description: {acquisition_data.get('requirement_description', 'N/A')}
Type: {acquisition_data.get('acquisition_type', 'N/A')}

=== QUANTITIES ===
Quantity: {acquisition_data.get('quantity', 'N/A')}
Unit of Measure: {acquisition_data.get('unit_of_measure', 'N/A')}
Quality Standards: {acquisition_data.get('quality_standards', 'N/A')}

=== FINANCIAL ===
Estimated Total Value: {acquisition_data.get('estimated_total_value', 'N/A')}
Estimated Annual Value: {acquisition_data.get('estimated_annual_value', 'N/A')}
Basis of Estimate: {acquisition_data.get('basis_of_estimate', 'Historical pricing and market research')}

=== TIMELINE ===
Performance Period: {acquisition_data.get('period_of_performance_start', 'TBD')} to {acquisition_data.get('period_of_performance_end', 'TBD')}
Option Periods: {acquisition_data.get('option_periods', '0')}

=== INCUMBENT INFO (if available) ===
Incumbent Contractor: {acquisition_data.get('incumbent_contractor', 'N/A')}
Performance History: {acquisition_data.get('performance_history', 'N/A')}

Provide a detailed cost breakdown including:
1. Line items (main item plus any ancillary costs)
2. Unit costs (justified)
3. Quantities
4. Extended costs
5. Contingency percentage and amount
6. Total estimate
7. Basis of estimate (methodology and sources)
8. Notes explaining assumptions

Format as structured JSON suitable for populating an Excel IGE template."""

        try:
            ige_data = self.claude.generate_structured_output(
                prompt=user_prompt,
                system_prompt=system_prompt
            )

            return {
                "doc_code": "A02",
                "doc_name": "Independent Government Estimate",
                "content": ige_data,
                "content_type": "structured",
                "status": "generated"
            }
        except Exception as e:
            self.logger.error(f"Error generating IGE: {e}")
            return {"error": str(e)}

    def _generate_market_research(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate Market Research document."""
        system_prompt = """You are a BIA acquisitions expert conducting market research.

Market research must address:
1. Description of requirement
2. Market survey results
3. Available sources (number and types of vendors)
4. Small business opportunities
5. Buy Indian Act considerations
6. Price reasonableness assessment
7. Recommended acquisition approach"""

        user_prompt = f"""Create a Market Research document for this acquisition:

Requirement: {acquisition_data.get('requirement_description')}
Type: {acquisition_data.get('acquisition_type')}
Estimated Value: {acquisition_data.get('estimated_value')}
Delivery Location: {acquisition_data.get('delivery_location')}

Generate comprehensive market research addressing all required elements."""

        try:
            # Use RAG-enhanced generation for better quality
            market_research = self.rag_generator.generate_with_examples(
                doc_type="market_research",
                acquisition_data=acquisition_data,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                top_k=3
            )

            return {
                "doc_code": "A14",
                "doc_name": "Market Research",
                "content": market_research,
                "content_type": "text",
                "status": "generated"
            }
        except Exception as e:
            self.logger.error(f"Error generating market research: {e}")
            return {"error": str(e)}

    def _generate_acquisition_plan(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate Acquisition Plan."""
        estimated_value = self._parse_dollar_value(acquisition_data.get("estimated_value", 0))

        plan_type = "Formal" if estimated_value > 7000000 else "Streamlined"

        system_prompt = f"""You are a BIA acquisitions expert creating a {plan_type} Acquisition Plan.

The acquisition plan must include:
1. Acquisition background
2. Plan of action
3. Competition strategy
4. Bundling/consolidation analysis
5. Source selection procedures
6. Acquisition considerations
7. Milestones
8. Contract type justification

Follow BIA and FAR requirements."""

        user_prompt = f"""Create a {plan_type} Acquisition Plan for:

Requirement: {acquisition_data.get('requirement_description')}
Estimated Value: {acquisition_data.get('estimated_value')}
Type: {acquisition_data.get('acquisition_type')}
Customer: {acquisition_data.get('customer_office')}

Generate the complete acquisition plan."""

        try:
            # Use RAG-enhanced generation for better quality
            acq_plan = self.rag_generator.generate_with_examples(
                doc_type="acquisition_plan",
                acquisition_data=acquisition_data,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                top_k=3
            )

            return {
                "doc_code": "A20",
                "doc_name": f"{plan_type} Acquisition Plan",
                "content": acq_plan,
                "content_type": "text",
                "status": "generated"
            }
        except Exception as e:
            self.logger.error(f"Error generating acquisition plan: {e}")
            return {"error": str(e)}

    def _generate_pr(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate Purchase Requisition."""
        return {
            "doc_code": "A01",
            "doc_name": "Purchase Requisition",
            "content": {
                "description": acquisition_data.get("requirement_description"),
                "estimated_value": acquisition_data.get("estimated_value"),
                "customer_office": acquisition_data.get("customer_office"),
                "delivery_location": acquisition_data.get("delivery_location"),
                "quantity": acquisition_data.get("quantity"),
            },
            "content_type": "structured",
            "status": "generated"
        }

    def _generate_screening_form(self, acquisition_data: Dict[str, Any], examples: List[Dict]) -> Dict[str, Any]:
        """Generate DI-1886 Acquisition Screening Form."""
        return {
            "doc_code": "A18",
            "doc_name": "DI-1886 Acquisition Screening Form",
            "content": {
                "requirement": acquisition_data.get("requirement_description"),
                "estimated_value": acquisition_data.get("estimated_value"),
                "acquisition_type": acquisition_data.get("acquisition_type"),
                "screening_completed": True,
            },
            "content_type": "structured",
            "status": "generated"
        }

    def _check_buy_indian_applies(self, acquisition_data: Dict[str, Any]) -> bool:
        """
        Check if Buy Indian Act applies to this acquisition.

        Args:
            acquisition_data: Acquisition information

        Returns:
            True if Buy Indian Act applies
        """
        # Buy Indian Act applies to most acquisitions for Indian programs
        # Simplified logic - in reality this would be more complex
        estimated_value = self._parse_dollar_value(acquisition_data.get("estimated_value", 0))
        return estimated_value >= 2500  # Micro-purchase threshold

    def _parse_dollar_value(self, value: Any) -> float:
        """
        Parse dollar value from string or number.

        Args:
            value: Dollar value (string like "$50,000" or number)

        Returns:
            Float value
        """
        if isinstance(value, (int, float)):
            return float(value)

        if isinstance(value, str):
            # Remove $, commas, and extract number
            import re
            cleaned = re.sub(r'[^\d.]', '', value)
            try:
                return float(cleaned)
            except ValueError:
                return 0.0

        return 0.0
