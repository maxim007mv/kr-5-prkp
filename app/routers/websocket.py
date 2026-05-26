import json

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect

from app.dependencies import get_room_manager
from app.schemas import RoomUsersResponse
from app.storage import RoomManager

router = APIRouter()


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    room_id: str,
    ws: WebSocket,
    username: str = Query(...),
) -> None:
    manager: RoomManager = ws.app.state.room_manager

    username = username.strip()
    if not username:
        await ws.close(code=1008, reason="Username is required")
        return

    await manager.connect(room_id, username, ws)
    await manager.broadcast(
        room_id,
        {"type": "system", "room_id": room_id, "username": username, "text": f"{username} joined the room"},
    )

    try:
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await manager.send_to_user(
                    room_id, username,
                    {"type": "error", "detail": "Invalid JSON"},
                )
                continue

            if data.get("type") != "message":
                continue

            text = data.get("text", "")
            if len(text) > 300:
                await manager.send_to_user(
                    room_id, username,
                    {"type": "error", "detail": "Message is too long"},
                )
                continue

            await manager.broadcast(
                room_id,
                {"type": "message", "room_id": room_id, "username": username, "text": text},
            )
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(room_id, username)
        await manager.broadcast(
            room_id,
            {"type": "system", "room_id": room_id, "username": username, "text": f"{username} left the room"},
        )


@router.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
async def room_users(
    room_id: str,
    manager: RoomManager = Depends(get_room_manager),
) -> dict:
    return {"room_id": room_id, "users": manager.get_users(room_id)}
