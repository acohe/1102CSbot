"""Excel document generator for BIA acquisition templates (IGE, cost estimates)."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


class ExcelGenerator:
    """Generate Excel documents from templates."""

    def __init__(self):
        """Initialize Excel generator."""
        self.logger = logging.getLogger(__name__)

    def fill_ige_template(
        self,
        template_path: Union[str, Path],
        output_path: Union[str, Path],
        data: Dict[str, Any]
    ) -> bool:
        """
        Fill an IGE (Independent Government Estimate) template.

        Args:
            template_path: Path to template file
            output_path: Path to save filled document
            data: Dictionary with IGE data

        Returns:
            True if successful
        """
        try:
            # Load template
            workbook = openpyxl.load_workbook(template_path)
            sheet = workbook.active
            self.logger.info(f"Loaded IGE template: {template_path}")

            # Fill header information
            self._fill_ige_header(sheet, data)

            # Fill line items
            self._fill_ige_line_items(sheet, data)

            # Update totals (formulas should auto-calculate)

            # Save filled workbook
            workbook.save(output_path)
            self.logger.info(f"Saved filled IGE: {output_path}")

            return True

        except Exception as e:
            self.logger.error(f"Error filling IGE template: {e}")
            return False

    def _fill_ige_header(self, sheet: Any, data: Dict[str, Any]):
        """
        Fill IGE header fields.

        Args:
            sheet: Worksheet object
            data: Header data
        """
        # Common IGE header fields (adjust based on actual template)
        header_mapping = {
            "A1": data.get("title", "INDEPENDENT GOVERNMENT ESTIMATE"),
            "A2": f"Requirement: {data.get('requirement_description', '')}",
            "A3": f"Prepared by: {data.get('prepared_by', '')}",
            "A4": f"Date: {data.get('date', datetime.now().strftime('%Y-%m-%d'))}",
        }

        # Try to fill header cells
        for cell_ref, value in header_mapping.items():
            try:
                if value:
                    sheet[cell_ref] = value
            except Exception as e:
                self.logger.debug(f"Could not fill {cell_ref}: {e}")

    def _fill_ige_line_items(self, sheet: Any, data: Dict[str, Any]):
        """
        Fill IGE line items.

        Args:
            sheet: Worksheet object
            data: Line item data
        """
        line_items = data.get("line_items", [])

        if not line_items:
            return

        # Find the line items table (usually starts around row 6-10)
        # Look for header row with "Item", "Quantity", "Unit Price", etc.
        start_row = self._find_line_items_start(sheet)

        if start_row is None:
            self.logger.warning("Could not find line items table in template")
            return

        # Fill each line item
        for idx, item in enumerate(line_items):
            row_num = start_row + idx

            # Typical IGE columns: Item, Description, Qty, UOM, Unit Price, Extended Cost
            # Adjust column letters based on actual template structure

            # Try common column patterns
            try:
                # Column A: Line number or CLIN
                if "item" in item or "clin" in item:
                    sheet[f"A{row_num}"] = item.get("item", item.get("clin", ""))

                # Column B: Description
                if "description" in item:
                    sheet[f"B{row_num}"] = item["description"]

                # Column C: Quantity
                if "quantity" in item or "qty" in item:
                    qty_col = "C"
                    qty_value = item.get("quantity", item.get("qty", 0))
                    # Remove commas and convert to number
                    if isinstance(qty_value, str):
                        qty_value = qty_value.replace(",", "")
                    sheet[f"{qty_col}{row_num}"] = float(qty_value) if qty_value else 0

                # Column D: Unit of Measure
                if "uom" in item or "unit" in item:
                    sheet[f"D{row_num}"] = item.get("uom", item.get("unit", ""))

                # Column E: Unit Price
                if "unit_price" in item or "price" in item:
                    price_col = "E"
                    price_value = item.get("unit_price", item.get("price", 0))
                    # Remove $ and commas
                    if isinstance(price_value, str):
                        price_value = price_value.replace("$", "").replace(",", "")
                    sheet[f"{price_col}{row_num}"] = float(price_value) if price_value else 0

                # Column F: Extended Cost (usually a formula, but we can fill if provided)
                if "extended_cost" in item:
                    extended_value = item["extended_cost"]
                    if isinstance(extended_value, str):
                        extended_value = extended_value.replace("$", "").replace(",", "")
                    sheet[f"F{row_num}"] = float(extended_value) if extended_value else 0

            except Exception as e:
                self.logger.warning(f"Error filling line item {idx}: {e}")

    def _find_line_items_start(self, sheet: Any) -> Optional[int]:
        """
        Find the starting row of the line items table.

        Args:
            sheet: Worksheet object

        Returns:
            Row number or None
        """
        # Look for header keywords in first 20 rows
        keywords = ["item", "description", "quantity", "qty", "unit price", "price"]

        for row_num in range(1, 21):
            for col_num in range(1, 10):
                cell_value = str(sheet.cell(row_num, col_num).value or "").lower()

                # If we find keywords, the data starts in next row
                if any(keyword in cell_value for keyword in keywords):
                    return row_num + 1

        return None

    def create_ige_from_scratch(
        self,
        output_path: Union[str, Path],
        data: Dict[str, Any]
    ) -> bool:
        """
        Create IGE from scratch without template.

        Args:
            output_path: Path to save file
            data: IGE data

        Returns:
            True if successful
        """
        try:
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.title = "IGE"

            # Title
            sheet["A1"] = "INDEPENDENT GOVERNMENT ESTIMATE"
            sheet["A1"].font = Font(size=14, bold=True)

            # Header info
            sheet["A3"] = f"Requirement: {data.get('requirement_description', '')}"
            sheet["A4"] = f"Prepared by: {data.get('prepared_by', 'Acquisition Agent')}"
            sheet["A5"] = f"Date: {datetime.now().strftime('%Y-%m-%d')}"

            # Table headers
            headers = ["Item", "Description", "Qty", "UOM", "Unit Price", "Extended Cost"]
            start_row = 7

            for col_idx, header in enumerate(headers, start=1):
                cell = sheet.cell(start_row, col_idx)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")

            # Line items
            line_items = data.get("line_items", [])
            current_row = start_row + 1

            for item in line_items:
                sheet.cell(current_row, 1).value = item.get("item", "")
                sheet.cell(current_row, 2).value = item.get("description", "")

                # Quantity
                qty = item.get("quantity", item.get("qty", 0))
                if isinstance(qty, str):
                    qty = float(qty.replace(",", ""))
                sheet.cell(current_row, 3).value = qty

                # UOM
                sheet.cell(current_row, 4).value = item.get("uom", item.get("unit", ""))

                # Unit Price
                price = item.get("unit_price", item.get("price", 0))
                if isinstance(price, str):
                    price = float(price.replace("$", "").replace(",", ""))
                sheet.cell(current_row, 5).value = price
                sheet.cell(current_row, 5).number_format = '$#,##0.00'

                # Extended Cost (formula)
                qty_cell = get_column_letter(3) + str(current_row)
                price_cell = get_column_letter(5) + str(current_row)
                sheet.cell(current_row, 6).value = f"={qty_cell}*{price_cell}"
                sheet.cell(current_row, 6).number_format = '$#,##0.00'

                current_row += 1

            # Totals
            total_row = current_row + 1
            sheet.cell(total_row, 5).value = "Subtotal:"
            sheet.cell(total_row, 5).font = Font(bold=True)

            # Sum formula
            first_row = start_row + 1
            last_row = current_row - 1
            sheet.cell(total_row, 6).value = f"=SUM(F{first_row}:F{last_row})"
            sheet.cell(total_row, 6).number_format = '$#,##0.00'
            sheet.cell(total_row, 6).font = Font(bold=True)

            # Contingency
            if "contingency_percent" in data:
                cont_row = total_row + 1
                cont_pct = data["contingency_percent"]
                sheet.cell(cont_row, 5).value = f"Contingency ({cont_pct}%):"
                sheet.cell(cont_row, 6).value = f"=F{total_row}*{cont_pct/100}"
                sheet.cell(cont_row, 6).number_format = '$#,##0.00'

                # Grand Total
                grand_row = cont_row + 1
                sheet.cell(grand_row, 5).value = "Total Estimate:"
                sheet.cell(grand_row, 5).font = Font(bold=True)
                sheet.cell(grand_row, 6).value = f"=F{total_row}+F{cont_row}"
                sheet.cell(grand_row, 6).number_format = '$#,##0.00'
                sheet.cell(grand_row, 6).font = Font(bold=True)

            # Column widths
            sheet.column_dimensions['A'].width = 10
            sheet.column_dimensions['B'].width = 40
            sheet.column_dimensions['C'].width = 10
            sheet.column_dimensions['D'].width = 10
            sheet.column_dimensions['E'].width = 12
            sheet.column_dimensions['F'].width = 15

            # Save workbook
            workbook.save(output_path)
            self.logger.info(f"Created IGE from scratch: {output_path}")

            return True

        except Exception as e:
            self.logger.error(f"Error creating IGE: {e}")
            return False


# Global instance
excel_generator = ExcelGenerator()
