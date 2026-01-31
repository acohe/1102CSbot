"""Worker script to process a single file (for subprocess isolation)."""

import sys
import json
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config.development import settings
from src.knowledge.document_processor import document_processor
from src.knowledge.embeddings import embedding_generator
from src.knowledge.vector_store import vector_store


def process_single_file(file_path: str) -> dict:
    """
    Process a single file and return result.

    Args:
        file_path: Path to file to process

    Returns:
        Result dict with success status and metadata
    """
    file_path = Path(file_path)

    try:
        # Process document
        result = document_processor.process_file(file_path)

        if not result.get("success") or not result.get("text"):
            return {"success": False, "error": "no_text", "file": str(file_path)}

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
            return {"success": False, "error": "no_chunks", "file": str(file_path)}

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
            "chunks": len(chunks),
            "file": str(file_path)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "file": str(file_path)
        }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(json.dumps({"success": False, "error": "Missing file path argument"}))
        sys.exit(1)

    # Initialize vector store
    vector_store.initialize_index(delete_if_exists=False)

    # Process file
    result = process_single_file(sys.argv[1])

    # Output result as JSON
    print(json.dumps(result))
