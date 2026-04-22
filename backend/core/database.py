"""
Core Database Module - DO NOT MODIFY

Provides Supabase client for database operations.
"""

from supabase import create_client, Client
import os
import logging

logger = logging.getLogger(__name__)

class Database:
    """Supabase database singleton"""
    _instance = None
    _client: Client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._init_client()
        return cls._instance
    
    def _init_client(self):
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        
        self._client = create_client(supabase_url, supabase_key)
        logger.info("Database client initialized")
    
    def table(self, name: str):
        """Get a table reference"""
        return self._client.table(name)
    
    def get_client(self) -> Client:
        return self._client

db = Database()
