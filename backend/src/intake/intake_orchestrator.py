"""Intake orchestrator - coordinates all data collection methods."""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from src.intake.questionnaire import acquisition_questionnaire
from src.intake.data_validator import data_validator
from src.intake.multi_user_collector import multi_user_collector
from src.intake.data_requirements import get_all_required_fields

logger = logging.getLogger(__name__)


class IntakeOrchestrator:
    """
    Orchestrate acquisition data collection from multiple sources.

    Coordinates:
    - Questionnaire generation
    - Multi-user data collection
    - Data validation
    - Completeness checking
    - Next steps guidance
    """

    def __init__(self):
        """Initialize intake orchestrator."""
        self.logger = logging.getLogger(__name__)
        self.questionnaire = acquisition_questionnaire
        self.validator = data_validator
        self.collector = multi_user_collector

    def start_acquisition_intake(
        self,
        initiator: Dict[str, Any],
        initial_data: Optional[Dict[str, Any]] = None,
        intake_method: str = "web_form"
    ) -> Dict[str, Any]:
        """
        Start new acquisition intake process.

        Args:
            initiator: Person starting the acquisition
            initial_data: Any initial data provided
            intake_method: Method being used (web_form, email, chat, cli)

        Returns:
            Intake session information
        """
        # Generate acquisition ID
        acquisition_id = f"ACQ-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        self.logger.info(f"Starting acquisition intake: {acquisition_id}")

        # Create multi-user session
        session = self.collector.create_acquisition_session(
            acquisition_id,
            initiator
        )

        # If initial data provided, add it
        if initial_data:
            session = self.collector.add_contributor_data(
                acquisition_id,
                initiator,
                initial_data,
                source=intake_method
            )

        # Validate current state
        validation = self.validator.validate_acquisition_data(session["data"])

        # Determine next steps
        next_steps = self._determine_next_steps(session, validation)

        result = {
            "acquisition_id": acquisition_id,
            "status": session["status"],
            "completeness_score": validation["completeness_score"],
            "is_ready_for_processing": validation["is_complete"] and validation["is_valid"],
            "missing_required": validation["missing_required"],
            "validation": validation,
            "next_steps": next_steps,
        }

        return result

    def continue_acquisition_intake(
        self,
        acquisition_id: str,
        contributor: Dict[str, Any],
        additional_data: Dict[str, Any],
        source: str = "web_form"
    ) -> Dict[str, Any]:
        """
        Continue existing acquisition intake with more data.

        Args:
            acquisition_id: Acquisition identifier
            contributor: Person providing data
            additional_data: Additional data to add
            source: Source method

        Returns:
            Updated intake status
        """
        self.logger.info(f"Continuing intake for {acquisition_id}")

        # Add contributor data
        session = self.collector.add_contributor_data(
            acquisition_id,
            contributor,
            additional_data,
            source=source
        )

        # Validate updated data
        validation = self.validator.validate_acquisition_data(session["data"])

        # Check for conflicts that need resolution
        unresolved_conflicts = [
            c for c in session["conflicts"]
            if not c.get("resolved", False)
        ]

        # Determine next steps
        next_steps = self._determine_next_steps(session, validation)

        result = {
            "acquisition_id": acquisition_id,
            "status": session["status"],
            "completeness_score": validation["completeness_score"],
            "is_ready_for_processing": validation["is_complete"] and validation["is_valid"] and not unresolved_conflicts,
            "missing_required": validation["missing_required"],
            "conflicts": unresolved_conflicts,
            "validation": validation,
            "next_steps": next_steps,
        }

        return result

    def get_intake_questionnaire(
        self,
        format_type: str = "web",
        acquisition_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get appropriate questionnaire for intake.

        Args:
            format_type: Format (web, cli, email, print)
            acquisition_id: If continuing existing acquisition

        Returns:
            Questionnaire structure
        """
        if format_type == "web":
            questionnaire = self.questionnaire.generate_web_form_json()

        elif format_type == "cli":
            questionnaire = {
                "questions": self.questionnaire.generate_cli_interview()
            }

        elif format_type == "email":
            questionnaire = {
                "template": self.questionnaire.generate_email_template()
            }

        elif format_type == "print":
            questionnaire = {
                "form": self.questionnaire.generate_print_form()
            }

        else:
            questionnaire = self.questionnaire.generate_structured_questionnaire(format_type)

        # If continuing existing acquisition, pre-fill with current data
        if acquisition_id:
            session = self.collector._load_session(acquisition_id)
            if session:
                questionnaire["current_data"] = session["data"]
                questionnaire["missing_fields"] = self._get_missing_fields(session["data"])

        return questionnaire

    def _get_missing_fields(self, current_data: Dict[str, Any]) -> List[str]:
        """Get list of missing required fields."""
        required_fields = get_all_required_fields()
        missing = []

        for field_name in required_fields:
            if field_name not in current_data or not current_data[field_name]:
                missing.append(field_name)

        return missing

    def _determine_next_steps(
        self,
        session: Dict[str, Any],
        validation: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Determine actionable next steps.

        Args:
            session: Current session
            validation: Validation results

        Returns:
            List of next step actions
        """
        next_steps = []

        # Check if data is complete
        if validation["missing_required"]:
            next_steps.append({
                "action": "provide_missing_data",
                "priority": "high",
                "description": f"Provide {len(validation['missing_required'])} missing required fields",
                "fields": validation["missing_required"][:5],  # Show first 5
                "method": "Use web form, email response, or contact contracting officer",
            })

        # Check for conflicts
        unresolved_conflicts = [
            c for c in session.get("conflicts", [])
            if not c.get("resolved", False)
        ]

        if unresolved_conflicts:
            next_steps.append({
                "action": "resolve_conflicts",
                "priority": "high",
                "description": f"Resolve {len(unresolved_conflicts)} data conflicts",
                "conflicts": unresolved_conflicts[:3],  # Show first 3
                "method": "Contact contracting officer for conflict resolution",
            })

        # Check for validation errors
        if validation["errors"]:
            next_steps.append({
                "action": "fix_validation_errors",
                "priority": "high",
                "description": f"Fix {len(validation['errors'])} validation errors",
                "errors": validation["errors"][:3],
                "method": "Correct data format or values",
            })

        # Check for warnings
        if validation["warnings"]:
            next_steps.append({
                "action": "review_warnings",
                "priority": "medium",
                "description": f"Review {len(validation['warnings'])} warnings",
                "warnings": validation["warnings"][:3],
                "method": "Verify data accuracy",
            })

        # If complete and valid, ready for processing
        if validation["is_complete"] and validation["is_valid"] and not unresolved_conflicts:
            next_steps.append({
                "action": "proceed_to_phase_a",
                "priority": "high",
                "description": "Data collection complete - ready to begin acquisition planning",
                "method": "System will automatically generate Phase A documents",
            })

        return next_steps

    def generate_intake_summary_report(
        self,
        acquisition_id: str
    ) -> str:
        """
        Generate comprehensive intake summary.

        Args:
            acquisition_id: Acquisition identifier

        Returns:
            Formatted report text
        """
        session = self.collector._load_session(acquisition_id)

        if not session:
            return "Acquisition not found"

        validation = self.validator.validate_acquisition_data(session["data"])

        lines = []

        lines.append("=" * 80)
        lines.append("ACQUISITION INTAKE SUMMARY")
        lines.append("=" * 80)
        lines.append("")

        lines.append(f"Acquisition ID: {acquisition_id}")
        lines.append(f"Created: {session['created_at']}")
        lines.append(f"Status: {session['status'].upper()}")
        lines.append(f"Completeness: {validation['completeness_score']:.1f}%")
        lines.append("")

        # Contributors
        lines.append(f"CONTRIBUTORS ({len(session['contributors'])}):")
        for contributor in session["contributors"]:
            name = contributor.get("name", "Unknown")
            role = contributor.get("role", "Unknown role")
            lines.append(f"  • {name} - {role}")
        lines.append("")

        # Key information collected
        lines.append("KEY INFORMATION:")
        key_fields = [
            "requirement_title",
            "requesting_office",
            "estimated_total_value",
            "need_by_date",
            "delivery_location_name",
        ]

        for field in key_fields:
            if field in session["data"]:
                from src.intake.data_requirements import get_field_info
                field_info = get_field_info(field)
                label = field_info["label"] if field_info else field
                value = session["data"][field]
                lines.append(f"  • {label}: {value}")
        lines.append("")

        # Completeness
        if validation["missing_required"]:
            lines.append(f"MISSING REQUIRED ({len(validation['missing_required'])}):")
            for field in validation["missing_required"][:10]:
                from src.intake.data_requirements import get_field_info
                field_info = get_field_info(field)
                label = field_info["label"] if field_info else field
                lines.append(f"  ✗ {label}")
            if len(validation["missing_required"]) > 10:
                lines.append(f"  ... and {len(validation['missing_required']) - 10} more")
            lines.append("")

        # Conflicts
        if session.get("conflicts"):
            lines.append(f"CONFLICTS ({len(session['conflicts'])}):")
            for conflict in session["conflicts"][:5]:
                resolved = "✓" if conflict.get("resolved") else "⚠"
                lines.append(f"  {resolved} {conflict['field']}: {conflict.get('resolution', 'pending')}")
            lines.append("")

        # Next steps
        next_steps = self._determine_next_steps(session, validation)
        if next_steps:
            lines.append("NEXT STEPS:")
            for step in next_steps:
                priority = step["priority"].upper()
                lines.append(f"  [{priority}] {step['description']}")
            lines.append("")

        # Ready for processing?
        if validation["is_complete"] and validation["is_valid"]:
            lines.append("✓ READY FOR PHASE A PROCESSING")
        else:
            lines.append("⚠ NOT READY - Additional information required")

        lines.append("")
        lines.append("=" * 80)

        return "\n".join(lines)


# Global instance
intake_orchestrator = IntakeOrchestrator()
