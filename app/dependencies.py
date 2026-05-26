from typing import Optional

from fastapi import Depends, Header, HTTPException, Request

from app.storage import InMemoryStorage, RoomManager


async def get_storage(request: Request) -> InMemoryStorage:
    return request.app.state.storage


async def get_room_manager(request: Request) -> RoomManager:
    return request.app.state.room_manager


async def get_current_user(
    x_user_id: str | None = Header(None, alias="X-User-Id"),
    x_user_role: str | None = Header("user", alias="X-User-Role"),
) -> dict:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    try:
        user_id = int(x_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")
    if user_id <= 0:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")
    return {"id": user_id, "role": x_user_role or "user"}


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
