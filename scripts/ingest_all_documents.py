"""Enhanced script to ingest all BIA documents including SAMPLE CONTRACT FILES."""

import logging
import sys
from pathlib import Path
from typing import List, Dict
import time
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from tqdm import tqdm

from config.development import settings
from src.knowledge.document_processor import document_processor
from src.knowledge.embeddings import embedding_generator
from src.knowledge.vector_store import vector_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Source directories
BASE_DIR = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/")
IA_ACQ_OPS_DIR = BASE_DIR / "IA Acq Ops"
SAMPLE_FILES_DIR = BASE_DIR / "SAMPLE CONTRACT FILES"
ACQ_TEMPLATES_DIR = BASE_DIR / "ACQ DOCUMENT TEMPLATES"


class EnhancedDocumentIngestion:
    """Enhanced document ingestion with multiple source support."""

    def __init__(self):
        """Initialize ingestion pipeline."""
        self.stats = {
            "total_files": 0,
            "processed": 0,
            "skipped": 0,
            "errors": 0,
            "vectors_created": 0,
            "start_time": None,
            "end_time": None,
        }

        # Initialize vector store
        logger.info("Initializing Pinecone vector store...")
        vector_store.initialize_index(delete_if_exists=False)

        # Check current stats
        current_stats = vector_store.get_index_stats()
        logger.info(f"Current vector count: {current_stats['total_vector_count']}")

    def get_documents_to_process(self, directories: List[Path]) -> List[Path]:
        """
        Get list of documents to process from multiple directories.

        Args:
            directories: List of directories to scan

        Returns:
            List of file paths
        """
        supported_exts = settings.SUPPORTED_EXTENSIONS
        files = []

        for directory in directories:
            if not directory.exists():
                logger.warning(f"Directory does not exist: {directory}")
                continue

            logger.info(f"Scanning {directory.name}...")

            for ext in supported_exts:
                found = list(directory.rglob(f"*{ext}"))
                files.extend(found)

        logger.info(f"Found {len(files)} total documents to process")
        return files

    def classify_document(self, file_path: Path) -> Dict[str, str]:
        """
        Classify document based on path and name.

        Args:
            file_path: Path to document

        Returns:
            Classification metadata
        """
        path_str = str(file_path)

        # Determine category
        if "SAMPLE CONTRACT FILES" in path_str:
            category = "example"

            # Extract contract number
            parts = file_path.parts
            for part in parts:
                if part.startswith("140A"):
                    subcategory = part
                    break
            else:
                subcategory = "sample_acquisition"

        elif "ACQ DOCUMENT TEMPLATES" in path_str:
            category = "template"

            # Determine phase from path
            for part in file_path.parts:
                if " - " in part and part[0] in "ABCDEFGLZ":
                    subcategory = part
                    break
            else:
                subcategory = "general_template"

        elif "IA Acq Ops" in path_str:
            # Categorize by subfolder
            if "Acquisition Customer Guide" in path_str:
                category = "guide"
                subcategory = "customer_guide"
            elif "Acquisition Buyer Guide" in path_str:
                category = "guide"
                subcategory = "buyer_guide"
            elif "Policy Guides" in path_str:
                category = "policy"
                subcategory = "policy_guide"
            elif "Webinar" in path_str or "Training" in path_str:
                category = "training"
                subcategory = "webinar"
            else:
                category = "reference"
                subcategory = "general"
        else:
            category = "reference"
            subcategory = "general"

        # Determine if it's a template
        is_template = (
            "template" in file_path.name.lower() or
            "blank" in file_path.name.lower() or
            category == "template"
        )

        return {
            "category": category,
            "subcategory": subcategory,
            "is_template": is_template,
        }

    def process_document(self, file_path: Path) -> dict:
        """
        Process a single document.

        Args:
            file_path: Path to document

        Returns:
            Processing result
        """
        try:
            # Process document
            result = document_processor.process_file(file_path)

            if not result.get("success"):
                self.stats["skipped"] += 1
                return {"success": False, "error": "Processing failed"}

            # Classify document
            classification = self.classify_document(file_path)

            # Combine metadata
            metadata = {**result["metadata"], **classification}

            # Chunk text
            chunks = document_processor.chunk_text(
                result["text"],
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP
            )

            if not chunks:
                self.stats["skipped"] += 1
                return {"success": False, "error": "No chunks created"}

            # Generate embeddings
            embeddings = embedding_generator.generate_embeddings(chunks)

            # Create vector IDs
            vector_ids = [f"{file_path.stem}_{i}" for i in range(len(chunks))]

            # Prepare metadata for each chunk
            chunk_metadata = []
            for i, chunk in enumerate(chunks):
                meta = metadata.copy()
                meta["chunk_index"] = i
                meta["total_chunks"] = len(chunks)
                meta["text_preview"] = chunk[:200]  # First 200 chars
                chunk_metadata.append(meta)

            # Upsert to Pinecone
            vector_store.upsert_vectors(
                vectors=embeddings,
                ids=vector_ids,
                metadata=chunk_metadata
            )

            self.stats["processed"] += 1
            self.stats["vectors_created"] += len(embeddings)

            return {
                "success": True,
                "chunks": len(chunks),
                "vectors": len(embeddings),
                "category": classification["category"]
            }

        except Exception as e:
            self.stats["errors"] += 1
            logger.error(f"Error processing {file_path.name}: {e}")
            return {"success": False, "error": str(e)}

    def run_ingestion(self, directories: List[Path], batch_size: int = 10):
        """
        Run the ingestion process.

        Args:
            directories: Directories to process
            batch_size: Number of files to process before showing progress
        """
        self.stats["start_time"] = datetime.now()

        # Get all documents
        files = self.get_documents_to_process(directories)
        self.stats["total_files"] = len(files)

        if not files:
            logger.error("No files found to process!")
            return

        logger.info(f"Starting ingestion of {len(files)} files...")
        logger.info(f"Batch size: {batch_size} files")

        # Process with progress bar
        with tqdm(total=len(files), desc="Processing documents") as pbar:
            for i, file_path in enumerate(files):
                result = self.process_document(file_path)

                # Update progress bar with stats
                if result["success"]:
                    pbar.set_postfix({
                        "processed": self.stats["processed"],
                        "vectors": self.stats["vectors_created"],
                        "errors": self.stats["errors"]
                    })

                pbar.update(1)

                # Show detailed progress every batch_size files
                if (i + 1) % batch_size == 0:
                    self._print_progress(i + 1, len(files))

        self.stats["end_time"] = datetime.now()
        self._print_final_stats()

    def _print_progress(self, current: int, total: int):
        """Print current progress."""
        percent = (current / total) * 100
        logger.info(f"\nProgress: {current}/{total} ({percent:.1f}%)")
        logger.info(f"  Processed: {self.stats['processed']}")
        logger.info(f"  Vectors: {self.stats['vectors_created']}")
        logger.info(f"  Errors: {self.stats['errors']}")
        logger.info(f"  Skipped: {self.stats['skipped']}")

    def _print_final_stats(self):
        """Print final statistics."""
        duration = self.stats["end_time"] - self.stats["start_time"]

        print("\n" + "=" * 80)
        print("INGESTION COMPLETE")
        print("=" * 80)
        print(f"\n📊 Final Statistics:")
        print(f"   Total Files: {self.stats['total_files']}")
        print(f"   Successfully Processed: {self.stats['processed']}")
        print(f"   Skipped: {self.stats['skipped']}")
        print(f"   Errors: {self.stats['errors']}")
        print(f"   Vectors Created: {self.stats['vectors_created']}")
        print(f"   Duration: {duration}")
        print(f"   Avg Time per File: {duration / self.stats['total_files']:.2f}s")

        # Get final Pinecone stats
        final_stats = vector_store.get_index_stats()
        print(f"\n📈 Pinecone Index Stats:")
        print(f"   Total Vectors: {final_stats['total_vector_count']}")
        print(f"   Dimension: {final_stats['dimension']}")

        print("\n✅ Knowledge base ready for RAG queries!")
        print("=" * 80)


