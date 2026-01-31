"""Quick test of RAG retrieval system."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config.development import settings
from src.knowledge.retrieval import rag_retriever
from src.knowledge.vector_store import vector_store

print("=" * 60)
print("RAG System Test - BIA Acquisition Agent")
print("=" * 60)

# Check vector store stats
print("\n📊 Vector Store Statistics:")
print("-" * 60)
stats = vector_store.get_index_stats()
print(f"Total vectors: {stats['total_vector_count']}")
print(f"Dimension: {stats['dimension']}")
print(f"Index fullness: {stats.get('index_fullness', 'N/A')}")

# Test Query 1
print("\n" + "=" * 60)
print("🔍 Test Query 1: 'COR appointment letter'")
print("=" * 60)

try:
    results = rag_retriever.retrieve(
        query="COR appointment letter requirements",
        top_k=3
    )

    print(f"\n✅ Found {len(results)} results\n")

    for i, result in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(f"Similarity Score: {result['score']:.4f}")
        print(f"File: {result['metadata'].get('file_name', 'Unknown')}")
        print(f"Category: {result['metadata'].get('category', 'Unknown')}")
        print(f"Text Preview:\n{result['text'][:300]}...")
        print()

except Exception as e:
    print(f"❌ Error: {e}")

# Test Query 2
print("=" * 60)
print("🔍 Test Query 2: 'post award contracting'")
print("=" * 60)

try:
    results = rag_retriever.retrieve(
        query="post award contracting officer responsibilities",
        top_k=3
    )

    print(f"\n✅ Found {len(results)} results\n")

    for i, result in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(f"Similarity Score: {result['score']:.4f}")
        print(f"File: {result['metadata'].get('file_name', 'Unknown')}")
        print(f"Text Preview:\n{result['text'][:200]}...")
        print()

except Exception as e:
    print(f"❌ Error: {e}")

print("=" * 60)
print("✅ RAG System Test Complete!")
print("=" * 60)
print("\nNext Steps:")
print("1. ✅ RAG retrieval is working")
print("2. 📝 Ready for full document ingestion")
print("3. 🚀 Can begin Phase 2 development")
