"""Script to ingest BIA documents into the knowledge base."""

import logging
import shutil
import sys
from pathlib import Path
from typing import List
import uuid

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))
sys.path.insert(0, str(backend_path.parent))

from tqdm import tqdm

from config.development import settings
from src.database.mongodb import mongodb, CHUNKS_COLLECTION, DOCUMENTS_COLLECTION, METADATA_COLLECTION
from src.knowledge.document_processor import document_processor
from src.knowledge.embeddings import embedding_generator
from src.knowledge.vector_store import vector_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Source directory
SOURCE_DIR = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/")


class DocumentIngestionPipeline:
    """Pipeline to ingest BIA documents."""

    def __init__(self):
        """Initialize ingestion pipeline."""
        self.source_dir = SOURCE_DIR
        self.raw_data_dir = Path(settings.RAW_DATA_DIR)
        self.processed_data_dir = Path(settings.PROCESSED_DATA_DIR)

        # Ensure directories exist
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)

        # Connect to databases
        mongodb.connect()
        self.docs_collection = mongodb.get_collection(DOCUMENTS_COLLECTION)
        self.chunks_collection = mongodb.get_collection(CHUNKS_COLLECTION)
        self.metadata_collection = mongodb.get_collection(METADATA_COLLECTION)

        # Initialize vector store
        vector_store.initialize_index(delete_if_exists=False)

    def copy_source_documents(self):
        """Copy documents from source to raw data directory."""
        logger.info(f"Copying documents from {self.source_dir} to {self.raw_data_dir}")

        if not self.source_dir.exists():
            logger.error(f"Source directory does not exist: {self.source_dir}")
            raise FileNotFoundError(f"Source directory not found: {self.source_dir}")

        # Create BIA subdirectory
        bia_dir = self.raw_data_dir / "BIA"
        if bia_dir.exists():
            logger.info("BIA directory already exists, skipping copy")
            return bia_dir

        logger.info("Copying files (this may take a few minutes)...")
        shutil.copytree(self.source_dir, bia_dir)
        logger.info(f"Files copied to {bia_dir}")

        return bia_dir

    def get_documents_to_process(self, directory: Path) -> List[Path]:
        """
        Get list of documents to process.

        Args:
            directory: Directory to scan

        Returns:
            List of file paths
        """
        supported_exts = settings.SUPPORTED_EXTENSIONS
        files = []

        for ext in supported_exts:
            files.extend(directory.rglob(f"*{ext}"))

        logger.info(f"Found {len(files)} documents to process")
        return files

    def process_document(self, file_path: Path) -> dict:
        """
        Process a single document.

        Args:
            file_path: Path to document

        Returns:
            Processing result
        """
        try:
            # Extract text
            result = document_processor.process_file(file_path)

            if not result["metadata"]["extraction_success"]:
                return {
                    "file_path": str(file_path),
                    "status": "error",
                    "error": result["metadata"].get("error"),
                }

            text = result["text"]
            metadata = result["metadata"]

            # Classify document
            classification = document_processor.classify_document(file_path, text)
            metadata.update(classification)

            # Generate relative path from raw data dir
            relative_path = file_path.relative_to(self.raw_data_dir)
            metadata["relative_path"] = str(relative_path)

            # Chunk text
            chunks = document_processor.chunk_text(text)

            if not chunks:
                return {
                    "file_path": str(file_path),
                    "status": "no_content",
                }

            # Store document metadata
            doc_id = str(uuid.uuid4())
            try:
                self.docs_collection.insert_one({
                    "document_id": doc_id,
                    "file_path": str(file_path),
                    "relative_path": str(relative_path),
                    "metadata": metadata,
                    "num_chunks": len(chunks),
                    "processed_at": str(Path(__file__).parent),
                })
            except Exception as e:
                logger.warning(f"MongoDB not available, skipping document metadata storage: {e}")

            # Process chunks
            chunk_ids = []
            chunk_texts = []
            chunk_metadata = []

            for i, chunk_text in enumerate(chunks):
                chunk_id = f"{doc_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                chunk_texts.append(chunk_text)

                chunk_meta = {
                    "document_id": doc_id,
                    "chunk_index": i,
                    "file_name": metadata["file_name"],
                    "category": metadata.get("category") or "unknown",
                    "subcategory": metadata.get("subcategory") or "none",
                    "is_template": metadata.get("is_template", False),
                    "is_example": metadata.get("is_example", False),
                    "is_guide": metadata.get("is_guide", False),
                    "is_policy": metadata.get("is_policy", False),
                    "relative_path": str(relative_path),
                    "text_preview": chunk_text[:500],  # Store preview in metadata
                }
                chunk_metadata.append(chunk_meta)

                # Store chunk in MongoDB (if available)
                try:
                    self.chunks_collection.insert_one({
                        "chunk_id": chunk_id,
                        "document_id": doc_id,
                        "chunk_index": i,
                        "text": chunk_text,
                        "file_path": str(file_path),
                        "metadata": chunk_meta,
                    })
                except Exception:
                    pass  # MongoDB not available, text will be in Pinecone metadata

            # Generate embeddings
            embeddings = embedding_generator.generate_embeddings(chunk_texts, batch_size=32)

            # Upsert to vector store
            vector_store.upsert_vectors(
                vectors=embeddings,
                ids=chunk_ids,
                metadata=chunk_metadata,
                batch_size=100,
            )

            return {
                "file_path": str(file_path),
                "status": "success",
                "num_chunks": len(chunks),
                "document_id": doc_id,
            }

        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            return {
                "file_path": str(file_path),
                "status": "error",
                "error": str(e),
            }

    def run(self, skip_copy: bool = False, limit: int = None):
        """
        Run the ingestion pipeline.

        Args:
            skip_copy: Skip copying files from source
            limit: Limit number of files to process (for testing)
        """
        logger.info("Starting BIA document ingestion pipeline")

        # Copy documents
        if not skip_copy:
            bia_dir = self.copy_source_documents()
        else:
            bia_dir = self.raw_data_dir / "BIA"
            if not bia_dir.exists():
                raise FileNotFoundError(f"BIA directory not found: {bia_dir}")

        # Get documents to process
        files = self.get_documents_to_process(bia_dir)

        if limit:
            logger.info(f"Limiting to {limit} files for testing")
            files = files[:limit]

        # Process documents
        results = {
            "success": 0,
            "error": 0,
            "no_content": 0,
        }

        logger.info(f"Processing {len(files)} documents...")

        for file_path in tqdm(files, desc="Processing documents"):
            result = self.process_document(file_path)
            status = result["status"]

            if status in results:
                results[status] += 1

            if status == "error":
                logger.warning(f"Failed to process {file_path}: {result.get('error')}")

        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("INGESTION COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total documents: {len(files)}")
        logger.info(f"Successfully processed: {results['success']}")
        logger.info(f"Errors: {results['error']}")
        logger.info(f"No content: {results['no_content']}")

        # Vector store stats
        stats = vector_store.get_index_stats()
        logger.info(f"\nVector Store Stats:")
        logger.info(f"Total vectors: {stats['total_vector_count']}")
        logger.info(f"Dimension: {stats['dimension']}")

        # Store ingestion metadata
        self.metadata_collection.insert_one({
            "ingestion_run": True,
            "total_files": len(files),
            "results": results,
            "vector_store_stats": stats,
            "completed_at": str(uuid.uuid4()),  # Using uuid for timestamp placeholder
        })

        logger.info("\nIngestion pipeline completed successfully!")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Ingest BIA documents")
    parser.add_argument(
        "--skip-copy",
        action="store_true",
        help="Skip copying files from source directory"
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Limit number of files to process (for testing)"
    )

    args = parser.parse_args()

    pipeline = DocumentIngestionPipeline()
    pipeline.run(skip_copy=args.skip_copy, limit=args.limit)


if __name__ == "__main__":
    main()
