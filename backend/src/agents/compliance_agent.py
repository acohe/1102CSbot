"""Compliance Agent for validating acquisition compliance."""

import logging
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent
from src.compliance.buy_indian import buy_indian_validator
from src.compliance.threshold_validator import threshold_validator
from src.compliance.far_rules import far_rules_validator

logger = logging.getLogger(__name__)


class ComplianceAgent(BaseAgent):
    """
    Compliance Agent for BIA acquisitions.

    Responsibilities:
    - Validate Buy Indian Act compliance
    - Validate FAR/DIAR threshold compliance
    - Check approval authorities
    - Identify missing documentation
    - Generate compliance reports
    """

    def __init__(self):
        """Initialize compliance agent."""
        super().__init__("ComplianceAgent")
        self.buy_indian = buy_indian_validator
        self.threshold = threshold_validator
        self.far_rules = far_rules_validator

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process compliance validation.

        Args:
            input_data: Acquisition data and documents

        Returns:
            Compliance report
        """
        acquisition_data = input_data.get("acquisition_data", {})
        documents = input_data.get("documents", [])

        self.log_action("Starting compliance validation", {
            "acquisition_id": acquisition_data.get("acquisition_id"),
            "estimated_value": acquisition_data.get("estimated_value"),
        })

        # Run all compliance checks
        compliance_report = self.validate_acquisition(acquisition_data, documents)

        return {
            "success": True,
            "compliance_report": compliance_report,
            "action_items": compliance_report.get("action_items", []),
        }

    def validate_acquisition(
        self,
        acquisition_data: Dict[str, Any],
        documents: List[str]
    ) -> Dict[str, Any]:
        """
        Validate complete acquisition compliance.

        Args:
            acquisition_data: Acquisition information
            documents: List of document codes provided

        Returns:
            Comprehensive compliance report
        """
        report = {
            "compliant": True,
            "issues": [],
            "warnings": [],
            "action_items": [],
            "missing_documents": [],
            "validations": {},
        }

        # 1. Buy Indian Act Validation
        buy_indian_validation = self._validate_buy_indian_act(acquisition_data)
        report["validations"]["buy_indian_act"] = buy_indian_validation

        if not buy_indian_validation["compliant"]:
            report["compliant"] = False

        report["issues"].extend(buy_indian_validation.get("issues", []))
        report["warnings"].extend(buy_indian_validation.get("warnings", []))
        report["action_items"].extend(buy_indian_validation.get("action_items", []))

        # 2. FAR Threshold Validation
        threshold_validation = self._validate_thresholds(acquisition_data, documents)
        report["validations"]["far_thresholds"] = threshold_validation

        if not threshold_validation["compliant"]:
            report["compliant"] = False

        report["issues"].extend(threshold_validation.get("issues", []))
        report["warnings"].extend(threshold_validation.get("warnings", []))
        report["missing_documents"].extend(threshold_validation.get("missing_documents", []))

        # 3. Approval Authority Validation
        approval_validation = self._validate_approval_authority(acquisition_data)
        report["validations"]["approval_authority"] = approval_validation

        report["warnings"].extend(approval_validation.get("warnings", []))
        report["action_items"].extend(approval_validation.get("action_items", []))

        # 4. Contract Type Validation
        contract_validation = self._validate_contract_type(acquisition_data)
        report["validations"]["contract_type"] = contract_validation

        report["warnings"].extend(contract_validation.get("warnings", []))

        # 5. Special Requirements
        special_requirements = self._check_special_requirements(acquisition_data)
        report["validations"]["special_requirements"] = special_requirements

        report["action_items"].extend(special_requirements.get("action_items", []))

        # Generate summary
        report["summary"] = self._generate_compliance_summary(report)

        return report

    def _validate_buy_indian_act(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate Buy Indian Act compliance.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Buy Indian validation result
        """
        validation = {
            "compliant": True,
            "issues": [],
            "warnings": [],
            "action_items": [],
        }

        # Check applicability
        applicability = self.buy_indian.check_applicability(acquisition_data)

        validation["applies"] = applicability["applies"]
        validation["reasoning"] = applicability["reasoning"]

        if applicability["applies"]:
            # Check set-aside requirement
            set_aside = self.buy_indian.check_set_aside_requirement(acquisition_data)

            validation["set_aside_required"] = set_aside["set_aside_required"]
            validation["deviation_needed"] = set_aside["deviation_needed"]

            if set_aside["deviation_needed"]:
                # Deviation required
                validation["warnings"].append(
                    "Buy Indian Act deviation required - A22 document must be generated"
                )

                validation["action_items"].append({
                    "action": "Generate Buy Indian Act Deviation Request (A22)",
                    "priority": "high",
                    "details": set_aside.get("deviation_justification", ""),
                })

                # Get deviation requirements
                deviation_req = self.buy_indian.generate_deviation_requirements(
                    acquisition_data,
                    set_aside.get("deviation_justification", "")
                )

                validation["deviation_requirements"] = deviation_req

                validation["action_items"].append({
                    "action": f"Obtain approval from {deviation_req['approval_authority']}",
                    "priority": "high",
                    "details": "Buy Indian Act deviation requires formal approval",
                })

            else:
                # Set-aside required
                validation["action_items"].append({
                    "action": "Include Buy Indian Act set-aside language in solicitation",
                    "priority": "high",
                    "details": "Set-aside for Indian Economic Enterprises required",
                })

        return validation

    def _validate_thresholds(
        self,
        acquisition_data: Dict[str, Any],
        documents: List[str]
    ) -> Dict[str, Any]:
        """
        Validate FAR thresholds and required documents.

        Args:
            acquisition_data: Acquisition information
            documents: Provided documents

        Returns:
            Threshold validation result
        """
        validation = {
            "compliant": True,
            "issues": [],
            "warnings": [],
            "missing_documents": [],
        }

        estimated_value = acquisition_data.get("estimated_value", 0)

        # Determine threshold
        threshold_info = self.threshold.determine_threshold(estimated_value)
        validation["threshold_category"] = threshold_info["name"]
        validation["threshold_range"] = threshold_info["threshold_range"]

        # Get required documents
        required_docs = self.threshold.get_required_documents(estimated_value)
        validation["required_documents"] = required_docs

        # Validate documentation
        phase_a_docs = required_docs.get("Phase A", [])
        doc_validation = self.threshold.validate_documentation(estimated_value, documents)

        if not doc_validation["is_complete"]:
            validation["compliant"] = False
            validation["issues"].append(doc_validation["validation_message"])
            validation["missing_documents"] = doc_validation["missing_documents"]

        # Check competition requirements
        competition_req = self.threshold.get_competition_requirements(estimated_value)
        validation["competition_requirements"] = competition_req

        if competition_req["synopsis_required"]:
            validation["warnings"].append(
                f"Synopsis to SAM.gov required for {competition_req['synopsis_duration']}"
            )

        return validation

    def _validate_approval_authority(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate approval authority is appropriate.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Approval validation result
        """
        validation = {
            "compliant": True,
            "warnings": [],
            "action_items": [],
        }

        estimated_value = acquisition_data.get("estimated_value", 0)

        # Get approval authority
        approval_info = self.threshold.get_approval_authority(estimated_value)
        validation["approval_authority"] = approval_info["authority"]
        validation["approval_level"] = approval_info["level"]

        # Add action items for approval
        validation["action_items"].append({
            "action": f"Obtain approval from {approval_info['authority']}",
            "priority": "high" if approval_info["level"] == "hca" else "medium",
            "details": f"Approval required for ${approval_info['estimated_value']:,.2f} acquisition",
        })

        # Add any specific approval notes
        for note in approval_info.get("approval_notes", []):
            validation["warnings"].append(note)

        return validation

    def _validate_contract_type(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate contract type selection.

        Args:
            acquisition_data: Acquisition information

        Returns:
            Contract type validation
        """
        validation = {
            "compliant": True,
            "warnings": [],
        }

        contract_type = acquisition_data.get("contract_type", "Firm Fixed Price")

        # Validate contract type
        contract_validation = self.far_rules.validate_contract_type(
            contract_type,
            acquisition_data
        )

        validation["is_valid"] = contract_validation["is_valid"]
        validation["justification_required"] = contract_validation["justification_required"]
        validation["warnings"] = contract_validation["warnings"]

        return validation

    def _check_special_requirements(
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
        special_req = self.far_rules.check_special_requirements(acquisition_data)

        action_items = []

        # Convert requirements to action items
        for requirement in special_req.get("requirements", []):
            action_items.append({
                "action": f"Address special requirement: {requirement}",
                "priority": "medium",
                "details": requirement,
            })

        for approval in special_req.get("additional_approvals", []):
            action_items.append({
                "action": f"Obtain approval from {approval}",
                "priority": "high",
                "details": f"Additional approval required: {approval}",
            })

        special_req["action_items"] = action_items

        return special_req

    def _generate_compliance_summary(
        self,
        report: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable compliance summary.

        Args:
            report: Compliance report

        Returns:
            Summary text
        """
        lines = []

        lines.append("=== COMPLIANCE VALIDATION SUMMARY ===\n")

        # Overall status
        if report["compliant"]:
            lines.append("✓ COMPLIANCE STATUS: PASS")
        else:
            lines.append("✗ COMPLIANCE STATUS: FAIL - Issues must be resolved\n")

        # Issues
        if report["issues"]:
            lines.append(f"\nISSUES ({len(report['issues'])}):")
            for issue in report["issues"]:
                lines.append(f"  ✗ {issue}")

        # Warnings
        if report["warnings"]:
            lines.append(f"\nWARNINGS ({len(report['warnings'])}):")
            for warning in report["warnings"]:
                lines.append(f"  ⚠ {warning}")

        # Missing documents
        if report["missing_documents"]:
            lines.append(f"\nMISSING DOCUMENTS ({len(report['missing_documents'])}):")
            for doc in report["missing_documents"]:
                lines.append(f"  ✗ {doc}")

        # Action items
        if report["action_items"]:
            lines.append(f"\nACTION ITEMS ({len(report['action_items'])}):")
            for item in report["action_items"]:
                priority = item.get("priority", "medium").upper()
                lines.append(f"  [{priority}] {item['action']}")

        # Validations summary
        lines.append("\nVALIDATION DETAILS:")

        buy_indian = report["validations"].get("buy_indian_act", {})
        if buy_indian.get("applies"):
            lines.append(f"  • Buy Indian Act: APPLIES")
            if buy_indian.get("deviation_needed"):
                lines.append(f"    - Deviation required (A22 document needed)")
        else:
            lines.append(f"  • Buy Indian Act: Does not apply")

        threshold = report["validations"].get("far_thresholds", {})
        if threshold:
            lines.append(f"  • FAR Threshold: {threshold.get('threshold_category', 'Unknown')}")

        approval = report["validations"].get("approval_authority", {})
        if approval:
            lines.append(f"  • Approval Authority: {approval.get('approval_authority', 'Unknown')}")

        return "\n".join(lines)


# Global instance
compliance_agent = ComplianceAgent()
