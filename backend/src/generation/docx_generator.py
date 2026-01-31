"""DOCX document generator for BIA acquisition templates."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from copy import deepcopy

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


class DOCXGenerator:
    """Generate DOCX documents from templates."""

    def __init__(self):
        """Initialize DOCX generator."""
        self.logger = logging.getLogger(__name__)

    def fill_template(
        self,
        template_path: Union[str, Path],
        output_path: Union[str, Path],
        data: Dict[str, Any]
    ) -> bool:
        """
        Fill a DOCX template with data.

        Args:
            template_path: Path to template file
            output_path: Path to save filled document
            data: Dictionary with field values

        Returns:
            True if successful
        """
        try:
            # Load template
            doc = Document(template_path)
            self.logger.info(f"Loaded template: {template_path}")

            # Fill labeled fields in paragraphs
            self._fill_labeled_fields(doc, data)

            # Fill tables
            self._fill_tables(doc, data)

            # Add narrative content to specific sections
            self._add_narrative_content(doc, data)

            # Save filled document
            doc.save(output_path)
            self.logger.info(f"Saved filled document: {output_path}")

            return True

        except Exception as e:
            self.logger.error(f"Error filling template: {e}")
            return False

    def _fill_labeled_fields(self, doc: Document, data: Dict[str, Any]):
        """
        Fill fields that follow labeled paragraphs.

        Pattern: "Label:" followed by blank paragraph to fill.

        Args:
            doc: Document object
            data: Field data
        """
        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()

            # Check for labeled fields
            if ':' in text and len(text) < 100:
                label = text.rstrip(':').strip()

                # Map common labels to data fields
                field_mapping = {
                    "Region/Office": "delivery_location",
                    "Division/Unit/Branch": "customer_office",
                    "Technical POC(s)": "point_of_contact",
                    "SCOPE / DESCRIPTION / PURPOSE": "requirement_description",
                    "INDEPENDENT GOVERNMENT ESTIMATE (IGE)": "estimated_value",
                    "BASIS FOR IGE": "ige_basis",
                    "DELIVERY ADDRESS / LOCATION / POINT OF CONTACT": "delivery_address",
                    "DESIRED DELIVERY DATE": "delivery_date",
                    "Brand Name Only": "brand_name_only",
                    "Brand Name or Equal": "brand_name_equal",
                    "Mandatory Source\tContract Number": "mandatory_source",
                    "List any previous contract numbers": "acquisition_history",
                }

                # If label matches, fill next paragraph
                if label in field_mapping:
                    field_name = field_mapping[label]
                    if field_name in data and data[field_name]:
                        # Fill the next non-empty paragraph or create new one
                        if i + 1 < len(doc.paragraphs):
                            next_para = doc.paragraphs[i + 1]
                            if not next_para.text.strip():
                                # Empty paragraph - fill it
                                next_para.text = str(data[field_name])
                                self.logger.debug(f"Filled {label}: {data[field_name]}")

    def _fill_tables(self, doc: Document, data: Dict[str, Any]):
        """
        Fill table cells with data.

        Args:
            doc: Document object
            data: Table data
        """
        # Check if we have CLIN (Contract Line Item Number) data
        clin_data = data.get("clin_items", [])

        if not clin_data:
            # For fuel, create simple CLIN structure
            if "requirement_description" in data:
                clin_data = self._generate_default_clins(data)

        # Fill CLIN details table (Table 1)
        if len(doc.tables) >= 1 and clin_data:
            table = doc.tables[0]

            for row_idx, clin in enumerate(clin_data, start=1):
                if row_idx < len(table.rows):
                    row = table.rows[row_idx]

                    # CLIN number (already filled)
                    # QTY
                    if len(row.cells) > 1:
                        row.cells[1].text = str(clin.get("quantity", ""))
                    # UOM (Unit of Measure)
                    if len(row.cells) > 2:
                        row.cells[2].text = clin.get("uom", "")
                    # MANUFACTURER
                    if len(row.cells) > 3:
                        row.cells[3].text = clin.get("manufacturer", "")
                    # PN# (Part Number)
                    if len(row.cells) > 4:
                        row.cells[4].text = clin.get("part_number", "")
                    # DESCRIPTION
                    if len(row.cells) > 5:
                        row.cells[5].text = clin.get("description", "")

        # Fill salient characteristics table (Table 2) if needed
        if len(doc.tables) >= 2 and data.get("salient_characteristics"):
            table = doc.tables[1]

            for row_idx, char in enumerate(data["salient_characteristics"], start=1):
                if row_idx < len(table.rows):
                    row = table.rows[row_idx]
                    if len(row.cells) > 1:
                        row.cells[1].text = char

    def _add_narrative_content(self, doc: Document, data: Dict[str, Any]):
        """
        Add narrative content to specific sections.

        For SOW, add detailed narrative after section headers.

        Args:
            doc: Document object
            data: Content data
        """
        # Add SOW narrative content if provided
        sow_content = data.get("sow_narrative")

        if sow_content:
            # Find SCOPE section and add content after it
            for i, para in enumerate(doc.paragraphs):
                if "SCOPE / DESCRIPTION / PURPOSE" in para.text:
                    # Insert narrative paragraphs after this section
                    # For now, we'll just fill the next available paragraph
                    if i + 1 < len(doc.paragraphs):
                        next_para = doc.paragraphs[i + 1]
                        if not next_para.text.strip():
                            next_para.text = sow_content

    def _generate_default_clins(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate default CLIN structure for simple acquisitions.

        Args:
            data: Acquisition data

        Returns:
            List of CLIN dictionaries
        """
        clins = []

        # For fuel, create a single CLIN
        if "requirement_description" in data:
            requirement = data["requirement_description"].lower()

            if "fuel" in requirement or "diesel" in requirement:
                clins.append({
                    "clin": "00010",
                    "quantity": data.get("quantity", ""),
                    "uom": "Gallon",
                    "manufacturer": "TBD",
                    "part_number": "N/A",
                    "description": data.get("requirement_description", "")
                })

        return clins

    def create_from_content(
        self,
        output_path: Union[str, Path],
        title: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Create a new DOCX document from scratch (no template).

        Args:
            output_path: Path to save document
            title: Document title
            content: Document content (can include newlines)
            metadata: Optional metadata dict

        Returns:
            True if successful
        """
        try:
            doc = Document()

            # Add title
            title_para = doc.add_paragraph(title)
            title_para.style = 'Title'

            # Add metadata if provided
            if metadata:
                doc.add_paragraph()  # Blank line
                for key, value in metadata.items():
                    doc.add_paragraph(f"{key}: {value}")
                doc.add_paragraph()  # Blank line

            # Add content (split by double newlines for paragraphs)
            paragraphs = content.split('\n\n')
            for para_text in paragraphs:
                if para_text.strip():
                    doc.add_paragraph(para_text.strip())

            # Save document
            doc.save(output_path)
            self.logger.info(f"Created document: {output_path}")

            return True

        except Exception as e:
            self.logger.error(f"Error creating document: {e}")
            return False

    def extract_template_fields(self, template_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Extract information about fillable fields in a template.

        Args:
            template_path: Path to template file

        Returns:
            Dictionary with template structure info
        """
        try:
            doc = Document(template_path)

            fields = {
                "labeled_fields": [],
                "tables": [],
                "total_paragraphs": len(doc.paragraphs),
                "total_tables": len(doc.tables),
            }

            # Extract labeled fields
            for para in doc.paragraphs:
                text = para.text.strip()
                if ':' in text and len(text) < 100:
                    label = text.rstrip(':').strip()
                    fields["labeled_fields"].append(label)

            # Extract table structure
            for table_idx, table in enumerate(doc.tables):
                table_info = {
                    "index": table_idx,
                    "rows": len(table.rows),
                    "columns": len(table.columns),
                    "headers": []
                }

                # Get header row
                if len(table.rows) > 0:
                    header_row = table.rows[0]
                    table_info["headers"] = [cell.text.strip() for cell in header_row.cells]

                fields["tables"].append(table_info)

            return fields

        except Exception as e:
            self.logger.error(f"Error extracting template fields: {e}")
            return {}


# Global instance
docx_generator = DOCXGenerator()
