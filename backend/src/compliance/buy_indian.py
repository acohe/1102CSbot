"""Buy Indian Act compliance validator."""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class BuyIndianValidator:
    """
    Validate Buy Indian Act compliance for BIA acquisitions.

    Buy Indian Act Requirements:
    - Applies to acquisitions >= $2,500
    - Requires set-aside for Indian Economic Enterprises (IEE)
    - Deviation required if no IEE sources available
    - Deviation must be approved by appropriate authority
    """

    # Buy Indian Act thresholds
    MICRO_PURCHASE_THRESHOLD = 2_500

    def __init__(self):
        """Initialize Buy Indian Act validator."""
        self.logger = logging.getLogger(__name__)

    def check_applicability(self, acquisition_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if Buy Indian Act applies to acquisition.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Applicability determination
        """
        estimated_value = self._parse_dollar_value(acquisition_data.get("estimated_value", 0))

        applies = estimated_value >= self.MICRO_PURCHASE_THRESHOLD

        result = {
            "applies": applies,
            "estimated_value": estimated_value,
            "threshold": self.MICRO_PURCHASE_THRESHOLD,
            "reasoning": self._get_applicability_reasoning(estimated_value),
        }

        self.logger.info(f"Buy Indian Act applicability: {applies} (${estimated_value:,.2f})")

        return result

    def _get_applicability_reasoning(self, estimated_value: float) -> str:
        """Get reasoning for applicability determination."""
        if estimated_value >= self.MICRO_PURCHASE_THRESHOLD:
            return (
                f"Buy Indian Act applies because estimated value "
                f"(${estimated_value:,.2f}) exceeds the micro-purchase threshold "
                f"(${self.MICRO_PURCHASE_THRESHOLD:,.2f})"
            )
        else:
            return (
                f"Buy Indian Act does not apply because estimated value "
                f"(${estimated_value:,.2f}) is below the micro-purchase threshold "
                f"(${self.MICRO_PURCHASE_THRESHOLD:,.2f})"
            )

    def check_set_aside_requirement(
        self,
        acquisition_data: Dict[str, Any],
        vendor_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Check if set-aside for IEE is required.

        Args:
            acquisition_data: Acquisition information
            vendor_data: Optional vendor information

        Returns:
            Set-aside requirement determination
        """
        # Check if Buy Indian applies first
        applicability = self.check_applicability(acquisition_data)

        if not applicability["applies"]:
            return {
                "set_aside_required": False,
                "reasoning": "Buy Indian Act does not apply to this acquisition",
                "deviation_needed": False,
            }

        # If Buy Indian applies, set-aside is generally required
        result = {
            "set_aside_required": True,
            "reasoning": "Buy Indian Act applies - set-aside for IEE required unless deviation approved",
            "deviation_needed": False,
            "deviation_justification": None,
        }

        # Check if we have vendor information
        if vendor_data:
            is_iee = vendor_data.get("is_indian_economic_enterprise", False)

            if not is_iee:
                # Non-IEE vendor requires deviation
                result["deviation_needed"] = True
                result["deviation_justification"] = (
                    "Vendor is not an Indian Economic Enterprise. "
                    "Deviation from Buy Indian Act required."
                )

        return result

    def generate_deviation_requirements(
        self,
        acquisition_data: Dict[str, Any],
        justification: str
    ) -> Dict[str, Any]:
        """
        Generate requirements for Buy Indian Act deviation.

        Args:
            acquisition_data: Acquisition information
            justification: Reason for deviation

        Returns:
            Deviation requirements
        """
        estimated_value = self._parse_dollar_value(acquisition_data.get("estimated_value", 0))

        # Determine approval authority based on value
        approval_authority = self._get_deviation_approval_authority(estimated_value)

        deviation_requirements = {
            "document_required": "A22",
            "document_name": "Buy Indian Act Deviation Request",
            "approval_authority": approval_authority,
            "justification": justification,
            "required_elements": [
                "Description of requirement",
                "Estimated value",
                "Market research results",
                "Explanation of why IEE sources unavailable",
                "Efforts to locate IEE sources",
                "Recommended acquisition approach",
            ],
            "approval_process": self._get_deviation_approval_process(approval_authority),
        }

        return deviation_requirements

    def _get_deviation_approval_authority(self, estimated_value: float) -> str:
        """
        Determine approval authority for deviation.

        Args:
            estimated_value: Acquisition value

        Returns:
            Approval authority
        """
        if estimated_value >= 1_000_000:
            return "Head of Contracting Activity (HCA)"
        elif estimated_value >= 100_000:
            return "Senior Procurement Executive (SPE)"
        else:
            return "Contracting Officer"

    def _get_deviation_approval_process(self, approval_authority: str) -> List[str]:
        """
        Get deviation approval process steps.

        Args:
            approval_authority: Approval authority level

        Returns:
            List of process steps
        """
        base_steps = [
            "Conduct market research for IEE sources",
            "Document efforts to locate IEE vendors",
            "Prepare Buy Indian Act Deviation Request (A22)",
            "Include justification and supporting documentation",
        ]

        if approval_authority == "Head of Contracting Activity (HCA)":
            base_steps.extend([
                "Submit to Senior Procurement Executive for review",
                "Forward to HCA for approval",
                "Allow 10-15 business days for approval process",
            ])
        elif approval_authority == "Senior Procurement Executive (SPE)":
            base_steps.extend([
                "Submit to SPE for approval",
                "Allow 5-10 business days for approval process",
            ])
        else:
            base_steps.extend([
                "Contracting Officer reviews and approves",
                "Maintain deviation in contract file",
            ])

        return base_steps

    def validate_deviation_documentation(
        self,
        deviation_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate deviation documentation is complete.

        Args:
            deviation_data: Deviation form data

        Returns:
            Validation result
        """
        required_fields = [
            "requirement_description",
            "estimated_value",
            "market_research_conducted",
            "iee_sources_contacted",
            "justification",
            "recommended_approach",
        ]

        validation_result = {
            "is_complete": True,
            "missing_fields": [],
            "warnings": [],
        }

        # Check required fields
        for field in required_fields:
            if field not in deviation_data or not deviation_data[field]:
                validation_result["missing_fields"].append(field)
                validation_result["is_complete"] = False

        # Specific validations
        if deviation_data.get("market_research_conducted") is False:
            validation_result["warnings"].append(
                "Market research not conducted - required for deviation approval"
            )

        if deviation_data.get("iee_sources_contacted", 0) < 3:
            validation_result["warnings"].append(
                "Fewer than 3 IEE sources contacted - recommend contacting additional sources"
            )

        return validation_result

    def generate_deviation_log_entry(
        self,
        acquisition_data: Dict[str, Any],
        deviation_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate entry for Buy Indian Act deviation log.

        Args:
            acquisition_data: Acquisition information
            deviation_data: Deviation details

        Returns:
            Log entry data
        """
        log_entry = {
            "acquisition_id": acquisition_data.get("acquisition_id", ""),
            "requirement": acquisition_data.get("requirement_description", ""),
            "estimated_value": acquisition_data.get("estimated_value", ""),
            "requesting_office": acquisition_data.get("customer_office", ""),
            "deviation_justification": deviation_data.get("justification", ""),
            "iee_sources_contacted": deviation_data.get("iee_sources_contacted", 0),
            "approval_authority": self._get_deviation_approval_authority(
                self._parse_dollar_value(acquisition_data.get("estimated_value", 0))
            ),
            "approval_status": "Pending",
            "date_submitted": None,
            "date_approved": None,
        }

        return log_entry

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
buy_indian_validator = BuyIndianValidator()
