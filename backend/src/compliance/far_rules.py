"""FAR/DIAR rules validator for BIA acquisitions."""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class FARRulesValidator:
    """
    Validate FAR (Federal Acquisition Regulation) and DIAR (Department of Interior
    Acquisition Regulation) compliance for BIA acquisitions.
    """

    def __init__(self):
        """Initialize FAR rules validator."""
        self.logger = logging.getLogger(__name__)

    def validate_contract_type(
        self,
        contract_type: str,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate contract type selection is appropriate.

        Args:
            contract_type: Selected contract type
            acquisition_data: Acquisition information

        Returns:
            Validation result
        """
        valid_types = [
            "Firm Fixed Price (FFP)",
            "Fixed Price with Economic Price Adjustment",
            "Time and Materials (T&M)",
            "Labor Hour",
            "Cost Reimbursement",
            "Indefinite Delivery (IDIQ)",
        ]

        validation = {
            "is_valid": contract_type in valid_types,
            "contract_type": contract_type,
            "warnings": [],
            "justification_required": False,
        }

        # Check if justification needed
        if contract_type in ["Time and Materials (T&M)", "Labor Hour", "Cost Reimbursement"]:
            validation["justification_required"] = True
            validation["warnings"].append(
                f"{contract_type} requires written justification per FAR 16.601"
            )

        # Validate appropriateness for acquisition type
        acquisition_type = acquisition_data.get("acquisition_type", "")

        if acquisition_type == "goods" and contract_type in ["Time and Materials (T&M)", "Labor Hour"]:
            validation["warnings"].append(
                f"{contract_type} generally not appropriate for goods/supplies"
            )

        return validation

    def check_justification_requirements(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Check if any justifications are required.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Justification requirements
        """
        requirements = {
            "justifications_needed": [],
            "explanations": {},
        }

        # Check for Other Than Full and Open Competition (OTFOC)
        competition_approach = acquisition_data.get("competition_approach", "")

        if competition_approach in ["sole_source", "limited_sources"]:
            requirements["justifications_needed"].append("J&A - FAR 6.3")
            requirements["explanations"]["J&A - FAR 6.3"] = (
                "Justification and Approval required for other than full and open competition"
            )

        # Check for brand name only
        if acquisition_data.get("brand_name_only", False):
            requirements["justifications_needed"].append("Brand Name Justification")
            requirements["explanations"]["Brand Name Justification"] = (
                "Justification required for brand name or equal requirements per FAR 11.105"
            )

        # Check for T&M or Labor Hour
        contract_type = acquisition_data.get("contract_type", "")

        if contract_type in ["Time and Materials (T&M)", "Labor Hour"]:
            requirements["justifications_needed"].append("T&M/Labor Hour Determination")
            requirements["explanations"]["T&M/Labor Hour Determination"] = (
                "Determination and findings required for T&M or Labor Hour contracts per FAR 16.601"
            )

        return requirements

    def validate_small_business_considerations(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate small business program considerations.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Small business validation
        """
        from src.compliance.threshold_validator import threshold_validator

        estimated_value = acquisition_data.get("estimated_value", 0)
        threshold_info = threshold_validator.determine_threshold(estimated_value)

        validation = {
            "small_business_review_required": False,
            "set_aside_options": [],
            "recommendations": [],
        }

        # Small business considerations apply above micro-purchase
        if threshold_info["category"] in ["sat", "formal"]:
            validation["small_business_review_required"] = True

            # Set-aside options
            validation["set_aside_options"] = [
                "Small Business Set-Aside",
                "8(a) Set-Aside",
                "HUBZone Set-Aside",
                "SDVOSB Set-Aside",
                "WOSB/EDWOSB Set-Aside",
            ]

            validation["recommendations"].append(
                "Review SAM.gov for small business sources"
            )
            validation["recommendations"].append(
                "Consider small business set-aside if adequate competition expected"
            )

        return validation

    def check_period_of_performance(
        self,
        start_date: str,
        end_date: str,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate period of performance is reasonable.

        Args:
            start_date: Start date
            end_date: End date
            acquisition_data: Acquisition information

        Returns:
            Validation result
        """
        validation = {
            "is_valid": True,
            "warnings": [],
            "notes": [],
        }

        # Check for multi-year contracts
        # (Would need date parsing for full implementation)

        validation["notes"].append(
            "Ensure period of performance aligns with funding availability"
        )

        validation["notes"].append(
            "Consider option periods for services expected to continue beyond base period"
        )

        return validation

    def validate_price_reasonableness_method(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Determine appropriate price reasonableness method.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Price reasonableness validation
        """
        from src.compliance.threshold_validator import threshold_validator

        estimated_value = acquisition_data.get("estimated_value", 0)
        threshold_info = threshold_validator.determine_threshold(estimated_value)

        methods = []

        if threshold_info["category"] == "micro_purchase":
            methods.extend([
                "Market research",
                "Comparison to previous purchases",
            ])

        elif threshold_info["category"] == "sat":
            methods.extend([
                "Adequate price competition (2+ quotes)",
                "Comparison to IGE",
                "Comparison to published price lists",
                "Market research",
            ])

        else:  # formal
            methods.extend([
                "Adequate price competition",
                "Comparison to prior purchases",
                "Cost or pricing data (if > $2M)",
                "Certified cost or pricing data (if > $2M and no exception)",
                "Detailed cost analysis",
            ])

        validation = {
            "acceptable_methods": methods,
            "recommended_method": methods[0] if methods else "Adequate price competition",
            "notes": [],
        }

        if threshold_info["estimated_value"] > 2_000_000:
            validation["notes"].append(
                "Truth in Negotiations Act (TINA) applies - cost or pricing data may be required"
            )

        return validation

    def check_special_requirements(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Check for special acquisition requirements.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Special requirements
        """
        special_requirements = {
            "requirements": [],
            "additional_approvals": [],
            "additional_documentation": [],
        }

        requirement_desc = acquisition_data.get("requirement_description", "").lower()

        # IT acquisitions
        if any(keyword in requirement_desc for keyword in ["software", "hardware", "computer", "it ", "technology"]):
            special_requirements["requirements"].append("IT Security Review")
            special_requirements["additional_approvals"].append("IT Security Officer")
            special_requirements["additional_documentation"].append("IT Security Plan")

        # Construction
        if any(keyword in requirement_desc for keyword in ["construction", "renovation", "building"]):
            special_requirements["requirements"].append("Davis-Bacon Act wages")
            special_requirements["requirements"].append("Construction contract clauses")
            special_requirements["additional_documentation"].append("Wage Determination")

        # Architect-Engineer Services
        if any(keyword in requirement_desc for keyword in ["architect", "engineer", "design"]):
            special_requirements["requirements"].append("Brooks Act procedures (Qualifications-Based Selection)")
            special_requirements["additional_documentation"].append("A-E Selection Documentation")

        # Environmental considerations
        if any(keyword in requirement_desc for keyword in ["environmental", "cleanup", "remediation"]):
            special_requirements["requirements"].append("Environmental compliance review")
            special_requirements["additional_approvals"].append("Environmental Officer")

        return special_requirements

    def validate_clauses_requirements(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Determine required FAR clauses.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Required clauses
        """
        from src.compliance.threshold_validator import threshold_validator

        estimated_value = acquisition_data.get("estimated_value", 0)
        threshold_info = threshold_validator.determine_threshold(estimated_value)

        required_clauses = {
            "standard_clauses": [],
            "value_based_clauses": [],
            "special_clauses": [],
        }

        # Standard clauses (all acquisitions)
        required_clauses["standard_clauses"] = [
            "FAR 52.212-4 - Contract Terms and Conditions (Commercial Items)",
            "FAR 52.232-40 - Providing Accelerated Payments to Small Business Subcontractors",
        ]

        # Value-based clauses
        if threshold_info["category"] in ["sat", "formal"]:
            required_clauses["value_based_clauses"].extend([
                "FAR 52.219-6 - Notice of Total Small Business Set-Aside",
                "FAR 52.219-28 - Post-Award Small Business Program Rerepresentation",
            ])

        # Buy Indian Act clause
        required_clauses["special_clauses"].append(
            "DIAR 1452.226-71 - Indian Preference"
        )

        return required_clauses


# Global instance
far_rules_validator = FARRulesValidator()
