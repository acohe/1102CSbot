"""Pinecone vector store interface."""

import logging
from typing import Any, Dict, List, Optional

from pinecone import Pinecone, ServerlessSpec

from config.development import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """Interface for Pinecone vector database."""

    def __init__(self):
        """Initialize Pinecone client."""
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.dimension = settings.PINECONE_DIMENSION
        self.metric = settings.PINECONE_METRIC
        self.index = None

    def initialize_index(self, delete_if_exists: bool = False):
        """
        Initialize Pinecone index.

        Args:
            delete_if_exists: Whether to delete existing index
        """
        try:
            existing_indexes = self.pc.list_indexes()

            if self.index_name in [idx.name for idx in existing_indexes]:
                if delete_if_exists:
                    logger.info(f"Deleting existing index: {self.index_name}")
                    self.pc.delete_index(self.index_name)
                else:
                    logger.info(f"Using existing index: {self.index_name}")
                    self.index = self.pc.Index(self.index_name)
                    return

            # Create new index
            logger.info(f"Creating new index: {self.index_name}")
            self.pc.create_index(
                name=self.index_name,
                dimension=self.dimension,
                metric=self.metric,
                spec=ServerlessSpec(
                    cloud="aws",
                    region=settings.PINECONE_ENVIRONMENT,
                ),
            )

            self.index = self.pc.Index(self.index_name)
            logger.info("Index created successfully")

        except Exception as e:
            logger.error(f"Error initializing index: {e}")
            raise

    def upsert_vectors(
        self,
        vectors: List[List[float]],
        ids: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        batch_size: int = 100,
    ):
        """
        Upsert vectors to Pinecone.

        Args:
            vectors: List of embedding vectors
            ids: List of vector IDs
            metadata: List of metadata dicts
            batch_size: Batch size for upsert
        """
        if self.index is None:
            self.initialize_index()

        try:
            # Prepare vectors for upsert
            vectors_to_upsert = []
            for i, (vec_id, vector) in enumerate(zip(ids, vectors)):
                meta = metadata[i] if metadata else {}
                vectors_to_upsert.append((vec_id, vector, meta))

            # Upsert in batches
            for i in range(0, len(vectors_to_upsert), batch_size):
                batch = vectors_to_upsert[i : i + batch_size]
                self.index.upsert(vectors=batch)

            logger.info(f"Upserted {len(vectors_to_upsert)} vectors")

        except Exception as e:
            logger.error(f"Error upserting vectors: {e}")
            raise

    def query(
        self,
        query_vector: List[float],
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None,
        include_metadata: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Query similar vectors.

        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_dict: Metadata filter
            include_metadata: Whether to include metadata

        Returns:
            List of matching results with scores
        """
        if self.index is None:
            self.initialize_index()

        try:
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                filter=filter_dict,
                include_metadata=include_metadata,
            )

            matches = []
            for match in results.matches:
                matches.append(
                    {
                        "id": match.id,
                        "score": match.score,
                        "metadata": match.metadata if include_metadata else None,
                    }
                )

            return matches

        except Exception as e:
            logger.error(f"Error querying vectors: {e}")
            raise

    def delete_vectors(self, ids: List[str]):
        """
        Delete vectors by ID.

        Args:
            ids: List of vector IDs to delete
        """
        if self.index is None:
            self.initialize_index()

        try:
            self.index.delete(ids=ids)
            logger.info(f"Deleted {len(ids)} vectors")
        except Exception as e:
            logger.error(f"Error deleting vectors: {e}")
            raise

    def get_index_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        if self.index is None:
            self.initialize_index()

        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vector_count": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness,
            }
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            raise


# Global instance
vector_store = VectorStore()
