"""Template filler orchestrator for BIA acquisition documents."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

from src.generation.docx_generator import docx_generator
from src.generation.excel_generator import excel_generator
from src.efile.structure_generator import efile_structure_generator

logger = logging.getLogger(__name__)


class TemplateFiller:
    """Orchestrate filling of all acquisition document templates."""

    def __init__(self, templates_dir: Optional[Union[str, Path]] = None):
        """
        Initialize template filler.

        Args:
            templates_dir: Base directory for templates
        """
        self.logger = logging.getLogger(__name__)
        self.templates_dir = Path(templates_dir) if templates_dir else None

        # Default to Dropbox location if not specified
        if self.templates_dir is None:
            self.templates_dir = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/ACQ DOCUMENT TEMPLATES")

        self.docx_gen = docx_generator
        self.excel_gen = excel_generator

    def generate_phase_a_package(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_dir: Union[str, Path]
    ) -> Dict[str, Any]:
        """
        Generate complete Phase A acquisition package.

        Args:
            acquisition_data: Acquisition information
            generated_content: AI-generated document content
            output_dir: Directory to save documents

        Returns:
            Dictionary with results for each document
        """
        output_dir = Path(output_dir)

        # Always create full e-File structure
        acquisition_path = output_dir.parent  # Get acquisition root directory
        acquisition_id = acquisition_path.name

        self.logger.info(f"Creating full e-File structure for {acquisition_id}")
        structure_result = efile_structure_generator.create_full_structure(
            acquisition_id,
            acquisition_path.parent
        )

        self.logger.info(f"Created {len(structure_result['folders_created'])} folders")

        output_dir.mkdir(parents=True, exist_ok=True)

        results = {
            "success": True,
            "documents_generated": [],
            "errors": []
        }

        # Generate A04 - SOW
        try:
            sow_result = self.generate_sow(
                acquisition_data,
                generated_content.get("A04", {}),
                output_dir / "A04 - SOW.docx"
            )
            if sow_result:
                results["documents_generated"].append("A04 - SOW.docx")
            else:
                results["errors"].append("Failed to generate SOW")
        except Exception as e:
            self.logger.error(f"Error generating SOW: {e}")
            results["errors"].append(f"SOW error: {e}")

        # Generate A02 - IGE
        try:
            ige_result = self.generate_ige(
                acquisition_data,
                generated_content.get("A02", {}),
                output_dir / "A02 - IGE.xlsx"
            )
            if ige_result:
                results["documents_generated"].append("A02 - IGE.xlsx")
            else:
                results["errors"].append("Failed to generate IGE")
        except Exception as e:
            self.logger.error(f"Error generating IGE: {e}")
            results["errors"].append(f"IGE error: {e}")

        # Generate other documents
        doc_generators = {
            "A01": self.generate_pr,
            "A14": self.generate_market_research,
            "A20": self.generate_acquisition_plan,
        }

        for doc_code, generator_func in doc_generators.items():
            try:
                filename = self._get_document_filename(doc_code)
                result = generator_func(
                    acquisition_data,
                    generated_content.get(doc_code, {}),
                    output_dir / filename
                )
                if result:
                    results["documents_generated"].append(filename)
                else:
                    results["errors"].append(f"Failed to generate {doc_code}")
            except Exception as e:
                self.logger.error(f"Error generating {doc_code}: {e}")
                results["errors"].append(f"{doc_code} error: {e}")

        results["success"] = len(results["errors"]) == 0

        return results

    def generate_sow(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_path: Union[str, Path]
    ) -> bool:
        """
        Generate Statement of Work.

        Args:
            acquisition_data: Acquisition data
            generated_content: Generated SOW content
            output_path: Output file path

        Returns:
            True if successful
        """
        try:
            # Check if template exists
            template_path = self.templates_dir / "A - ACQUISITION PLANNING" / "A04 SOW" / "SOW - SUPPLIES.docx"

            if template_path.exists():
                # Use template
                self.logger.info("Using SOW template")

                # Prepare data for template
                template_data = {
                    "delivery_location": acquisition_data.get("delivery_location", ""),
                    "customer_office": acquisition_data.get("customer_office", ""),
                    "point_of_contact": acquisition_data.get("point_of_contact", ""),
                    "requirement_description": acquisition_data.get("requirement_description", ""),
                    "estimated_value": acquisition_data.get("estimated_value", ""),
                    "ige_basis": "Market research and historical pricing",
                    "delivery_address": acquisition_data.get("delivery_location", ""),
                    "delivery_date": acquisition_data.get("delivery_date", ""),
                    "quantity": acquisition_data.get("quantity", ""),
                    "sow_narrative": generated_content.get("content", ""),
                    "clin_items": self._generate_clin_items(acquisition_data),
                }

                return self.docx_gen.fill_template(template_path, output_path, template_data)
            else:
                # Create from scratch
                self.logger.info("SOW template not found, creating from scratch")

                content = generated_content.get("content", "")
                if not content:
                    content = self._generate_default_sow(acquisition_data)

                metadata = {
                    "Customer Office": acquisition_data.get("customer_office", ""),
                    "Delivery Location": acquisition_data.get("delivery_location", ""),
                    "Estimated Value": acquisition_data.get("estimated_value", ""),
                }

                return self.docx_gen.create_from_content(
                    output_path,
                    "STATEMENT OF WORK",
                    content,
                    metadata
                )

        except Exception as e:
            self.logger.error(f"Error generating SOW: {e}")
            return False

    def generate_ige(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_path: Union[str, Path]
    ) -> bool:
        """
        Generate Independent Government Estimate.

        Args:
            acquisition_data: Acquisition data
            generated_content: Generated IGE content
            output_path: Output file path

        Returns:
            True if successful
        """
        try:
            # Check for template
            template_path = self.templates_dir / "A - ACQUISITION PLANNING" / "A02 IGE" / "Supplies.xlsx"

            # Prepare IGE data
            ige_data = {
                "requirement_description": acquisition_data.get("requirement_description", ""),
                "prepared_by": "Acquisition Agent",
                "date": datetime.now().strftime("%Y-%m-%d"),
                "line_items": generated_content.get("line_items", []),
                "contingency_percent": 10,
            }

            # If no line items provided, generate default
            if not ige_data["line_items"]:
                ige_data["line_items"] = self._generate_default_ige_items(acquisition_data)

            if template_path.exists():
                # Use template
                self.logger.info("Using IGE template")
                return self.excel_gen.fill_ige_template(template_path, output_path, ige_data)
            else:
                # Create from scratch
                self.logger.info("IGE template not found, creating from scratch")
                return self.excel_gen.create_ige_from_scratch(output_path, ige_data)

        except Exception as e:
            self.logger.error(f"Error generating IGE: {e}")
            return False

    def generate_pr(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_path: Union[str, Path]
    ) -> bool:
        """Generate Purchase Requisition."""
        content = f"""PURCHASE REQUISITION

