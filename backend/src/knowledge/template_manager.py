"""Template Manager for BIA acquisition document templates."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import json
from dataclasses import dataclass, asdict

from src.generation.docx_generator import docx_generator
from src.generation.excel_generator import excel_generator

logger = logging.getLogger(__name__)


@dataclass
class TemplateMetadata:
    """Metadata for a template file."""

    template_id: str
    document_code: str  # e.g., "A04", "A02"
    document_name: str  # e.g., "Statement of Work"
    file_path: str
    file_type: str  # "docx", "xlsx", "pdf"
    category: str  # "sow", "ige", "acquisition_plan", etc.
    phase: str  # "A", "B", "C", etc.
    fillable_fields: List[str]
    table_structure: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


class TemplateManager:
    """
    Manage BIA acquisition document templates.

    Responsibilities:
    - Catalog all available templates
    - Extract template metadata (fillable fields, structure)
    - Map templates to document codes (A01, A02, etc.)
    - Provide template discovery and selection
    """

    def __init__(self, templates_base_dir: Optional[Union[str, Path]] = None):
        """
        Initialize template manager.

        Args:
            templates_base_dir: Base directory for all templates
        """
        self.logger = logging.getLogger(__name__)

        # Default to Dropbox location if not specified
        if templates_base_dir is None:
            templates_base_dir = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/ACQ DOCUMENT TEMPLATES")

        self.templates_dir = Path(templates_base_dir)
        self.docx_gen = docx_generator
        self.excel_gen = excel_generator

        # Template catalog
        self.templates: Dict[str, TemplateMetadata] = {}

        # Document code to template mapping
        self.doc_code_map: Dict[str, List[str]] = {}

        # Initialize catalog
        self._initialize_catalog()

    def _initialize_catalog(self):
        """Initialize template catalog by scanning directory."""
        self.logger.info(f"Initializing template catalog from: {self.templates_dir}")

        if not self.templates_dir.exists():
            self.logger.warning(f"Templates directory not found: {self.templates_dir}")
            return

        # Define known template locations and mappings
        self._catalog_phase_a_templates()
        self._catalog_sow_templates()

        self.logger.info(f"Cataloged {len(self.templates)} templates")

    def _catalog_phase_a_templates(self):
        """Catalog Phase A templates."""
        phase_a_dir = self.templates_dir / "A - ACQUISITION PLANNING"

        if not phase_a_dir.exists():
            self.logger.warning(f"Phase A directory not found: {phase_a_dir}")
            return

        # A01 - Purchase Requisition
        pr_templates = self._find_templates(phase_a_dir / "A01 PR", "*.docx")
        for template_path in pr_templates:
            self._register_template(
                template_path=template_path,
                document_code="A01",
                document_name="Purchase Requisition",
                category="pr",
                phase="A"
            )

        # A02 - IGE
        ige_templates = self._find_templates(phase_a_dir / "A02 IGE", "*.xlsx")
        for template_path in ige_templates:
            self._register_template(
                template_path=template_path,
                document_code="A02",
                document_name="Independent Government Estimate",
                category="ige",
                phase="A"
            )

        # A04 - SOW
        sow_templates = self._find_templates(phase_a_dir / "A04 SOW", "*.docx")
        for template_path in sow_templates:
            self._register_template(
                template_path=template_path,
                document_code="A04",
                document_name="Statement of Work",
                category="sow",
                phase="A"
            )

        # A14 - Market Research
        mr_templates = self._find_templates(phase_a_dir / "A14 Market Research", "*.doc*")
        for template_path in mr_templates:
            self._register_template(
                template_path=template_path,
                document_code="A14",
                document_name="Market Research",
                category="market_research",
                phase="A"
            )

        # A18 - DI-1886 Screening Form
        screening_templates = self._find_templates(phase_a_dir / "A18 DI-1886", "*.doc*")
        for template_path in screening_templates:
            self._register_template(
                template_path=template_path,
                document_code="A18",
                document_name="DI-1886 Acquisition Screening Form",
                category="screening",
                phase="A"
            )

        # A20 - Acquisition Plan
        ap_templates = self._find_templates(phase_a_dir / "A20 Acquisition Plan", "*.doc*")
        for template_path in ap_templates:
            self._register_template(
                template_path=template_path,
                document_code="A20",
                document_name="Acquisition Plan",
                category="acquisition_plan",
                phase="A"
            )

        # A22 - Buy Indian Deviation
        deviation_templates = self._find_templates(phase_a_dir / "A22 Buy Indian Deviation", "*.doc*")
        for template_path in deviation_templates:
            self._register_template(
                template_path=template_path,
                document_code="A22",
                document_name="Buy Indian Act Deviation",
                category="buy_indian_deviation",
                phase="A"
            )

    def _catalog_sow_templates(self):
        """Catalog specialized SOW templates."""
        # This would catalog the 17 service-specific SOW templates
        # For now, we've already cataloged the main SOW templates above
        pass

    def _find_templates(self, directory: Path, pattern: str) -> List[Path]:
        """
        Find template files in a directory.

        Args:
            directory: Directory to search
            pattern: File pattern (e.g., "*.docx")

        Returns:
            List of template file paths
        """
        if not directory.exists():
            return []

        templates = list(directory.glob(pattern))
        return templates

    def _register_template(
        self,
        template_path: Path,
        document_code: str,
        document_name: str,
        category: str,
        phase: str,
        notes: Optional[str] = None
    ):
        """
        Register a template in the catalog.

        Args:
            template_path: Path to template file
            document_code: Document code (e.g., "A04")
            document_name: Human-readable name
            category: Template category
            phase: Acquisition phase
            notes: Optional notes
        """
        if not template_path.exists():
            self.logger.warning(f"Template not found: {template_path}")
            return

        # Generate template ID
        template_id = f"{document_code}_{template_path.stem}"

        # Determine file type
        file_type = template_path.suffix.lstrip('.')

        # Extract fillable fields
        fillable_fields = []
        table_structure = None

        try:
            if file_type in ['docx', 'doc']:
                # Extract DOCX fields
                fields_info = self.docx_gen.extract_template_fields(template_path)
                fillable_fields = fields_info.get("labeled_fields", [])
                table_structure = fields_info.get("tables", [])
            elif file_type in ['xlsx', 'xls']:
                # Extract Excel fields (basic detection)
                fillable_fields = ["line_items", "header_info", "totals"]
        except Exception as e:
            self.logger.warning(f"Could not extract fields from {template_path}: {e}")

        # Create metadata
        metadata = TemplateMetadata(
            template_id=template_id,
            document_code=document_code,
            document_name=document_name,
            file_path=str(template_path),
            file_type=file_type,
            category=category,
            phase=phase,
            fillable_fields=fillable_fields,
            table_structure=table_structure,
            notes=notes
        )

        # Store in catalog
        self.templates[template_id] = metadata

        # Update document code mapping
        if document_code not in self.doc_code_map:
            self.doc_code_map[document_code] = []
        self.doc_code_map[document_code].append(template_id)

        self.logger.debug(f"Registered template: {template_id} ({document_name})")

    def get_template(self, document_code: str, subcategory: Optional[str] = None) -> Optional[TemplateMetadata]:
        """
        Get template for a document code.

        Args:
            document_code: Document code (e.g., "A04")
            subcategory: Optional subcategory filter (e.g., "supplies", "services")

        Returns:
            Template metadata or None
        """
        template_ids = self.doc_code_map.get(document_code, [])

        if not template_ids:
            self.logger.warning(f"No templates found for document code: {document_code}")
            return None

        # If subcategory specified, filter by it
        if subcategory:
            for template_id in template_ids:
                template = self.templates[template_id]
                if subcategory.lower() in template.file_path.lower():
                    return template

        # Return first template
        return self.templates[template_ids[0]]

    def get_template_by_id(self, template_id: str) -> Optional[TemplateMetadata]:
        """
        Get template by ID.

        Args:
            template_id: Template identifier

        Returns:
            Template metadata or None
        """
        return self.templates.get(template_id)

    def list_templates(self, document_code: Optional[str] = None, phase: Optional[str] = None) -> List[TemplateMetadata]:
        """
        List available templates.

        Args:
            document_code: Filter by document code
            phase: Filter by phase

        Returns:
            List of template metadata
        """
        templates = list(self.templates.values())

        if document_code:
            templates = [t for t in templates if t.document_code == document_code]

        if phase:
            templates = [t for t in templates if t.phase == phase]

        return templates

    def get_template_fields(self, document_code: str) -> List[str]:
        """
        Get fillable fields for a document type.

        Args:
            document_code: Document code

        Returns:
            List of field names
        """
        template = self.get_template(document_code)

        if template:
            return template.fillable_fields

        return []

    def get_template_path(self, document_code: str, subcategory: Optional[str] = None) -> Optional[Path]:
        """
        Get template file path.

        Args:
            document_code: Document code
            subcategory: Optional subcategory

        Returns:
            Path to template file or None
        """
        template = self.get_template(document_code, subcategory)

        if template:
            return Path(template.file_path)

        return None

    def map_data_to_fields(self, document_code: str, acquisition_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map acquisition data to template fields.

        Args:
            document_code: Document code
            acquisition_data: Acquisition data dictionary

        Returns:
            Mapped field data
        """
        template = self.get_template(document_code)

        if not template:
            return {}

        # Common field mappings
        field_map = {
            # Header fields
            "requirement_description": acquisition_data.get("requirement_description", ""),
            "customer_office": acquisition_data.get("customer_office", ""),
            "delivery_location": acquisition_data.get("delivery_location", ""),
            "estimated_value": acquisition_data.get("estimated_value", ""),
            "quantity": acquisition_data.get("quantity", ""),
            "delivery_date": acquisition_data.get("delivery_date", ""),
            "contract_type": acquisition_data.get("contract_type", "Firm Fixed Price"),
            "funding_source": acquisition_data.get("funding_source", ""),
            "special_requirements": acquisition_data.get("special_requirements", ""),
            "point_of_contact": acquisition_data.get("point_of_contact", ""),

            # Metadata
            "prepared_by": "Acquisition Agent",
            "date": "TBD",
        }

        return field_map

    def validate_template_compatibility(self, template_path: Path, document_code: str) -> bool:
        """
        Validate that a template is compatible with expected structure.

        Args:
            template_path: Path to template
            document_code: Expected document code

        Returns:
            True if compatible
        """
        try:
            # Extract template structure
            if template_path.suffix in ['.docx', '.doc']:
                fields_info = self.docx_gen.extract_template_fields(template_path)

                # Check if it has expected fields for this document type
                expected_fields = self._get_expected_fields(document_code)

                labeled_fields = fields_info.get("labeled_fields", [])

                # Check if at least some expected fields are present
                found_fields = [f for f in expected_fields if any(f.lower() in lf.lower() for lf in labeled_fields)]

                return len(found_fields) > 0

            return True

        except Exception as e:
            self.logger.error(f"Error validating template: {e}")
            return False

    def _get_expected_fields(self, document_code: str) -> List[str]:
        """
        Get expected fields for a document type.

        Args:
            document_code: Document code

        Returns:
            List of expected field names
        """
        expected_fields_map = {
            "A01": ["Requirement", "Delivery Location", "Estimated Value"],
            "A02": ["Item", "Quantity", "Unit Price"],
            "A04": ["SCOPE", "DESCRIPTION", "PURPOSE", "DELIVERABLES"],
            "A14": ["Market Survey", "Sources", "Price Reasonableness"],
            "A20": ["Acquisition Background", "Plan of Action", "Competition"],
        }

        return expected_fields_map.get(document_code, [])

    def export_catalog(self, output_path: Union[str, Path]):
        """
        Export template catalog to JSON file.

        Args:
            output_path: Path to save catalog
        """
        catalog_data = {
            template_id: template.to_dict()
            for template_id, template in self.templates.items()
        }

        with open(output_path, 'w') as f:
            json.dump(catalog_data, f, indent=2)

        self.logger.info(f"Exported template catalog to: {output_path}")


# Global instance
template_manager = TemplateManager()
