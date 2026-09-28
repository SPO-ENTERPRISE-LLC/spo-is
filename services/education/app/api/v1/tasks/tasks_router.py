from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.tasks import TaskCreate, TaskOut
from services.education.app.services.tasks import task_service

router = APIRouter()


@router.post("/", response_model=TaskOut)
async def create_task(payload: TaskCreate, db: AsyncSession = Depends(get_db)):
    return await task_service.create_task(db, payload)


@router.get("/", response_model=list[TaskOut])
async def list_tasks(db: AsyncSession = Depends(get_db)):
    return await task_service.get_all_tasks(db)


@router.get("/work/{work_id}", response_model=list[TaskOut])
async def list_tasks_by_work(work_id: int, db: AsyncSession = Depends(get_db)):
    return await task_service.get_tasks_by_work(db, work_id)


@router.get("/group/{group_id}", response_model=list[TaskOut])
async def list_tasks_by_group(group_id: int, db: AsyncSession = Depends(get_db)):
    return await task_service.get_tasks_by_group(db, group_id)


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    task = await task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
