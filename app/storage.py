from collections import defaultdict
from threading import Lock
from typing import Optional

from fastapi import WebSocket


class InMemoryStorage:
    def __init__(self) -> None:
        self._lock: Lock = Lock()
        self._tasks: dict[int, dict] = {}
        self._task_id_counter: int = 0

    def create_task(self, task_data: dict) -> dict:
        with self._lock:
            self._task_id_counter += 1
            task = {
                "id": self._task_id_counter,
                **task_data,
            }
            self._tasks[task["id"]] = task
            return dict(task)

    def get_tasks_by_owner(
        self, owner_id: int, status: Optional[str] = None, min_priority: Optional[int] = None
    ) -> list[dict]:
        with self._lock:
            result = []
            for task in self._tasks.values():
                if task["owner_id"] != owner_id:
                    continue
                if status is not None and task["status"] != status:
                    continue
                if min_priority is not None and task["priority"] < min_priority:
                    continue
                result.append(dict(task))
            return result

    def get_task(self, task_id: int) -> Optional[dict]:
        with self._lock:
            task = self._tasks.get(task_id)
            return dict(task) if task else None

    def update_task_status(self, task_id: int, status: str) -> Optional[dict]:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return None
            task["status"] = status
            return dict(task)

    def delete_task(self, task_id: int) -> bool:
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                return True
            return False

    def get_all_tasks(self) -> list[dict]:
        with self._lock:
            return [dict(t) for t in self._tasks.values()]

    def clear(self) -> None:
        with self._lock:
            self._tasks.clear()
            self._task_id_counter = 0


class RoomManager:
    def __init__(self) -> None:
        self._lock: Lock = Lock()
        self._rooms: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    async def connect(self, room_id: str, username: str, ws: WebSocket) -> None:
        await ws.accept()
        with self._lock:
            self._rooms[room_id][username] = ws

    def disconnect(self, room_id: str, username: str) -> None:
        with self._lock:
            room = self._rooms.get(room_id)
            if room and username in room:
                del room[username]
                if not room:
                    del self._rooms[room_id]

    async def broadcast(self, room_id: str, message: dict, exclude: Optional[str] = None) -> None:
        with self._lock:
            room = dict(self._rooms.get(room_id, {}))
        disconnected: list[str] = []
        for username, ws in room.items():
            if username == exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(username)
        for username in disconnected:
            self.disconnect(room_id, username)

    async def send_to_user(self, room_id: str, username: str, message: dict) -> None:
        with self._lock:
            ws = self._rooms.get(room_id, {}).get(username)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(room_id, username)

    def get_users(self, room_id: str) -> list[str]:
        with self._lock:
            return list(self._rooms.get(room_id, {}).keys())

    def clear(self) -> None:
        with self._lock:
            self._rooms.clear()
