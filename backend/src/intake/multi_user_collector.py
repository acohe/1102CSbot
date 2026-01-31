"""Multi-user data collection and synthesis for acquisitions."""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class MultiUserCollector:
    """
    Collect acquisition data from multiple users and synthesize into complete dataset.

    Supports:
    - Multiple contributors per acquisition
    - Partial data from different sources
    - Conflict resolution
    - Change tracking
    - Role-based contributions
    """

    def __init__(self, storage_dir: Optional[Path] = None):
        """Initialize multi-user collector."""
        self.logger = logging.getLogger(__name__)
        self.storage_dir = storage_dir or Path("data/acquisitions")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def create_acquisition_session(
        self,
        acquisition_id: str,
        initiator: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create new acquisition data collection session.

        Args:
            acquisition_id: Unique acquisition identifier
            initiator: Information about person starting the acquisition

        Returns:
            Session information
        """
        session = {
            "acquisition_id": acquisition_id,
            "created_at": datetime.now().isoformat(),
            "initiator": initiator,
            "contributors": [initiator],
            "status": "collecting",
            "data": {},
            "data_sources": {},  # Track who provided what
            "conflicts": [],
            "change_history": [],
            "completeness_score": 0.0,
        }

        # Save session
        self._save_session(acquisition_id, session)

        self.logger.info(f"Created acquisition session: {acquisition_id}")

        return session

    def add_contributor_data(
        self,
        acquisition_id: str,
        contributor: Dict[str, Any],
        data: Dict[str, Any],
        source: str = "web_form"
    ) -> Dict[str, Any]:
        """
        Add data from a contributor.

        Args:
            acquisition_id: Acquisition identifier
            contributor: Contributor information (name, email, role)
            data: Data provided by contributor
            source: Source type (web_form, email, chat, etc.)

        Returns:
            Updated session with synthesis results
        """
        session = self._load_session(acquisition_id)

        if not session:
            raise ValueError(f"Acquisition session not found: {acquisition_id}")

        # Add contributor if new
        if contributor not in session["contributors"]:
            session["contributors"].append(contributor)

        # Track contribution
        contribution = {
            "contributor": contributor,
            "timestamp": datetime.now().isoformat(),
            "source": source,
            "data": data,
        }

        session["change_history"].append(contribution)

        # Synthesize data
        synthesis_result = self._synthesize_data(session, data, contributor)

        session["data"] = synthesis_result["merged_data"]
        session["conflicts"] = synthesis_result["conflicts"]
        session["data_sources"] = synthesis_result["data_sources"]

        # Update completeness
        from src.intake.data_validator import data_validator
        validation = data_validator.validate_acquisition_data(session["data"])
        session["completeness_score"] = validation["completeness_score"]

        # Update status
        if validation["is_complete"]:
            session["status"] = "complete"
        else:
            session["status"] = "collecting"

        # Save updated session
        self._save_session(acquisition_id, session)

        self.logger.info(
            f"Added data from {contributor.get('name', 'unknown')} to {acquisition_id}. "
            f"Completeness: {session['completeness_score']:.1f}%"
        )

        return session

    def _synthesize_data(
        self,
        session: Dict[str, Any],
        new_data: Dict[str, Any],
        contributor: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Synthesize new data with existing data.

        Args:
            session: Current session
            new_data: New data to merge
            contributor: Who provided the data

        Returns:
            Synthesis result with merged data, conflicts, sources
        """
        merged_data = session["data"].copy()
        data_sources = session["data_sources"].copy()
        conflicts = []

        for field_name, new_value in new_data.items():
            # Skip empty values (but allow False for booleans)
            if self._is_empty_value(new_value):
                continue

            # Check if field already has data
            if field_name in merged_data and merged_data[field_name]:
                existing_value = merged_data[field_name]
                existing_source = data_sources.get(field_name, {})

                # Check for conflict
                if new_value != existing_value:
                    conflict = {
                        "field": field_name,
                        "existing_value": existing_value,
                        "existing_source": existing_source.get("contributor", "unknown"),
                        "new_value": new_value,
                        "new_source": contributor.get("name", "unknown"),
                        "timestamp": datetime.now().isoformat(),
                        "resolution": "use_new",  # Default strategy
                    }

                    # Apply resolution strategy
                    resolution_strategy = self._get_resolution_strategy(field_name, contributor)

                    if resolution_strategy == "use_new":
                        merged_data[field_name] = new_value
                        data_sources[field_name] = {
                            "contributor": contributor.get("name"),
                            "timestamp": datetime.now().isoformat(),
                            "source": "manual_override",
                        }
                        conflict["resolution"] = "use_new"

                    elif resolution_strategy == "keep_existing":
                        conflict["resolution"] = "keep_existing"
                        # Don't update

                    elif resolution_strategy == "flag_for_review":
                        conflict["resolution"] = "flag_for_review"
                        # Keep existing, but flag for manual resolution

                    conflicts.append(conflict)

            else:
                # No conflict - new field
                merged_data[field_name] = new_value
                data_sources[field_name] = {
                    "contributor": contributor.get("name"),
                    "role": contributor.get("role"),
                    "timestamp": datetime.now().isoformat(),
                }

        return {
            "merged_data": merged_data,
            "data_sources": data_sources,
            "conflicts": conflicts,
        }

    def _get_resolution_strategy(
        self,
        field_name: str,
        contributor: Dict[str, Any]
    ) -> str:
        """
        Determine conflict resolution strategy based on field and contributor role.

        Args:
            field_name: Field with conflict
            contributor: Contributor information

        Returns:
            Resolution strategy (use_new, keep_existing, flag_for_review)
        """
        contributor_role = contributor.get("role", "").lower()

        # Financial data - trust budget office
        financial_fields = ["estimated_total_value", "funding_source", "funds_certified"]
        if field_name in financial_fields and "budget" in contributor_role:
            return "use_new"

        # Technical specs - trust technical POC
        technical_fields = ["quality_standards", "technical_specifications", "quantity"]
        if field_name in technical_fields and "technical" in contributor_role:
            return "use_new"

        # Contracting info - trust contracting officer
        contracting_fields = ["contract_type", "acquisition_method"]
        if field_name in contracting_fields and "contracting" in contributor_role:
            return "use_new"

        # Default: flag for manual review
        return "flag_for_review"

    def get_session_status(self, acquisition_id: str) -> Dict[str, Any]:
        """
        Get current status of acquisition session.

        Args:
            acquisition_id: Acquisition identifier

        Returns:
            Session status
        """
        session = self._load_session(acquisition_id)

        if not session:
            return {"error": "Session not found"}

        from src.intake.data_validator import data_validator
        validation = data_validator.validate_acquisition_data(session["data"])

        status = {
            "acquisition_id": acquisition_id,
            "status": session["status"],
            "completeness_score": session["completeness_score"],
            "contributors": len(session["contributors"]),
            "conflicts": len(session["conflicts"]),
            "missing_required": validation["missing_required"],
            "is_ready": validation["is_complete"] and validation["is_valid"],
        }

        return status

    def resolve_conflict(
        self,
        acquisition_id: str,
        conflict_index: int,
        resolution: str,
        resolver: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Manually resolve a data conflict.

        Args:
            acquisition_id: Acquisition identifier
            conflict_index: Index of conflict in conflicts list
            resolution: Resolution choice (use_existing, use_new, use_custom)
            resolver: Person resolving the conflict

        Returns:
            Updated session
        """
        session = self._load_session(acquisition_id)

        if conflict_index >= len(session["conflicts"]):
            raise ValueError("Invalid conflict index")

        conflict = session["conflicts"][conflict_index]

        # Apply resolution
        if resolution == "use_existing":
            # Already using existing, just mark as resolved
            conflict["resolved"] = True
            conflict["resolved_by"] = resolver.get("name")
            conflict["resolved_at"] = datetime.now().isoformat()

        elif resolution == "use_new":
            # Update to new value
            field_name = conflict["field"]
            session["data"][field_name] = conflict["new_value"]
            session["data_sources"][field_name] = {
                "contributor": conflict["new_source"],
                "resolved_by": resolver.get("name"),
                "timestamp": datetime.now().isoformat(),
            }
            conflict["resolved"] = True
            conflict["resolved_by"] = resolver.get("name")
            conflict["resolved_at"] = datetime.now().isoformat()

        # Save session
        self._save_session(acquisition_id, session)

        return session

    def request_additional_info(
        self,
        acquisition_id: str,
        missing_fields: List[str],
        requester: Dict[str, Any],
        target_contributor: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Request additional information from contributors.

        Args:
            acquisition_id: Acquisition identifier
            missing_fields: List of missing field names
            requester: Person requesting info
            target_contributor: Specific person to ask (or None for all)

        Returns:
            Request information
        """
        session = self._load_session(acquisition_id)

        request = {
            "acquisition_id": acquisition_id,
            "requested_at": datetime.now().isoformat(),
            "requester": requester,
            "target_contributor": target_contributor,
            "missing_fields": missing_fields,
            "status": "pending",
        }

        # Add to session
        if "info_requests" not in session:
            session["info_requests"] = []

        session["info_requests"].append(request)

        # Save session
        self._save_session(acquisition_id, session)

        return request

    def _save_session(self, acquisition_id: str, session: Dict[str, Any]):
        """Save session to storage."""
        session_file = self.storage_dir / f"{acquisition_id}_session.json"

        with open(session_file, 'w') as f:
            json.dump(session, f, indent=2)

    def _load_session(self, acquisition_id: str) -> Optional[Dict[str, Any]]:
        """Load session from storage."""
        session_file = self.storage_dir / f"{acquisition_id}_session.json"

        if not session_file.exists():
            return None

        with open(session_file, 'r') as f:
            return json.load(f)

    def generate_contribution_summary(self, acquisition_id: str) -> str:
        """
        Generate summary of who contributed what.

        Args:
            acquisition_id: Acquisition identifier

        Returns:
            Formatted summary text
        """
        session = self._load_session(acquisition_id)

        if not session:
            return "Session not found"

        lines = []

        lines.append("=" * 80)
        lines.append("ACQUISITION DATA CONTRIBUTION SUMMARY")
        lines.append("=" * 80)
        lines.append("")

        lines.append(f"Acquisition ID: {acquisition_id}")
        lines.append(f"Status: {session['status'].upper()}")
        lines.append(f"Completeness: {session['completeness_score']:.1f}%")
        lines.append("")

        lines.append(f"CONTRIBUTORS ({len(session['contributors'])}):")
        for contributor in session["contributors"]:
            lines.append(f"  • {contributor.get('name', 'Unknown')} ({contributor.get('role', 'Unknown role')})")
        lines.append("")

        lines.append("DATA SOURCES BY FIELD:")
        for field_name, source_info in sorted(session["data_sources"].items()):
            contributor = source_info.get("contributor", "Unknown")
            lines.append(f"  • {field_name}: {contributor}")
        lines.append("")

        if session["conflicts"]:
            lines.append(f"CONFLICTS ({len(session['conflicts'])}):")
            for i, conflict in enumerate(session["conflicts"]):
                resolved = "✓" if conflict.get("resolved") else "⚠"
                lines.append(f"  {resolved} {conflict['field']}")
                lines.append(f"      Existing: {conflict['existing_value']} (from {conflict['existing_source']})")
                lines.append(f"      New: {conflict['new_value']} (from {conflict['new_source']})")
                if conflict.get("resolved"):
                    lines.append(f"      Resolved by: {conflict.get('resolved_by')}")
                lines.append("")

        lines.append("=" * 80)

        return "\n".join(lines)

    def _is_empty_value(self, value):
        """
        Check if a value is empty (missing data).

        IMPORTANT: This correctly handles boolean False as a valid value (not empty).

        Args:
            value: Value to check

        Returns:
            True if value is considered empty/missing
        """
        # None is empty
        if value is None:
            return True

        # Empty string is empty
        if isinstance(value, str) and value.strip() == "":
            return True

        # Boolean False is NOT empty (it's a valid value)
        if isinstance(value, bool):
            return False

        # Empty lists/dicts are empty
        if isinstance(value, (list, dict)) and len(value) == 0:
            return True

        # 0 is a valid value (not empty)
        if isinstance(value, (int, float)) and value == 0:
            return False

        # Everything else with a value is not empty
        return False


# Global instance
multi_user_collector = MultiUserCollector()
