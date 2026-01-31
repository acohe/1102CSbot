"""Check current vectorization status in Pinecone."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from src.knowledge.vector_store import vector_store

print("=" * 80)
print("VECTORIZATION STATUS CHECK")
print("=" * 80)

# Initialize
vector_store.initialize_index()

# Get stats
stats = vector_store.get_index_stats()

print(f"\n📊 Pinecone Index Stats:")
print(f"   Total Vectors: {stats['total_vector_count']}")
print(f"   Dimension: {stats['dimension']}")

# Test query
print(f"\n🔍 Testing Query...")
from src.knowledge.embeddings import embedding_generator

query = "propane delivery"
query_embedding = embedding_generator.generate_embedding(query)

results = vector_store.query(
    query_vector=query_embedding,
    top_k=5,
    include_metadata=True
)

print(f"\n✅ Found {len(results)} results for '{query}':")
for i, result in enumerate(results, 1):
    print(f"\n{i}. Score: {result['score']:.4f}")
    print(f"   ID: {result['id']}")
    if result.get('metadata'):
        meta = result['metadata']
        print(f"   File: {meta.get('file_name', 'Unknown')}")
        print(f"   Category: {meta.get('category', 'Unknown')}")
        print(f"   Subcategory: {meta.get('subcategory', 'Unknown')}")
        if 'text_preview' in meta:
            preview = meta['text_preview'][:100].replace('\n', ' ')
            print(f"   Preview: {preview}...")

print("\n" + "=" * 80)