Requisition Number: {generated_content.get('pr_number', 'TBD')}
Date: {datetime.now().strftime('%Y-%m-%d')}

Requesting Office: {acquisition_data.get('customer_office', '')}
Delivery Location: {acquisition_data.get('delivery_location', '')}

Description of Requirement:
{acquisition_data.get('requirement_description', '')}

Quantity: {acquisition_data.get('quantity', '')}
Estimated Value: {acquisition_data.get('estimated_value', '')}

Funding Source: {acquisition_data.get('funding_source', '')}
Contract Type: {acquisition_data.get('contract_type', 'Firm Fixed Price')}

Requested Delivery Date: {acquisition_data.get('delivery_date', '')}

Special Requirements:
{acquisition_data.get('special_requirements', 'None')}
"""
        return self.docx_gen.create_from_content(
            output_path,
            "PURCHASE REQUISITION",
            content
        )

    def generate_market_research(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_path: Union[str, Path]
    ) -> bool:
        """Generate Market Research document."""
        content = generated_content.get("content", "")

        if not content:
            content = f"""MARKET RESEARCH REPORT

1. DESCRIPTION OF REQUIREMENT
{acquisition_data.get('requirement_description', '')}

2. ESTIMATED VALUE
{acquisition_data.get('estimated_value', '')}

3. MARKET SURVEY RESULTS
Market research conducted through industry analysis and vendor outreach.
Multiple capable suppliers identified in the commercial marketplace.

4. AVAILABLE SOURCES
Research indicates {3-5} capable suppliers in the market.
Competition expected to be robust.

5. SMALL BUSINESS OPPORTUNITIES
Requirement suitable for small business set-aside.
Multiple small business sources available.

6. BUY INDIAN ACT CONSIDERATIONS
This acquisition is subject to the Buy Indian Act.
Set-aside for Indian Economic Enterprises required.

7. PRICE REASONABLENESS
Estimated pricing based on current market rates and historical data.
Government estimate: {acquisition_data.get('estimated_value', '')}

