"""Interactive acquisition questionnaire generator."""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from src.intake.data_requirements import (
    ACQUISITION_DATA_REQUIREMENTS,
    RequirementCategory,
    get_all_required_fields,
    get_conditional_requirements,
)

logger = logging.getLogger(__name__)


class AcquisitionQuestionnaire:
    """
    Generate and manage interactive acquisition questionnaires.

    Supports multiple formats:
    - CLI interactive
    - Web form JSON
    - Email template
    - Structured interview
    """

    def __init__(self):
        """Initialize questionnaire generator."""
        self.logger = logging.getLogger(__name__)

    def generate_structured_questionnaire(
        self,
        format_type: str = "cli"
    ) -> Dict[str, Any]:
        """
        Generate complete structured questionnaire.

        Args:
            format_type: Output format (cli, web, email, print)

        Returns:
            Questionnaire structure
        """
        questionnaire = {
            "title": "BIA Acquisition Requirements Questionnaire",
            "description": "Please provide detailed information about your acquisition need",
            "generated_at": datetime.now().isoformat(),
            "sections": []
        }

        # Generate sections for each category
        for category in RequirementCategory:
            section = self._generate_section(category, format_type)
            questionnaire["sections"].append(section)

        return questionnaire

    def _generate_section(
        self,
        category: RequirementCategory,
        format_type: str
    ) -> Dict[str, Any]:
        """Generate a questionnaire section."""
        fields = ACQUISITION_DATA_REQUIREMENTS[category]

        section = {
            "category": category.value,
            "title": self._get_category_title(category),
            "description": self._get_category_description(category),
            "questions": []
        }

        for field_name, field_info in fields.items():
            question = self._generate_question(field_name, field_info, format_type)
            section["questions"].append(question)

        return section

    def _generate_question(
        self,
        field_name: str,
        field_info: Dict[str, Any],
        format_type: str
    ) -> Dict[str, Any]:
        """Generate a single question."""
        question = {
            "field_name": field_name,
            "label": field_info["label"],
            "description": field_info.get("description", ""),
            "required": field_info.get("required", False),
            "type": field_info["type"],
        }

        # Add type-specific fields
        if "options" in field_info:
            question["options"] = field_info["options"]

        if "examples" in field_info:
            question["examples"] = field_info["examples"]

        if "validation" in field_info:
            question["validation"] = field_info["validation"]

        # Add format-specific rendering hints
        if format_type == "cli":
            question["prompt"] = self._generate_cli_prompt(field_info)
        elif format_type == "web":
            question["widget"] = self._get_web_widget(field_info["type"])

        return question

    def _get_category_title(self, category: RequirementCategory) -> str:
        """Get human-readable title for category."""
        titles = {
            RequirementCategory.STAKEHOLDERS: "WHO - People and Organizations",
            RequirementCategory.REQUIREMENT_DETAILS: "WHAT - Requirement Description",
            RequirementCategory.LOCATION: "WHERE - Location Details",
            RequirementCategory.TIMELINE: "WHEN - Timeline and Urgency",
            RequirementCategory.FINANCIAL: "HOW MUCH - Budget and Funding",
            RequirementCategory.BASIC_INFO: "HOW - Acquisition Method",
            RequirementCategory.COMPLIANCE: "Compliance and Special Requirements",
            RequirementCategory.TECHNICAL_SPECS: "Technical Specifications",
        }
        return titles.get(category, category.value)

    def _get_category_description(self, category: RequirementCategory) -> str:
        """Get description for category."""
        descriptions = {
            RequirementCategory.STAKEHOLDERS: "Identify all people involved in this acquisition",
            RequirementCategory.REQUIREMENT_DETAILS: "Describe what you need in detail",
            RequirementCategory.LOCATION: "Specify where this will be delivered or performed",
            RequirementCategory.TIMELINE: "Provide timeline and deadlines",
            RequirementCategory.FINANCIAL: "Provide budget and funding information",
            RequirementCategory.BASIC_INFO: "Specify acquisition approach",
            RequirementCategory.COMPLIANCE: "Address compliance requirements",
        }
        return descriptions.get(category, "")

    def _generate_cli_prompt(self, field_info: Dict[str, Any]) -> str:
        """Generate CLI prompt text."""
        prompt_parts = [field_info["label"]]

        if field_info.get("description"):
            prompt_parts.append(f"  ({field_info['description']})")

        if field_info.get("examples"):
            examples = ", ".join(field_info["examples"][:2])
            prompt_parts.append(f"  Examples: {examples}")

        if field_info.get("required"):
            prompt_parts.append("  [REQUIRED]")

        return "\n".join(prompt_parts)

    def _get_web_widget(self, field_type: str) -> str:
        """Get appropriate web form widget."""
        widget_map = {
            "text": "text_input",
            "textarea": "text_area",
            "email": "email_input",
            "phone": "phone_input",
            "currency": "currency_input",
            "date": "date_picker",
            "select": "dropdown",
            "boolean": "checkbox",
            "number": "number_input",
        }
        return widget_map.get(field_type, "text_input")

    def generate_email_template(self) -> str:
        """
        Generate email template for requesting information.

        Returns:
            Email body text
        """
        template = """Subject: Acquisition Requirements - Information Needed

Dear [Requesting Official],

Thank you for submitting your acquisition request. To proceed with the acquisition planning process, we need the following information:

====================
WHO - PEOPLE INVOLVED
====================

1. Requesting Office/Department: _______________________________________
2. Requesting Official Name: ___________________________________________
3. Title: ______________________________________________________________
4. Email: ______________________________________________________________
5. Phone: ______________________________________________________________
6. Technical Point of Contact: _________________________________________
7. Technical POC Email: ________________________________________________
8. Technical POC Phone: ________________________________________________
9. End Users/Beneficiaries: ____________________________________________

====================
WHAT - REQUIREMENT
====================

10. Acquisition Title: _________________________________________________
11. Detailed Description (be specific):
    ____________________________________________________________________
    ____________________________________________________________________
    ____________________________________________________________________

12. Type of Acquisition:
    [ ] Goods/Supplies/Equipment
    [ ] Services
    [ ] Construction
    [ ] IT Systems/Software
    [ ] Other: _________________________________________________________

13. Purpose/Justification (WHY is this needed?):
    ____________________________________________________________________
    ____________________________________________________________________

14. Quantity Needed: ___________________________________________________
15. Unit of Measure: ___________________________________________________
16. Quality Standards/Specifications:
    ____________________________________________________________________
    ____________________________________________________________________

17. Brand Name Preference:
    [ ] No preference
    [ ] Brand name or equal: ___________________________________________
    [ ] Brand name only (requires justification): ______________________

====================
WHERE - LOCATION
====================

18. Delivery/Performance Location: _____________________________________
19. Street Address: ____________________________________________________
20. City: ______________________________________________________________
21. State: _____________________________________________________________
22. ZIP Code: __________________________________________________________
23. Special Delivery Instructions:
    ____________________________________________________________________

====================
WHEN - TIMELINE
====================

24. Need By Date (latest): ____________________________________________
25. Desired Award Date: ________________________________________________
26. Performance Start Date: ____________________________________________
27. Performance End Date: ______________________________________________
28. Option Periods (if multi-year): ____________________________________

29. Urgency Level:
    [ ] Routine
    [ ] Priority
    [ ] Urgent
    [ ] Emergency

30. Consequences of Delay:
    ____________________________________________________________________

====================
HOW MUCH - BUDGET
====================

31. Estimated Total Value: $____________________________________________
32. Basis of Estimate (how did you calculate this?):
    ____________________________________________________________________
    ____________________________________________________________________

33. Funding Source: ____________________________________________________
34. Funding Fiscal Year: _______________________________________________
35. Are funds certified/available? [ ] Yes [ ] No
36. Budget POC Name: ___________________________________________________
37. Budget POC Email: __________________________________________________

====================
COMPLIANCE
====================

38. Background Investigation Required? [ ] Yes [ ] No
39. Known Indian Economic Enterprise Vendors:
    ____________________________________________________________________

40. Special Insurance Requirements:
    ____________________________________________________________________

41. Safety/Environmental Requirements:
    ____________________________________________________________________

====================
ATTACHMENTS
====================

Please attach:
- Previous contract (if renewal/replacement)
- Technical specifications or drawings
- Market research or vendor quotes (if available)
- Budget certification

====================

Please complete this form and return to: [contracting_email@bia.gov]

For questions, contact: [Contracting Officer Name] at [phone/email]

Thank you,
BIA Acquisitions Office
"""
        return template

    def generate_cli_interview(self) -> List[Dict[str, Any]]:
        """
        Generate CLI interview script.

        Returns:
            List of questions for CLI interaction
        """
        questions = []

        for category in RequirementCategory:
            fields = ACQUISITION_DATA_REQUIREMENTS[category]

            # Add section header
            questions.append({
                "type": "header",
                "text": f"\n{'='*60}\n{self._get_category_title(category)}\n{'='*60}\n",
            })

            for field_name, field_info in fields.items():
                questions.append({
                    "type": "question",
                    "field_name": field_name,
                    "prompt": self._generate_cli_prompt(field_info),
                    "field_type": field_info["type"],
                    "required": field_info.get("required", False),
                    "validation": field_info.get("validation"),
                    "options": field_info.get("options"),
                })

        return questions

    def generate_web_form_json(self) -> Dict[str, Any]:
        """
        Generate JSON structure for web form.

        Returns:
            Web form configuration
        """
        form = {
            "formId": "acquisition_requirements",
            "title": "BIA Acquisition Requirements Form",
            "submitUrl": "/api/acquisitions/intake",
            "pages": []
        }

        # Create multi-page form
        for category in RequirementCategory:
            page = {
                "pageId": category.value,
                "title": self._get_category_title(category),
                "description": self._get_category_description(category),
                "fields": []
            }

            fields = ACQUISITION_DATA_REQUIREMENTS[category]

            for field_name, field_info in fields.items():
                field = {
                    "fieldId": field_name,
                    "label": field_info["label"],
                    "description": field_info.get("description", ""),
                    "type": field_info["type"],
                    "required": field_info.get("required", False),
                    "widget": self._get_web_widget(field_info["type"]),
                }

                if "options" in field_info:
                    field["options"] = field_info["options"]

                if "examples" in field_info:
                    field["placeholder"] = field_info["examples"][0]

                if "validation" in field_info:
                    field["validation"] = field_info["validation"]

                page["fields"].append(field)

            form["pages"].append(page)

        return form

    def generate_print_form(self) -> str:
        """
        Generate printable PDF form template.

        Returns:
            Formatted text for PDF conversion
        """
        form_text = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                 BIA ACQUISITION REQUIREMENTS FORM                            ║
