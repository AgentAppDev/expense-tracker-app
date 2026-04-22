"""
Supabase client bridge for app routes.

Dev Agent: use this to get the Supabase client in your routes.

Usage:
    from ..core.supabase import get_supabase_client

    @router.get("/")
    async def my_route():
        supabase = get_supabase_client()
        result = supabase.table("my_table").select("*").execute()
        return result.data
"""
from core.database import db


def get_supabase_client():
    """Get the Supabase client instance"""
    return db.get_client()
