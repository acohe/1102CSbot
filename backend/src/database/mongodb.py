"""MongoDB connection for document metadata and unstructured data."""

from typing import Optional

from pymongo import MongoClient
from pymongo.database import Database

from config.development import settings


class MongoDBClient:
    """MongoDB client singleton."""

    _instance: Optional["MongoDBClient"] = None
    _client: Optional[MongoClient] = None
    _db: Optional[Database] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """Connect to MongoDB."""
        if self._client is None:
            self._client = MongoClient(settings.MONGODB_URI)
            db_name = settings.MONGODB_URI.split("/")[-1].split("?")[0]
            self._db = self._client[db_name]

    def disconnect(self):
        """Disconnect from MongoDB."""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None

    @property
    def db(self) -> Database:
        """Get database instance."""
        if self._db is None:
            self.connect()
        return self._db

    def get_collection(self, name: str):
        """Get collection by name."""
        return self.db[name]


# Global instance
mongodb = MongoDBClient()


# Collection names
DOCUMENTS_COLLECTION = "processed_documents"
CHUNKS_COLLECTION = "document_chunks"
TEMPLATES_COLLECTION = "templates"
METADATA_COLLECTION = "document_metadata"