def main():
    """Main ingestion function."""
    print("=" * 80)
    print("BIA DOCUMENT INGESTION - ENHANCED VERSION")
    print("=" * 80)

    # Define directories to process
    directories_to_process = []

    print("\n📁 Available Source Directories:")
    print(f"   1. IA Acq Ops: {IA_ACQ_OPS_DIR}")
    print(f"   2. SAMPLE CONTRACT FILES: {SAMPLE_FILES_DIR}")
    print(f"   3. ACQ DOCUMENT TEMPLATES: {ACQ_TEMPLATES_DIR}")

    # Check which directories exist
    if IA_ACQ_OPS_DIR.exists():
        file_count = len(list(IA_ACQ_OPS_DIR.rglob("*.*")))
        print(f"      ✓ IA Acq Ops exists ({file_count:,} files)")
        directories_to_process.append(IA_ACQ_OPS_DIR)
    else:
        print(f"      ✗ IA Acq Ops not found")

    if SAMPLE_FILES_DIR.exists():
        file_count = len(list(SAMPLE_FILES_DIR.rglob("*.*")))
        print(f"      ✓ SAMPLE CONTRACT FILES exists ({file_count:,} files)")
        directories_to_process.append(SAMPLE_FILES_DIR)
    else:
        print(f"      ✗ SAMPLE CONTRACT FILES not found")

    if ACQ_TEMPLATES_DIR.exists():
        file_count = len(list(ACQ_TEMPLATES_DIR.rglob("*.*")))
        print(f"      ✓ ACQ DOCUMENT TEMPLATES exists ({file_count:,} files)")
        directories_to_process.append(ACQ_TEMPLATES_DIR)
    else:
        print(f"      ✗ ACQ DOCUMENT TEMPLATES not found")

    if not directories_to_process:
        print("\n❌ No valid directories found!")
        return

    print(f"\n✅ Will process {len(directories_to_process)} directories")

    # Initialize and run
    pipeline = EnhancedDocumentIngestion()
    pipeline.run_ingestion(directories_to_process, batch_size=50)


if __name__ == "__main__":
    main()