║                        Bureau of Indian Affairs                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

INSTRUCTIONS: Please fill out all required fields (*) completely. For assistance,
contact your Contracting Officer.

"""
        for category in RequirementCategory:
            form_text += f"\n{'='*80}\n"
            form_text += f"{self._get_category_title(category)}\n"
            form_text += f"{'='*80}\n\n"

            fields = ACQUISITION_DATA_REQUIREMENTS[category]

            for i, (field_name, field_info) in enumerate(fields.items(), 1):
                required_marker = "*" if field_info.get("required") else ""
                form_text += f"{i}. {field_info['label']}{required_marker}\n"

                if field_info.get("description"):
                    form_text += f"   {field_info['description']}\n"

                # Add input area
                if field_info["type"] == "textarea":
                    form_text += "   " + "_" * 70 + "\n"
                    form_text += "   " + "_" * 70 + "\n"
                    form_text += "   " + "_" * 70 + "\n"
                elif field_info["type"] == "select":
                    for option in field_info.get("options", []):
                        label = option if isinstance(option, str) else option.get("label", "")
                        form_text += f"   [ ] {label}\n"
                else:
                    form_text += "   " + "_" * 70 + "\n"

                form_text += "\n"

        form_text += """
═══════════════════════════════════════════════════════════════════════════════

CERTIFICATION:

I certify that the information provided is accurate and complete to the best
of my knowledge.

Signature: _________________________ Date: _________________

Print Name: _________________________

Title: _________________________

═══════════════════════════════════════════════════════════════════════════════
"""
        return form_text


# Global instance
acquisition_questionnaire = AcquisitionQuestionnaire()
