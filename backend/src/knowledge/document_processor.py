"""Document processing pipeline for BIA acquisition documents."""

import logging
import mimetypes
from pathlib import Path
from typing import Any, Optional, Union

import docx
import fitz  # PyMuPDF
from openpyxl import load_workbook
from pptx import Presentation

from config.development import settings

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents and extract text content."""

    def __init__(self):
        """Initialize document processor."""
        self.supported_extensions = settings.SUPPORTED_EXTENSIONS

    def process_file(self, file_path: Union[str, Path]) -> dict[str, Any]:
        """
        Process a document file and extract content.

        Args:
            file_path: Path to document file

        Returns:
            Dict containing extracted content and metadata
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Get file metadata
        metadata = self._extract_metadata(file_path)

        # Extract text based on file type
        extension = file_path.suffix.lower()

        try:
            if extension == ".pdf":
                text = self._process_pdf(file_path)
            elif extension in [".docx", ".doc"]:
                text = self._process_docx(file_path)
            elif extension in [".xlsx", ".xls"]:
                text = self._process_excel(file_path)
            elif extension in [".pptx", ".ppt"]:
                text = self._process_pptx(file_path)
            elif extension in [".txt", ".md"]:
                text = self._process_text(file_path)
            else:
                logger.warning(f"Unsupported file type: {extension}")
                text = ""

            metadata["text_length"] = len(text)
            metadata["extraction_success"] = True

            return {
                "success": True,
                "file_path": str(file_path),
                "text": text,
                "metadata": metadata,
            }

        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            metadata["extraction_success"] = False
            metadata["error"] = str(e)
            return {
                "success": False,
                "file_path": str(file_path),
                "text": "",
                "metadata": metadata,
            }

    def _extract_metadata(self, file_path: Path) -> dict[str, Any]:
        """Extract file metadata."""
        stat = file_path.stat()
        mime_type, _ = mimetypes.guess_type(str(file_path))

        return {
            "file_name": file_path.name,
            "file_size": stat.st_size,
            "mime_type": mime_type,
            "extension": file_path.suffix.lower(),
            "created_at": stat.st_ctime,
            "modified_at": stat.st_mtime,
        }

    def _process_pdf(self, file_path: Path) -> str:
        """Extract text from PDF using PyMuPDF."""
        text_content = []

        try:
            doc = fitz.open(file_path)

            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                text_content.append(text)

            doc.close()

        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")
            raise

        return "\n\n".join(text_content)

    def _process_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            # Also extract text from tables
            table_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells]
                    table_text.append(" | ".join(row_text))

            all_text = paragraphs + table_text
            return "\n\n".join(all_text)

        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {e}")
            raise

    def _process_excel(self, file_path: Path) -> str:
        """Extract text from Excel file."""
        try:
            workbook = load_workbook(file_path, read_only=True, data_only=True)
            text_content = []

            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text_content.append(f"Sheet: {sheet_name}")

                for row in sheet.iter_rows(values_only=True):
                    row_text = [str(cell) if cell is not None else "" for cell in row]
                    if any(row_text):  # Skip empty rows
                        text_content.append(" | ".join(row_text))

            workbook.close()
            return "\n".join(text_content)

        except Exception as e:
            logger.error(f"Error reading Excel {file_path}: {e}")
            raise

    def _process_pptx(self, file_path: Path) -> str:
        """Extract text from PowerPoint file."""
        try:
            prs = Presentation(file_path)
            text_content = []

            for slide_num, slide in enumerate(prs.slides, 1):
                text_content.append(f"Slide {slide_num}:")

                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        text_content.append(shape.text)

            return "\n\n".join(text_content)

        except Exception as e:
            logger.error(f"Error reading PPTX {file_path}: {e}")
            raise

    def _process_text(self, file_path: Path) -> str:
        """Extract text from plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading text file {file_path}: {e}")
            raise

    def chunk_text(
        self,
        text: str,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> list[str]:
        """
        Split text into chunks for embedding.

        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (characters)
            chunk_overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        chunk_size = chunk_size or settings.CHUNK_SIZE
        chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence ending
                sentence_ends = [". ", ".\n", "! ", "!\n", "? ", "?\n"]
                last_break = -1

                for end_marker in sentence_ends:
                    pos = text.rfind(end_marker, start, end)
                    if pos > last_break:
                        last_break = pos + len(end_marker)

                if last_break > start:
                    end = last_break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - chunk_overlap if end < len(text) else end

        return chunks

    def classify_document(self, file_path: Path, text: str) -> dict[str, Any]:
        """
        Classify document type based on path and content.

        Args:
            file_path: Path to document
            text: Extracted text

        Returns:
            Classification metadata
        """
        path_str = str(file_path).lower()
        text_lower = text.lower()[:1000]  # First 1000 chars for classification

        classification = {
            "category": "unknown",
            "subcategory": None,
            "is_template": False,
            "is_example": False,
            "is_guide": False,
            "is_policy": False,
            "is_training": False,
        }

        # Classify by directory structure
        if "sow templates" in path_str or "template sows" in path_str:
            classification["category"] = "template"
            classification["subcategory"] = "sow"
            classification["is_template"] = True
        elif "acquisition plan" in path_str:
            classification["category"] = "acquisition_planning"
            if "sample" in path_str:
                classification["is_example"] = True
            if "template" in path_str:
                classification["is_template"] = True
        elif "justification" in path_str:
            classification["category"] = "justification"
            classification["is_template"] = True
        elif "market research" in path_str:
            classification["category"] = "market_research"
            classification["is_template"] = True
        elif "buy indian" in path_str:
            classification["category"] = "compliance"
            classification["subcategory"] = "buy_indian"
        elif "webinar" in path_str or "training" in path_str:
            classification["category"] = "training"
            classification["is_training"] = True
        elif "guide" in path_str or "guidance" in path_str:
            classification["category"] = "guide"
            classification["is_guide"] = True
        elif "policy" in path_str:
            classification["category"] = "policy"
            classification["is_policy"] = True
        elif "e-file" in path_str or "efile" in path_str:
            classification["category"] = "efile"
            classification["is_guide"] = True
        elif "checklist" in path_str:
            classification["category"] = "checklist"
            classification["is_template"] = True

        # Additional classification from content
        if "statement of work" in text_lower or "performance work statement" in text_lower:
            if classification["category"] == "unknown":
                classification["category"] = "sow"

        return classification


# Global instance
document_processor = DocumentProcessor()
