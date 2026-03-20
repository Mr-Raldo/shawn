"""
Supabase database client initialization and helper functions
"""
from supabase import create_client, Client
from app.config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Supabase client wrapper with connection management"""

    def __init__(self):
        self._client: Optional[Client] = None

    def get_client(self) -> Client:
        """Get or create Supabase client instance"""
        if self._client is None:
            try:
                self._client = create_client(
                    settings.SUPABASE_URL,
                    settings.SUPABASE_KEY
                )
                logger.info("Supabase client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")
                raise

        return self._client

    def get_service_client(self) -> Client:
        """Get Supabase client with service role key for admin operations"""
        try:
            service_client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_KEY
            )
            logger.info("Supabase service client initialized")
            return service_client
        except Exception as e:
            logger.error(f"Failed to initialize Supabase service client: {e}")
            raise


# Global Supabase client instance
supabase_client = SupabaseClient()


def get_db() -> Client:
    """Dependency to get database client"""
    return supabase_client.get_client()


def get_service_db() -> Client:
    """Dependency to get service role database client"""
    return supabase_client.get_service_client()
