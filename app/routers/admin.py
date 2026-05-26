from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_storage, require_admin
from app.schemas import AdminStatsResponse
from app.storage import InMemoryStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
async def admin_stats(
    user: dict = Depends(require_admin),
    storage: InMemoryStorage = Depends(get_storage),
) -> dict:
    all_tasks = storage.get_all_tasks()
    by_status: dict[str, int] = {"todo": 0, "in_progress": 0, "done": 0}
    for task in all_tasks:
        s = task["status"]
        if s in by_status:
            by_status[s] += 1
    return {"total_tasks": len(all_tasks), "by_status": by_status}


@router.delete("/tasks/{task_id}", status_code=204)
async def admin_delete_task(
    task_id: int,
    user: dict = Depends(require_admin),
    storage: InMemoryStorage = Depends(get_storage),
) -> None:
    if not storage.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
