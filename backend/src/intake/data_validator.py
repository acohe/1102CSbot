"""Data validation for acquisition intake."""

import logging
import re
from typing import Dict, List, Any, Tuple
from datetime import datetime, date

from src.intake.data_requirements import (
    ACQUISITION_DATA_REQUIREMENTS,
    get_all_required_fields,
    get_conditional_requirements,
)

logger = logging.getLogger(__name__)


class DataValidator:
    """Validate acquisition data completeness and correctness."""

    def __init__(self):
        """Initialize validator."""
        self.logger = logging.getLogger(__name__)

    def validate_acquisition_data(
        self,
        acquisition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate complete acquisition data.

        Args:
            acquisition_data: Data to validate

        Returns:
            Validation results with errors, warnings, missing fields
        """
        validation = {
            "is_complete": True,
            "is_valid": True,
            "completeness_score": 0.0,
            "missing_required": [],
            "missing_recommended": [],
            "errors": [],
            "warnings": [],
            "field_validation": {},
        }

        # Check required fields
        required_fields = get_all_required_fields()
        total_required = len(required_fields)
        provided_required = 0

        for field_name in required_fields:
            # Check if field exists and is not empty (allow False for booleans)
            if field_name in acquisition_data and not self._is_empty_value(acquisition_data[field_name]):
                provided_required += 1
            else:
                validation["missing_required"].append(field_name)
                validation["is_complete"] = False

        # Check conditional requirements
        conditional = get_conditional_requirements(acquisition_data)
        for field_name in conditional:
            # Check if field exists and is not empty (allow False for booleans)
            if field_name not in acquisition_data or self._is_empty_value(acquisition_data[field_name]):
                validation["missing_required"].append(field_name)
                validation["is_complete"] = False
            else:
                provided_required += 1

        total_required += len(conditional)

        # Calculate completeness score
        if total_required > 0:
            validation["completeness_score"] = (provided_required / total_required) * 100

        # Validate individual fields
        for field_name, value in acquisition_data.items():
            field_validation = self._validate_field(field_name, value, acquisition_data)

            if not field_validation["valid"]:
                validation["is_valid"] = False
                validation["errors"].extend(field_validation["errors"])

            if field_validation["warnings"]:
                validation["warnings"].extend(field_validation["warnings"])

            validation["field_validation"][field_name] = field_validation

        # Check logical consistency
        consistency_issues = self._check_logical_consistency(acquisition_data)
        validation["warnings"].extend(consistency_issues)

        return validation

    def _validate_field(
        self,
        field_name: str,
        value: Any,
        full_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate a single field.

        Args:
            field_name: Field name
            value: Field value
            full_data: Complete acquisition data

        Returns:
            Field validation result
        """
        field_validation = {
            "valid": True,
            "errors": [],
            "warnings": [],
        }

        # Get field info
        field_info = self._get_field_info(field_name)

        if not field_info:
            return field_validation

        # Type validation
        expected_type = field_info.get("type")

        if expected_type == "email":
            if not self._is_valid_email(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Invalid email format")

        elif expected_type == "phone":
            if not self._is_valid_phone(value):
                field_validation["warnings"].append(f"{field_name}: Phone format may be invalid")

        elif expected_type == "currency":
            if not self._is_valid_currency(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Invalid currency format")

        elif expected_type == "date":
            if not self._is_valid_date(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Invalid date format")

        elif expected_type == "number":
            if not self._is_valid_number(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Must be a number")

        # Custom validation
        validation_rule = field_info.get("validation")

        if validation_rule == "future_date":
            if not self._is_future_date(value):
                field_validation["warnings"].append(f"{field_name}: Date should be in the future")

        elif validation_rule == "positive_number":
            if not self._is_positive_number(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Must be a positive number")

        elif validation_rule == "zip_code":
            if not self._is_valid_zip(value):
                field_validation["valid"] = False
                field_validation["errors"].append(f"{field_name}: Invalid ZIP code")

        # Length validation
        if "min_length" in field_info:
            if isinstance(value, str) and len(value) < field_info["min_length"]:
                field_validation["warnings"].append(
                    f"{field_name}: Should be at least {field_info['min_length']} characters"
                )

        if "max_length" in field_info:
            if isinstance(value, str) and len(value) > field_info["max_length"]:
                field_validation["valid"] = False
                field_validation["errors"].append(
                    f"{field_name}: Exceeds maximum length of {field_info['max_length']}"
                )

        return field_validation

    def _get_field_info(self, field_name: str) -> Dict[str, Any]:
        """Get field information from requirements."""
        for category, fields in ACQUISITION_DATA_REQUIREMENTS.items():
            if field_name in fields:
                return fields[field_name]
        return None

    def _is_valid_email(self, value: Any) -> bool:
        """Validate email format."""
        if not isinstance(value, str):
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, value) is not None

    def _is_valid_phone(self, value: Any) -> bool:
        """Validate phone format."""
        if not isinstance(value, str):
            return False
        # Remove common separators
        digits = re.sub(r'[\s\-\(\)\.]', '', value)
        return len(digits) == 10 or len(digits) == 11

    def _is_valid_currency(self, value: Any) -> bool:
        """Validate currency format."""
        if isinstance(value, (int, float)):
            return value >= 0

        if isinstance(value, str):
            # Remove $, commas
            cleaned = re.sub(r'[$,]', '', value)
            try:
                float(cleaned)
                return True
            except ValueError:
                return False

        return False

    def _is_valid_date(self, value: Any) -> bool:
        """Validate date format."""
        if isinstance(value, (date, datetime)):
            return True

        if isinstance(value, str):
            # Try common date formats
            formats = ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y"]
            for fmt in formats:
                try:
                    datetime.strptime(value, fmt)
                    return True
                except ValueError:
                    continue

        return False

    def _is_valid_number(self, value: Any) -> bool:
        """Validate number format."""
        if isinstance(value, (int, float)):
            return True

        if isinstance(value, str):
            try:
                float(value.replace(",", ""))
                return True
            except ValueError:
                return False

        return False

    def _is_future_date(self, value: Any) -> bool:
        """Check if date is in the future."""
        try:
            if isinstance(value, str):
                # Parse date
                formats = ["%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y"]
                for fmt in formats:
                    try:
                        date_obj = datetime.strptime(value, fmt).date()
                        return date_obj > date.today()
                    except ValueError:
                        continue
            elif isinstance(value, datetime):
                return value.date() > date.today()
            elif isinstance(value, date):
                return value > date.today()
        except:
            pass

        return False

    def _is_positive_number(self, value: Any) -> bool:
        """Check if number is positive."""
        try:
            if isinstance(value, str):
                num = float(value.replace("$", "").replace(",", ""))
            else:
                num = float(value)

            return num > 0
        except:
            return False

    def _is_valid_zip(self, value: Any) -> bool:
        """Validate ZIP code."""
        if not isinstance(value, str):
            return False

        # 5 digit or 5+4
        pattern = r'^\d{5}(-\d{4})?$'
        return re.match(pattern, value) is not None

    def _check_logical_consistency(
        self,
        acquisition_data: Dict[str, Any]
    ) -> List[str]:
        """
        Check logical consistency between fields.

        Args:
            acquisition_data: Acquisition data

        Returns:
            List of warning messages
        """
        warnings = []

        # Check timeline consistency
        if "period_of_performance_start" in acquisition_data and \
           "period_of_performance_end" in acquisition_data:

            start = acquisition_data["period_of_performance_start"]
            end = acquisition_data["period_of_performance_end"]

            # Convert to dates for comparison
            try:
                if isinstance(start, str):
                    start = datetime.strptime(start, "%Y-%m-%d").date()
                if isinstance(end, str):
                    end = datetime.strptime(end, "%Y-%m-%d").date()

                if start >= end:
                    warnings.append("Performance end date must be after start date")
            except:
                pass

        # Check budget consistency
        if "estimated_total_value" in acquisition_data and \
           "estimated_annual_value" in acquisition_data:

            try:
                total = float(str(acquisition_data["estimated_total_value"]).replace("$", "").replace(",", ""))
                annual = float(str(acquisition_data["estimated_annual_value"]).replace("$", "").replace(",", ""))

                if annual > total:
                    warnings.append("Annual value should not exceed total value")
            except:
                pass

        # Check contact information consistency
        if "requesting_official_email" in acquisition_data and \
           "technical_poc_email" in acquisition_data:

            if acquisition_data["requesting_official_email"] == acquisition_data["technical_poc_email"]:
                warnings.append("Requesting official and technical POC have same email - confirm they are different people")

        return warnings

    def generate_validation_report(
        self,
        validation: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable validation report.

        Args:
            validation: Validation results

        Returns:
            Formatted report text
        """
        lines = []

        lines.append("=" * 80)
        lines.append("ACQUISITION DATA VALIDATION REPORT")
        lines.append("=" * 80)
        lines.append("")

        # Overall status
        if validation["is_complete"] and validation["is_valid"]:
            lines.append("✓ STATUS: COMPLETE AND VALID")
        elif validation["is_complete"]:
            lines.append("⚠ STATUS: COMPLETE BUT HAS ERRORS")
        else:
            lines.append("✗ STATUS: INCOMPLETE")

        lines.append("")
        lines.append(f"Completeness Score: {validation['completeness_score']:.1f}%")
        lines.append("")

        # Missing required fields
        if validation["missing_required"]:
            lines.append(f"MISSING REQUIRED FIELDS ({len(validation['missing_required'])}):")
            for field in validation["missing_required"]:
                field_info = self._get_field_info(field)
                label = field_info["label"] if field_info else field
                lines.append(f"  ✗ {label} ({field})")
            lines.append("")

        # Errors
        if validation["errors"]:
            lines.append(f"ERRORS ({len(validation['errors'])}):")
            for error in validation["errors"]:
                lines.append(f"  ✗ {error}")
            lines.append("")

        # Warnings
        if validation["warnings"]:
            lines.append(f"WARNINGS ({len(validation['warnings'])}):")
            for warning in validation["warnings"][:10]:
                lines.append(f"  ⚠ {warning}")
            lines.append("")

        # Actionable next steps
        if validation["missing_required"]:
            lines.append("NEXT STEPS:")
            lines.append("  1. Provide the missing required fields listed above")
            lines.append("  2. Ensure all data is accurate")
            lines.append("  3. Re-submit for validation")
            lines.append("")

        lines.append("=" * 80)

        return "\n".join(lines)

    def _is_empty_value(self, value: Any) -> bool:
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
data_validator = DataValidator()
