"""Master Acquisitions Officer Agent - Main coordinator."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent
from src.utils.anthropic_client import claude_client
from src.knowledge.retrieval import rag_retriever

logger = logging.getLogger(__name__)


class MasterAcquisitionsAgent(BaseAgent):
    """
    Master coordinator agent that orchestrates the acquisition workflow.

    Responsibilities:
    - Intake user requirements
    - Extract structured data
    - Identify missing information
    - Route to appropriate phase agent
    - Maintain acquisition state
    """

    def __init__(self):
        super().__init__("MasterAcquisitionsAgent")
        self.claude = claude_client
        self.retriever = rag_retriever

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process user input and coordinate workflow.

        Args:
            input_data: Contains 'user_input' and optional 'acquisition_id'

        Returns:
            Dictionary with structured data and next steps
        """
        user_input = input_data.get("user_input", "")
        acquisition_id = input_data.get("acquisition_id")

        self.log_action("Processing user input", {"acquisition_id": acquisition_id})

        # Extract structured data from user input
        structured_data = self._extract_structured_data(user_input)

        # Identify missing information
        missing_fields = self._identify_missing_fields(structured_data)

        # Generate questions for missing data
        questions = self._generate_questions(missing_fields) if missing_fields else []

        # Determine current phase and next actions
        current_phase = self._determine_phase(structured_data)

        return {
            "acquisition_id": acquisition_id,
            "structured_data": structured_data,
            "missing_fields": missing_fields,
            "questions": questions,
            "current_phase": current_phase,
            "ready_to_proceed": len(missing_fields) == 0,
        }

    def _extract_structured_data(self, user_input: str) -> Dict[str, Any]:
        """
        Extract structured information from user's natural language input.

        Args:
            user_input: Natural language description of requirement

        Returns:
            Dictionary with extracted fields
        """
        system_prompt = """You are a BIA GS-13 1102 Acquisitions Officer expert at extracting structured data from procurement requirements.

Extract the following information from the user's input:
- requirement_description: What is being purchased
- acquisition_type: (goods/services/construction)
- estimated_value: Dollar amount (extract number)
- urgency: (routine/urgent/emergency)
- delivery_location: Where goods/services needed
- customer_office: Requesting office/division
- delivery_date: When needed
- quantity: Amount needed
- special_requirements: Any unique needs (sole source, brand name, etc.)
- contract_type: (firm_fixed_price/time_and_materials/cost_reimbursement)
- funding_source: Source of funds

Respond with ONLY a JSON object with these fields. Use null for fields not mentioned.
"""

        user_prompt = f"""Extract structured data from this acquisition requirement:

{user_input}"""

        try:
            response = self.claude.generate_structured_output(
                prompt=user_prompt,
                system_prompt=system_prompt
            )
            self.log_action("Extracted structured data", {"fields": list(response.keys())})
            return response
        except Exception as e:
            self.logger.error(f"Error extracting structured data: {e}")
            return {}

    def _identify_missing_fields(self, structured_data: Dict[str, Any]) -> List[str]:
        """
        Identify which critical fields are missing.

        Args:
            structured_data: Extracted data

        Returns:
            List of missing field names
        """
        # Critical fields required for Phase A
        critical_fields = [
            "requirement_description",
            "acquisition_type",
            "estimated_value",
            "delivery_location",
            "customer_office",
            "quantity",
        ]

        missing = []
        for field in critical_fields:
            value = structured_data.get(field)
            if value is None or value == "" or value == "null":
                missing.append(field)

        self.log_action("Identified missing fields", {"count": len(missing), "fields": missing})
        return missing

    def _generate_questions(self, missing_fields: List[str]) -> List[Dict[str, str]]:
        """
        Generate natural language questions for missing fields.

        Args:
            missing_fields: List of missing field names

        Returns:
            List of question dictionaries
        """
        question_map = {
            "requirement_description": {
                "question": "What exactly are you purchasing? Please provide a detailed description.",
                "field": "requirement_description",
                "example": "Example: Diesel fuel for heating buildings and operating equipment"
            },
            "acquisition_type": {
                "question": "Is this for goods (supplies/equipment), services, or construction?",
                "field": "acquisition_type",
                "example": "goods"
            },
            "estimated_value": {
                "question": "What is the estimated total cost for this acquisition?",
                "field": "estimated_value",
                "example": "$50,000 per year"
            },
            "delivery_location": {
                "question": "Where should the goods/services be delivered?",
                "field": "delivery_location",
                "example": "BIA Navajo Regional Office, Gallup, NM"
            },
            "customer_office": {
                "question": "Which office or division is requesting this acquisition?",
                "field": "customer_office",
                "example": "Navajo Regional Office, Facilities Management"
            },
            "quantity": {
                "question": "What quantity do you need?",
                "field": "quantity",
                "example": "10,000 gallons per month"
            },
            "delivery_date": {
                "question": "When do you need this by? (contract start date)",
                "field": "delivery_date",
                "example": "October 1, 2026"
            },
            "special_requirements": {
                "question": "Are there any special requirements? (e.g., specific brand, sole source, urgent need)",
                "field": "special_requirements",
                "example": "Must meet EPA diesel fuel standards"
            },
        }

        questions = []
        for field in missing_fields:
            if field in question_map:
                questions.append(question_map[field])

        return questions

    def _determine_phase(self, structured_data: Dict[str, Any]) -> str:
        """
        Determine which acquisition phase this is in.

        Args:
            structured_data: Extracted acquisition data

        Returns:
            Phase letter (A, B, C, D, E, F)
        """
        # For new acquisitions, start with Phase A (Planning)
        return "A"

    def create_acquisition_record(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new acquisition record.

        Args:
            structured_data: Complete acquisition data

        Returns:
            Acquisition record with ID
        """
        import datetime

        acquisition_record = {
            "id": self._generate_acquisition_id(),
            "created_at": datetime.datetime.utcnow().isoformat(),
            "status": "planning",
            "current_phase": "A",
            "data": structured_data,
            "documents": [],
            "checklist": [],
        }

        self.log_action("Created acquisition record", {"id": acquisition_record["id"]})
        return acquisition_record

    def _generate_acquisition_id(self) -> str:
        """Generate unique acquisition ID."""
        import datetime
        timestamp = datetime.datetime.utcnow().strftime("%Y%m%d%H%M%S")
        return f"ACQ-{timestamp}"
