import os

from fastapi import FastAPI

from app.dependencies import get_room_manager, get_storage
from app.routers import admin, tasks, users, websocket
from app.schemas import HealthResponse
from app.storage import InMemoryStorage, RoomManager

app = FastAPI(title="Task Management API")

app.state.storage = InMemoryStorage()
app.state.room_manager = RoomManager()

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> dict:
    return {"status": "ok", "env": os.environ.get("APP_ENV", "local")}
