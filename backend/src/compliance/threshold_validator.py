"""FAR threshold validator for BIA acquisitions."""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ThresholdValidator:
    """
    Validate FAR thresholds and determine required documentation.

    FAR Thresholds (current):
    - Micro-purchase: $10,000
    - Simplified Acquisition Threshold (SAT): $250,000
    - Formal acquisition: > $250,000
    - Acquisition Plan required: > $7,000,000
    """

    # FAR Thresholds
    THRESHOLDS = {
        'micro_purchase': 10_000,
        'sat': 250_000,
        'acquisition_plan_required': 7_000_000,
    }

    def __init__(self):
        """Initialize threshold validator."""
        self.logger = logging.getLogger(__name__)

    def determine_threshold(self, estimated_value: Any) -> Dict[str, Any]:
        """
        Determine which threshold category applies.

        Args:
            estimated_value: Estimated acquisition value

        Returns:
            Threshold determination
        """
        value = self._parse_dollar_value(estimated_value)

        if value <= self.THRESHOLDS['micro_purchase']:
            category = "micro_purchase"
            name = "Micro-Purchase"
        elif value <= self.THRESHOLDS['sat']:
            category = "sat"
            name = "Simplified Acquisition (SAT)"
        else:
            category = "formal"
            name = "Formal Acquisition"

        result = {
            "category": category,
            "name": name,
            "estimated_value": value,
            "threshold_range": self._get_threshold_range(category),
            "description": self._get_threshold_description(category),
        }

        self.logger.info(f"Threshold determination: {name} (${value:,.2f})")

        return result

    def _get_threshold_range(self, category: str) -> str:
        """Get threshold range description."""
        if category == "micro_purchase":
            return f"$0 - ${self.THRESHOLDS['micro_purchase']:,}"
        elif category == "sat":
            return f"${self.THRESHOLDS['micro_purchase']:,} - ${self.THRESHOLDS['sat']:,}"
        else:
            return f"> ${self.THRESHOLDS['sat']:,}"

    def _get_threshold_description(self, category: str) -> str:
        """Get threshold category description."""
        descriptions = {
            "micro_purchase": (
                "Micro-purchases are simplified acquisitions that do not exceed the "
                "micro-purchase threshold. Simplified procedures apply."
            ),
            "sat": (
                "Simplified Acquisition Threshold (SAT) procedures apply. "
                "Competition required but streamlined processes may be used."
            ),
            "formal": (
                "Formal acquisition procedures required. Full FAR compliance mandatory, "
                "including synopsis to SAM.gov, detailed evaluation, and source selection."
            ),
        }

        return descriptions.get(category, "")

    def get_required_documents(self, estimated_value: Any) -> Dict[str, List[str]]:
        """
        Get required documents based on threshold.

        Args:
            estimated_value: Estimated acquisition value

        Returns:
            Dictionary of required documents by phase
        """
        threshold = self.determine_threshold(estimated_value)
        category = threshold["category"]
        value = threshold["estimated_value"]

        # Base documents (all acquisitions)
        phase_a_docs = ["A01", "A04"]  # PR, SOW

        # Add documents based on threshold
        if category in ["sat", "formal"]:
            phase_a_docs.extend(["A02", "A14"])  # IGE, Market Research

        if value >= self.THRESHOLDS['acquisition_plan_required']:
            phase_a_docs.append("A20")  # Formal Acquisition Plan
        elif category in ["sat", "formal"]:
            phase_a_docs.append("A20")  # Streamlined Acquisition Plan

        phase_a_docs.append("A18")  # Screening Form

        # Phase B documents
        phase_b_docs = []

        if category in ["sat", "formal"]:
            phase_b_docs.extend([
                "B01",  # Solicitation
                "B04",  # Synopsis (SAM.gov)
            ])

        # Phase C documents
        phase_c_docs = []

        if category == "formal":
            phase_c_docs.extend([
                "C01",  # Source Selection Plan
                "C04",  # Technical Evaluation
                "C08",  # Price Analysis
                "C12",  # Source Selection Decision
            ])
        elif category == "sat":
            phase_c_docs.extend([
                "C08",  # Price Analysis
                "C12",  # Award Decision
            ])

        required_docs = {
            "Phase A": phase_a_docs,
            "Phase B": phase_b_docs,
            "Phase C": phase_c_docs,
        }

        return required_docs

    def get_competition_requirements(self, estimated_value: Any) -> Dict[str, Any]:
        """
        Get competition requirements based on threshold.

        Args:
            estimated_value: Estimated acquisition value

        Returns:
            Competition requirements
        """
        threshold = self.determine_threshold(estimated_value)
        category = threshold["category"]

        requirements = {
            "competition_required": True,
            "minimum_quotes": 0,
            "synopsis_required": False,
            "synopsis_duration": None,
            "evaluation_method": None,
            "notes": [],
        }

        if category == "micro_purchase":
            requirements["competition_required"] = False
            requirements["minimum_quotes"] = 0
            requirements["notes"].append(
                "Competition not required for micro-purchases, but consider obtaining quotes "
                "to ensure price reasonableness"
            )

        elif category == "sat":
            requirements["competition_required"] = True
            requirements["minimum_quotes"] = 3
            requirements["synopsis_required"] = True
            requirements["synopsis_duration"] = "15 days"
            requirements["evaluation_method"] = "Lowest Price Technically Acceptable (LPTA) or Best Value"
            requirements["notes"].append(
                "Must be posted on SAM.gov for minimum 15 days"
            )
            requirements["notes"].append(
                "Simplified procedures may be used for source selection"
            )

        else:  # formal
            requirements["competition_required"] = True
            requirements["minimum_quotes"] = 3
            requirements["synopsis_required"] = True
            requirements["synopsis_duration"] = "30 days"
            requirements["evaluation_method"] = "Best Value (Trade-off or LPTA)"
            requirements["notes"].append(
                "Must be posted on SAM.gov for minimum 30 days"
            )
            requirements["notes"].append(
                "Formal source selection procedures required"
            )
            requirements["notes"].append(
                "Source Selection Plan required if > $7M"
            )

        return requirements

    def get_approval_authority(self, estimated_value: Any) -> Dict[str, Any]:
        """
        Determine approval authority based on value.

        Args:
            estimated_value: Estimated acquisition value

        Returns:
            Approval authority information
        """
        value = self._parse_dollar_value(estimated_value)

        if value <= self.THRESHOLDS['micro_purchase']:
            authority = "Purchase Card Holder or Contracting Officer"
            level = "simplified"
        elif value <= 100_000:
            authority = "Contracting Officer"
            level = "standard"
        elif value <= 1_000_000:
            authority = "Contracting Officer (with warrant authority)"
            level = "standard"
        elif value <= self.THRESHOLDS['acquisition_plan_required']:
            authority = "Senior Contracting Officer"
            level = "elevated"
        else:
            authority = "Head of Contracting Activity (HCA)"
            level = "hca"

        approval_info = {
            "authority": authority,
            "level": level,
            "estimated_value": value,
            "signature_required": True,
            "approval_notes": self._get_approval_notes(level),
        }

        return approval_info

    def _get_approval_notes(self, level: str) -> List[str]:
        """Get approval notes for authority level."""
        notes_map = {
            "simplified": [
                "Simplified approval process",
                "Maintain documentation of purchase",
            ],
            "standard": [
                "Standard contracting officer approval",
                "Ensure proper warrant authority",
            ],
            "elevated": [
                "Senior contracting officer review required",
                "Additional oversight for high-value acquisitions",
            ],
            "hca": [
                "HCA approval required for acquisitions > $7M",
                "Formal acquisition plan must be approved before proceeding",
                "Allow additional time for HCA review and approval",
            ],
        }

        return notes_map.get(level, [])

    def validate_documentation(
        self,
        estimated_value: Any,
        documents_provided: List[str]
    ) -> Dict[str, Any]:
        """
        Validate that all required documents are provided.

        Args:
            estimated_value: Estimated acquisition value
            documents_provided: List of document codes provided

        Returns:
            Validation result
        """
        required_docs = self.get_required_documents(estimated_value)

        # Flatten all required documents
        all_required = []
        for phase, docs in required_docs.items():
            all_required.extend(docs)

        # Check what's missing
        missing_docs = [doc for doc in all_required if doc not in documents_provided]

        validation_result = {
            "is_complete": len(missing_docs) == 0,
            "missing_documents": missing_docs,
            "provided_documents": documents_provided,
            "required_documents": all_required,
            "validation_message": "",
        }

        if validation_result["is_complete"]:
            validation_result["validation_message"] = "All required documents provided"
        else:
            validation_result["validation_message"] = (
                f"Missing {len(missing_docs)} required document(s): "
                f"{', '.join(missing_docs)}"
            )

        return validation_result

    def check_synopsis_requirement(self, estimated_value: Any) -> Dict[str, Any]:
        """
        Check if synopsis to SAM.gov is required.

        Args:
            estimated_value: Estimated acquisition value

        Returns:
            Synopsis requirement information
        """
        competition_req = self.get_competition_requirements(estimated_value)

        synopsis_info = {
            "required": competition_req["synopsis_required"],
            "duration": competition_req["synopsis_duration"],
            "platform": "SAM.gov",
            "exceptions": [],
        }

        if synopsis_info["required"]:
            synopsis_info["instructions"] = [
                "Prepare synopsis notice with requirement details",
                f"Post to SAM.gov for minimum {synopsis_info['duration']}",
                "Include estimated acquisition value and delivery date",
                "Provide point of contact information",
                "Allow time for vendor questions before solicitation release",
            ]
        else:
            synopsis_info["exceptions"].append(
                "Synopsis not required for acquisitions below SAT"
            )

        return synopsis_info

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


# Global instance
threshold_validator = ThresholdValidator()
