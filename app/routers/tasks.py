from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus
from app.storage import InMemoryStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    body: TaskCreate,
    user: dict = Depends(get_current_user),
    storage: InMemoryStorage = Depends(get_storage),
) -> dict:
    task = storage.create_task({
        "title": body.title,
        "description": body.description,
        "status": body.status,
        "priority": body.priority,
        "owner_id": user["id"],
    })
    return task


@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    status: Optional[str] = Query(None),
    min_priority: Optional[int] = Query(None),
    user: dict = Depends(get_current_user),
    storage: InMemoryStorage = Depends(get_storage),
) -> list[dict]:
    return storage.get_tasks_by_owner(user["id"], status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    user: dict = Depends(get_current_user),
    storage: InMemoryStorage = Depends(get_storage),
) -> dict:
    task = storage.get_task(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
async def update_task_status(
    task_id: int,
    body: TaskUpdateStatus,
    user: dict = Depends(get_current_user),
    storage: InMemoryStorage = Depends(get_storage),
) -> dict:
    task = storage.get_task(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_task_status(task_id, body.status)
    return updated


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    user: dict = Depends(get_current_user),
    storage: InMemoryStorage = Depends(get_storage),
) -> None:
    task = storage.get_task(task_id)
    if task is None or task["owner_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete_task(task_id)
