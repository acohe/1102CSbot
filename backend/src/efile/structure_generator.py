"""e-File structure generator for BIA acquisitions."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)


class EFileStructureGenerator:
    """Generate standard BIA e-File folder structure."""

    EFILE_STRUCTURE = {
        "A - ACQUISITION PLANNING": {
            "description": "Pre-solicitation planning documents",
        },
        "B - SOLICITATION": {
            "description": "Solicitation and pre-award documents",
        },
        "C - AWARD DECISION": {
            "description": "Evaluation and award decision documents",
        },
        "D - AWARD": {
            "description": "Contract award documents",
        },
        "E - POST AWARD": {
            "description": "Contract administration documents",
            "subdirs": [
                "E01 - COR Files",
                "E02 - Invoices",
                "E04 - Payment Documentation",
                "E06 - Correspondence",
                "E08 - Performance Monitoring",
            ]
        },
        "F - MODIFICATIONS": {
            "description": "Contract modifications",
            "subdirs": ["Modifications"]
        },
        "L - CHECKLIST": {
            "description": "Contract file checklists and reviews",
        },
        "Z - DRAFT DOCUMENTS": {
            "description": "Draft documents and working files",
            "subdirs": [
                "Vendor Quotes",
                "Correspondence",
                "Draft Versions",
            ]
        }
    }

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def create_full_structure(self, acquisition_id: str, base_dir: Union[str, Path]) -> Dict[str, Any]:
        base_path = Path(base_dir)
        acquisition_path = base_path / acquisition_id

        results = {
            "acquisition_id": acquisition_id,
            "base_path": str(acquisition_path),
            "folders_created": [],
            "errors": [],
        }

        try:
            acquisition_path.mkdir(parents=True, exist_ok=True)

            for folder_name, folder_info in self.EFILE_STRUCTURE.items():
                folder_path = acquisition_path / folder_name
                folder_path.mkdir(exist_ok=True)
                results["folders_created"].append(folder_name)

                # Create README
                readme_path = folder_path / "README.txt"
                readme_path.write_text(
                    f"BIA e-File Folder: {folder_name}\n"
                    f"Description: {folder_info.get('description', '')}\n"
                    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                )

                # Create subdirectories
                if "subdirs" in folder_info:
                    for subdir in folder_info["subdirs"]:
                        subdir_path = folder_path / subdir
                        subdir_path.mkdir(exist_ok=True)
                        results["folders_created"].append(f"{folder_name}/{subdir}")

        except Exception as e:
            self.logger.error(f"Error: {e}")
            results["errors"].append(str(e))

        return results


efile_structure_generator = EFileStructureGenerator()
