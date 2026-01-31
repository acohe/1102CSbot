"""RAG (Retrieval Augmented Generation) system for BIA documents."""

import logging
from typing import Any, Dict, List, Optional

from config.development import settings
from src.database.mongodb import mongodb, CHUNKS_COLLECTION
from src.knowledge.embeddings import embedding_generator
from src.knowledge.vector_store import vector_store

logger = logging.getLogger(__name__)


class RAGRetriever:
    """Retrieval Augmented Generation system."""

    def __init__(self):
        """Initialize RAG retriever."""
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.chunks_collection = mongodb.get_collection(CHUNKS_COLLECTION)

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None,
        similarity_threshold: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant document chunks for a query.

        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Metadata filters
            similarity_threshold: Minimum similarity score

        Returns:
            List of relevant chunks with metadata
        """
        top_k = top_k or settings.RAG_TOP_K
        similarity_threshold = similarity_threshold or settings.RAG_SIMILARITY_THRESHOLD

        try:
            # Generate query embedding
            query_embedding = self.embedding_generator.generate_embedding(query)

            # Search vector store
            results = self.vector_store.query(
                query_vector=query_embedding,
                top_k=top_k * 2,  # Get more results to filter
                filter_dict=filter_metadata,
                include_metadata=True,
            )

            # Filter by similarity threshold
            filtered_results = [
                result for result in results
                if result["score"] >= similarity_threshold
            ][:top_k]

            # Enrich with full chunk data from MongoDB
            enriched_results = []
            for result in filtered_results:
                chunk_data = self.chunks_collection.find_one({"chunk_id": result["id"]})

                if chunk_data:
                    enriched_results.append({
                        "chunk_id": result["id"],
                        "score": result["score"],
                        "text": chunk_data.get("text", ""),
                        "metadata": {
                            **result.get("metadata", {}),
                            "file_path": chunk_data.get("file_path"),
                            "chunk_index": chunk_data.get("chunk_index"),
                        },
                    })

            logger.info(f"Retrieved {len(enriched_results)} chunks for query: {query[:50]}")
            return enriched_results

        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            raise

    def retrieve_by_category(
        self,
        query: str,
        category: str,
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve chunks filtered by document category.

        Args:
            query: Search query
            category: Document category to filter by
            top_k: Number of results

        Returns:
            Relevant chunks from specified category
        """
        filter_metadata = {"category": category}
        return self.retrieve(query, top_k=top_k, filter_metadata=filter_metadata)

    def retrieve_templates(
        self,
        query: str,
        template_type: Optional[str] = None,
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve template documents.

        Args:
            query: Search query
            template_type: Specific template type (sow, acquisition_plan, etc.)
            top_k: Number of results

        Returns:
            Relevant template chunks
        """
        filter_metadata = {"is_template": True}
        if template_type:
            filter_metadata["subcategory"] = template_type

        return self.retrieve(query, top_k=top_k, filter_metadata=filter_metadata)

    def retrieve_examples(
        self,
        query: str,
        example_type: Optional[str] = None,
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve example documents.

        Args:
            query: Search query
            example_type: Type of examples to retrieve
            top_k: Number of results

        Returns:
            Relevant example chunks
        """
        filter_metadata = {"is_example": True}
        if example_type:
            filter_metadata["category"] = example_type

        return self.retrieve(query, top_k=top_k, filter_metadata=filter_metadata)

    def get_context_for_generation(
        self,
        query: str,
        document_type: Optional[str] = None,
        max_context_length: int = 3000,
    ) -> str:
        """
        Get context string for AI generation.

        Args:
            query: What to search for
            document_type: Type of document being generated
            max_context_length: Maximum context length

        Returns:
            Context string for prompt
        """
        # Retrieve relevant chunks
        chunks = self.retrieve(query, top_k=10)

        # Build context string
        context_parts = []
        current_length = 0

        for chunk in chunks:
            chunk_text = chunk["text"]
            source = chunk["metadata"].get("file_path", "Unknown")

            chunk_context = f"Source: {source}\n{chunk_text}\n"

            if current_length + len(chunk_context) > max_context_length:
                break

            context_parts.append(chunk_context)
            current_length += len(chunk_context)

        context = "\n---\n".join(context_parts)
        return context

    def hybrid_search(
        self,
        query: str,
        keywords: Optional[List[str]] = None,
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and keyword search.

        Args:
            query: Semantic search query
            keywords: Keywords for filtering
            top_k: Number of results

        Returns:
            Combined search results
        """
        # Semantic search
        semantic_results = self.retrieve(query, top_k=top_k)

        if not keywords:
            return semantic_results

        # Filter by keywords in text
        filtered_results = []
        for result in semantic_results:
            text_lower = result["text"].lower()
            if any(keyword.lower() in text_lower for keyword in keywords):
                filtered_results.append(result)

        return filtered_results


# Global instance
rag_retriever = RAGRetriever()
