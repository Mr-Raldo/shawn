"""
MongoDB Client for Civil Registry (External Database)
Manages async connection to MongoDB Atlas
"""
import logging
from typing import Optional
import certifi
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from app.config import settings

logger = logging.getLogger(__name__)


class MongoDBClient:
    """MongoDB client wrapper with lazy connection management"""

    def __init__(self):
        self._client: Optional[AsyncIOMotorClient] = None
        self._db: Optional[AsyncIOMotorDatabase] = None

    def _connect(self):
        """Establish connection to MongoDB Atlas"""
        if self._client is None:
            self._client = AsyncIOMotorClient(settings.MONGODB_URI, tlsCAFile=certifi.where())
            self._db = self._client[settings.MONGODB_DB_NAME]
            logger.info(f"MongoDB client initialized - DB: {settings.MONGODB_DB_NAME}")

    def get_database(self) -> AsyncIOMotorDatabase:
        """Get the MongoDB database instance"""
        self._connect()
        return self._db

    def get_collection(self, name: str) -> AsyncIOMotorCollection:
        """Get a specific collection"""
        self._connect()
        return self._db[name]

    async def close(self):
        """Close the MongoDB connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB connection closed")

    async def health_check(self) -> bool:
        """Check MongoDB connectivity"""
        try:
            self._connect()
            await self._client.admin.command("ping")
            return True
        except Exception as e:
            logger.error(f"MongoDB health check failed: {e}")
            return False


# Global MongoDB client instance
mongodb_client = MongoDBClient()


def get_civil_registry_collection() -> AsyncIOMotorCollection:
    """Convenience function to get the civil_registry collection"""
    return mongodb_client.get_collection("civil_registry")
