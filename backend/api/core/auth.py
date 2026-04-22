"""
Auth bridge for app routes.

Exposes get_current_user from core auth module.
Dev Agent: import from here, not from core.auth directly.

Usage in your routes:
    from fastapi import Depends
    from ..core.auth import get_current_user

    @router.get("/")
    async def my_route(user: dict = Depends(get_current_user)):
        user_id = user["sub"]  # This is the user's UUID
        ...
"""
from core.auth import get_current_user, create_access_token, verify_token

__all__ = ["get_current_user", "create_access_token", "verify_token"]
