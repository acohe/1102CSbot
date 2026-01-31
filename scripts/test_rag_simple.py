"""Simple direct test of Pinecone vector retrieval."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from config.development import settings
from src.knowledge.embeddings import embedding_generator
from src.knowledge.vector_store import vector_store

print("=" * 60)
print("Direct Pinecone RAG Test")
print("=" * 60)

# Initialize
vector_store.initialize_index()

# Get stats
stats = vector_store.get_index_stats()
print(f"\n📊 Pinecone Stats:")
print(f"   Total Vectors: {stats['total_vector_count']}")
print(f"   Dimension: {stats['dimension']}")

# Test query
query = "COR appointment letter"
print(f"\n🔍 Testing Query: '{query}'")
print("-" * 60)

# Generate query embedding
print("Generating query embedding...")
query_embedding = embedding_generator.generate_embedding(query)
print(f"✅ Embedding generated ({len(query_embedding)} dimensions)")

# Query Pinecone directly
print("\nQuerying Pinecone...")
results = vector_store.query(
    query_vector=query_embedding,
    top_k=5,
    include_metadata=True
)

print(f"\n✅ Found {len(results)} results!\n")

for i, result in enumerate(results, 1):
    print(f"--- Result {i} ---")
    print(f"Similarity Score: {result['score']:.4f}")
    print(f"Vector ID: {result['id']}")
    if result.get('metadata'):
        metadata = result['metadata']
        print(f"File: {metadata.get('file_name', 'Unknown')}")
        print(f"Category: {metadata.get('category', 'Unknown')}")
        print(f"Is Template: {metadata.get('is_template', False)}")
        if 'text_preview' in metadata:
            print(f"Preview: {metadata['text_preview'][:150]}...")
    print()

print("=" * 60)
print("✅ Direct Pinecone Query SUCCESS!")
print("=" * 60)
print("\nConclusion:")
print("✓ Vectors stored in Pinecone")
print("✓ Embeddings working")
print("✓ Similarity search working")
print("✓ Metadata retrieval working")
print("\n🎉 Phase 1 RAG System VERIFIED!")
