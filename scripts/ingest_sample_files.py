"""Ingest SAMPLE CONTRACT FILES into vector database."""

import logging
import sys
from pathlib import Path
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

# Source directory - SAMPLE CONTRACT FILES only
SAMPLE_FILES_DIR = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/SAMPLE CONTRACT FILES")


def main():
    """Ingest SAMPLE CONTRACT FILES."""
    print("=" * 80)
    print("SAMPLE CONTRACT FILES - VECTORIZATION")
    print("=" * 80)

    # Initialize vector store
    logger.info("Initializing Pinecone...")
    vector_store.initialize_index(delete_if_exists=False)

    # Get current stats
    stats = vector_store.get_index_stats()
    print(f"\n📊 Current Pinecone Stats:")
    print(f"   Vectors: {stats['total_vector_count']}")

    # Check directory exists
    if not SAMPLE_FILES_DIR.exists():
        print(f"\n❌ Directory not found: {SAMPLE_FILES_DIR}")
        return

    # Get all files
    print(f"\n📁 Scanning SAMPLE CONTRACT FILES...")
    files = []
    for ext in settings.SUPPORTED_EXTENSIONS:
        found = list(SAMPLE_FILES_DIR.rglob(f"*{ext}"))
        files.extend(found)

    # Filter out temp files
    files = [f for f in files if not f.name.startswith("~$") and not f.name.startswith(".")]

    print(f"   Found {len(files)} files to process")

    if not files:
        print("\n❌ No files found!")
        return

    # Stats
    stats = {
        "processed": 0,
        "skipped": 0,
        "errors": 0,
        "vectors": 0,
        "start_time": datetime.now()
    }

    # Process files
    print(f"\n🚀 Starting ingestion...")
    print("-" * 80)

    with tqdm(total=len(files), desc="Processing") as pbar:
        for file_path in files:
            try:
                # Process document
                result = document_processor.process_file(file_path)

                if not result.get("success") or not result.get("text"):
                    stats["skipped"] += 1
                    pbar.set_postfix({
                        "ok": stats["processed"],
                        "skip": stats["skipped"],
                        "err": stats["errors"],
                        "vec": stats["vectors"]
                    })
                    pbar.update(1)
                    continue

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
                    stats["skipped"] += 1
                    pbar.set_postfix({
                        "ok": stats["processed"],
                        "skip": stats["skipped"],
                        "err": stats["errors"],
                        "vec": stats["vectors"]
                    })
                    pbar.update(1)
                    continue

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

                stats["processed"] += 1
                stats["vectors"] += len(embeddings)

                pbar.set_postfix({
                    "ok": stats["processed"],
                    "skip": stats["skipped"],
                    "err": stats["errors"],
                    "vec": stats["vectors"]
                })

            except Exception as e:
                stats["errors"] += 1
                logger.error(f"Error processing {file_path.name}: {e}")
                pbar.set_postfix({
                    "ok": stats["processed"],
                    "skip": stats["skipped"],
                    "err": stats["errors"],
                    "vec": stats["vectors"]
                })

            pbar.update(1)

    # Final stats
    duration = datetime.now() - stats["start_time"]

    print("\n" + "=" * 80)
    print("✅ INGESTION COMPLETE")
    print("=" * 80)
    print(f"\n📊 Results:")
    print(f"   Files Processed: {stats['processed']}")
    print(f"   Skipped: {stats['skipped']}")
    print(f"   Errors: {stats['errors']}")
    print(f"   Vectors Created: {stats['vectors']}")
    print(f"   Duration: {duration}")

    # Get final Pinecone stats
    final_stats = vector_store.get_index_stats()
    print(f"\n📈 Pinecone Index:")
    print(f"   Total Vectors: {final_stats['total_vector_count']}")
    print(f"   Dimension: {final_stats['dimension']}")

    print("\n✅ Sample files vectorized and ready for RAG!")
    print("=" * 80)


if __name__ == "__main__":
    main()