8. RECOMMENDED ACQUISITION APPROACH
Competitive acquisition using simplified procedures.
Full and open competition under Buy Indian Act set-aside.
"""

        return self.docx_gen.create_from_content(
            output_path,
            "MARKET RESEARCH",
            content
        )

    def generate_acquisition_plan(
        self,
        acquisition_data: Dict[str, Any],
        generated_content: Dict[str, Any],
        output_path: Union[str, Path]
    ) -> bool:
        """Generate Acquisition Plan."""
        content = generated_content.get("content", "")

        if not content:
            estimated_value = acquisition_data.get("estimated_value", "")
            plan_type = "STREAMLINED ACQUISITION PLAN"

            content = f"""{plan_type}

1. ACQUISITION BACKGROUND
Requirement: {acquisition_data.get('requirement_description', '')}
Requesting Office: {acquisition_data.get('customer_office', '')}
Estimated Value: {estimated_value}
Contract Type: {acquisition_data.get('contract_type', 'Firm Fixed Price')}

2. PLAN OF ACTION
This acquisition will be conducted using simplified acquisition procedures.
Competition will be solicited through SAM.gov posting.
Contract will be awarded to lowest price technically acceptable offeror.

3. COMPETITION STRATEGY
Full and open competition under Buy Indian Act set-aside.
Minimum 3 quotes required.
Public notice on SAM.gov for minimum 14 days.

4. ACQUISITION CONSIDERATIONS
Buy Indian Act: Set-aside for Indian Economic Enterprises
Small Business: Opportunity for small business participation
Socioeconomic Programs: 8(a), SDVOSB, WOSB programs considered

5. SOURCE SELECTION
Evaluation Method: Lowest Price Technically Acceptable (LPTA)
Technical evaluation for responsiveness to SOW requirements
Price evaluation for reasonableness

6. MILESTONES
Solicitation Release: [15 days from plan approval]
Quote Closing: [30 days from plan approval]
Award: [45 days from plan approval]
Performance Period: {acquisition_data.get('delivery_date', '')} through [1 year later]

7. CONTRACT TYPE JUSTIFICATION
{acquisition_data.get('contract_type', 'Firm Fixed Price')} is appropriate because:
- Requirements are well-defined
- Performance can be measured objectively
- Risk appropriately allocated

Approval:
Contracting Officer: _____________________ Date: __________
"""

        return self.docx_gen.create_from_content(
            output_path,
            "ACQUISITION PLAN",
            content
        )

    def _generate_clin_items(self, acquisition_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate CLIN items from acquisition data."""
        return [{
            "clin": "00010",
            "quantity": acquisition_data.get("quantity", ""),
            "uom": "Gallon" if "gallon" in str(acquisition_data.get("quantity", "")).lower() else "Each",
            "manufacturer": "TBD",
            "part_number": "N/A",
            "description": acquisition_data.get("requirement_description", "")
        }]

    def _generate_default_ige_items(self, acquisition_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate default IGE line items."""
        return [{
            "item": "00010",
            "description": acquisition_data.get("requirement_description", ""),
            "quantity": "10000",
            "uom": "Gallon",
            "unit_price": "3.50",
        }]

    def _generate_default_sow(self, acquisition_data: Dict[str, Any]) -> str:
        """Generate default SOW content."""
        return f"""STATEMENT OF WORK

1. BACKGROUND
{acquisition_data.get('customer_office', '')} requires {acquisition_data.get('requirement_description', '')}.

2. SCOPE
The contractor shall provide {acquisition_data.get('requirement_description', '')}.

3. PERIOD OF PERFORMANCE
Start Date: {acquisition_data.get('delivery_date', 'TBD')}
Duration: One base year

4. PLACE OF PERFORMANCE
{acquisition_data.get('delivery_location', '')}

5. DELIVERABLES
Quantity: {acquisition_data.get('quantity', '')}
Quality Requirements: {acquisition_data.get('special_requirements', 'As specified')}

6. DELIVERY REQUIREMENTS
Delivery as needed throughout performance period.
"""

    def _get_document_filename(self, doc_code: str) -> str:
        """Get standard filename for document code."""
        doc_names = {
            "A01": "A01 - PR.docx",
            "A02": "A02 - IGE.xlsx",
            "A04": "A04 - SOW.docx",
            "A14": "A14 - Market Research.docx",
            "A18": "A18 - DI1886.docx",
            "A20": "A20 - Acquisition Plan.docx",
        }
        return doc_names.get(doc_code, f"{doc_code}.docx")


# Global instance
template_filler = TemplateFiller()
