"""Enhanced ingestion with timeouts, filtering, and checkpointing."""

import logging
import sys
import json
import signal
from pathlib import Path
from datetime import datetime
from typing import Set, Dict, Any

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

# Configuration
SAMPLE_FILES_DIR = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/SAMPLE CONTRACT FILES")
CHECKPOINT_FILE = Path(__file__).parent.parent / "data" / "vectorization_checkpoint.json"
MAX_FILE_SIZE = 50_000_000  # 50MB
SKIP_EXTENSIONS = ['.pptx', '.ppt']  # Skip PowerPoint files
FILE_TIMEOUT = 60  # seconds per file
BATCH_SIZE = 50  # Checkpoint every 50 files


class TimeoutError(Exception):
    """Raised when file processing times out."""
    pass


def timeout_handler(signum, frame):
    """Handle timeout signal."""
    raise TimeoutError("File processing timed out")


class EnhancedIngestion:
    """Enhanced ingestion with safety features."""

    def __init__(self):
        """Initialize."""
        self.checkpoint_file = CHECKPOINT_FILE
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)

        self.stats = {
            "processed": 0,
            "skipped": 0,
            "errors": 0,
            "timeouts": 0,
            "vectors": 0,
            "filtered": 0,
            "start_time": datetime.now()
        }

        # Load checkpoint
        self.processed_files = self.load_checkpoint()

        # Initialize vector store
        logger.info("Initializing Pinecone...")
        vector_store.initialize_index(delete_if_exists=False)

    def load_checkpoint(self) -> Set[str]:
        """Load checkpoint of processed files."""
        if self.checkpoint_file.exists():
            try:
                with open(self.checkpoint_file, 'r') as f:
                    data = json.load(f)
                    processed = set(data.get("processed_files", []))
                    logger.info(f"Loaded checkpoint: {len(processed)} files already processed")
                    return processed
            except Exception as e:
                logger.warning(f"Could not load checkpoint: {e}")
        return set()

    def save_checkpoint(self):
        """Save checkpoint of processed files."""
        try:
            data = {
                "processed_files": list(self.processed_files),
                "last_updated": datetime.now().isoformat(),
                "stats": self.stats
            }
            with open(self.checkpoint_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Could not save checkpoint: {e}")

    def should_skip_file(self, file_path: Path) -> tuple[bool, str]:
        """
        Check if file should be skipped.

        Returns:
            (should_skip, reason)
        """
        # Skip temp files
        if file_path.name.startswith("~$") or file_path.name.startswith("."):
            return True, "temp_file"

        # Skip if already processed
        if str(file_path) in self.processed_files:
            return True, "already_processed"

        # Skip large files
        try:
            file_size = file_path.stat().st_size
            if file_size > MAX_FILE_SIZE:
                return True, f"too_large_{file_size//1_000_000}MB"
        except:
            pass

        # Skip PowerPoint files
        if file_path.suffix.lower() in SKIP_EXTENSIONS:
            return True, "pptx_skipped"

        return False, ""

    def process_file_with_timeout(self, file_path: Path) -> Dict[str, Any]:
        """
        Process file with timeout protection.

        Returns:
            Processing result dict
        """
        # Set up timeout (Unix only)
        if hasattr(signal, 'SIGALRM'):
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(FILE_TIMEOUT)

        try:
            # Process document
            result = document_processor.process_file(file_path)

            # Cancel timeout
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)

            if not result.get("success") or not result.get("text"):
                return {"success": False, "error": "no_text"}

            # Extract contract info from path
            contract_folder = None
            for part in file_path.parts:
                if part.startswith("140A"):
                    contract_folder = part
                    break

            # Chunk text
            chunks = document_processor.chunk_text(
                result["text"],
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP
            )

            if not chunks:
                return {"success": False, "error": "no_chunks"}

            # Generate embeddings
            embeddings = embedding_generator.generate_embeddings(chunks)

            # Create metadata
            metadata_list = []
            for i, chunk in enumerate(chunks):
                meta = {
                    **result["metadata"],
                    "category": "example",
                    "subcategory": contract_folder or "sample",
                    "is_template": False,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "text_preview": chunk[:200],
                }
                metadata_list.append(meta)

            # Create vector IDs
            vector_ids = [f"{file_path.stem}_{i}" for i in range(len(chunks))]

            # Upsert to Pinecone
            vector_store.upsert_vectors(
                vectors=embeddings,
                ids=vector_ids,
                metadata=metadata_list
            )

            return {
                "success": True,
                "vectors": len(embeddings),
                "chunks": len(chunks)
            }

        except TimeoutError:
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            return {"success": False, "error": "timeout"}

        except Exception as e:
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            return {"success": False, "error": str(e)}

    def run(self):
        """Run enhanced ingestion."""
        print("=" * 80)
        print("ENHANCED SAMPLE CONTRACT FILES VECTORIZATION")
        print("=" * 80)

        # Get current stats
        pinecone_stats = vector_store.get_index_stats()
        print(f"\n📊 Current Pinecone Stats:")
        print(f"   Vectors: {pinecone_stats['total_vector_count']}")

        if self.processed_files:
            print(f"\n♻️  Resuming from checkpoint:")
            print(f"   Already processed: {len(self.processed_files)} files")

        # Check directory
        if not SAMPLE_FILES_DIR.exists():
            print(f"\n❌ Directory not found: {SAMPLE_FILES_DIR}")
            return

        # Get all files
        print(f"\n📁 Scanning files...")
        all_files = []
        for ext in settings.SUPPORTED_EXTENSIONS:
            all_files.extend(SAMPLE_FILES_DIR.rglob(f"*{ext}"))

        print(f"   Found {len(all_files)} total files")

        # Filter files
        files_to_process = []
        skip_reasons = {}

        for file_path in all_files:
            should_skip, reason = self.should_skip_file(file_path)
            if should_skip:
                self.stats["filtered"] += 1
                skip_reasons[reason] = skip_reasons.get(reason, 0) + 1
            else:
                files_to_process.append(file_path)

        print(f"\n🔍 After filtering:")
        print(f"   To process: {len(files_to_process)}")
        print(f"   Filtered out: {self.stats['filtered']}")
        for reason, count in skip_reasons.items():
            print(f"      - {reason}: {count}")

        if not files_to_process:
            print("\n✅ All files already processed!")
            return

        # Process files
        print(f"\n🚀 Starting ingestion...")
        print(f"   Max file size: {MAX_FILE_SIZE//1_000_000}MB")
        print(f"   Timeout per file: {FILE_TIMEOUT}s")
        print(f"   Checkpoint every: {BATCH_SIZE} files")
        print("-" * 80)

        files_since_checkpoint = 0

        with tqdm(total=len(files_to_process), desc="Processing") as pbar:
            for file_path in files_to_process:
                # Process file
                result = self.process_file_with_timeout(file_path)

                # Update stats
                if result["success"]:
                    self.stats["processed"] += 1
                    self.stats["vectors"] += result["vectors"]
                    self.processed_files.add(str(file_path))
                else:
                    error = result.get("error", "unknown")
                    if error == "timeout":
                        self.stats["timeouts"] += 1
                        logger.warning(f"Timeout: {file_path.name}")
                    elif error in ["no_text", "no_chunks"]:
                        self.stats["skipped"] += 1
                    else:
                        self.stats["errors"] += 1
                        logger.error(f"Error processing {file_path.name}: {error}")

                # Update progress bar
                pbar.set_postfix({
                    "ok": self.stats["processed"],
                    "skip": self.stats["skipped"],
                    "timeout": self.stats["timeouts"],
                    "err": self.stats["errors"],
                    "vec": self.stats["vectors"]
                })
                pbar.update(1)

                # Checkpoint
                files_since_checkpoint += 1
                if files_since_checkpoint >= BATCH_SIZE:
                    self.save_checkpoint()
                    files_since_checkpoint = 0

        # Final checkpoint
        self.save_checkpoint()

        # Final stats
        duration = datetime.now() - self.stats["start_time"]

        print("\n" + "=" * 80)
        print("✅ INGESTION COMPLETE")
        print("=" * 80)
        print(f"\n📊 Results:")
        print(f"   Successfully Processed: {self.stats['processed']}")
        print(f"   Skipped (no text): {self.stats['skipped']}")
        print(f"   Timeouts: {self.stats['timeouts']}")
        print(f"   Errors: {self.stats['errors']}")
        print(f"   Filtered (size/type): {self.stats['filtered']}")
        print(f"   Vectors Created: {self.stats['vectors']}")
        print(f"   Duration: {duration}")

        # Get final Pinecone stats
        final_stats = vector_store.get_index_stats()
        print(f"\n📈 Pinecone Index:")
        print(f"   Total Vectors: {final_stats['total_vector_count']}")
        print(f"   Dimension: {final_stats['dimension']}")

        # Success rate
        total_attempted = self.stats['processed'] + self.stats['skipped'] + self.stats['timeouts'] + self.stats['errors']
        if total_attempted > 0:
            success_rate = (self.stats['processed'] / total_attempted) * 100
            print(f"\n✅ Success Rate: {success_rate:.1f}%")

        print("\n✅ Sample files vectorized and ready for RAG!")
        print("=" * 80)


def main():
    """Main function."""
    try:
        ingestion = EnhancedIngestion()
        ingestion.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user. Progress saved to checkpoint.")
        ingestion.save_checkpoint()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
