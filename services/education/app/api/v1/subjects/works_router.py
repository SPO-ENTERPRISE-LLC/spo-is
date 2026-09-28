from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.subjects import WorkCreate, WorkOut
from services.education.app.services.subjects import subject_service

router = APIRouter()


@router.post("/", response_model=WorkOut)
async def create_work(payload: WorkCreate, db: AsyncSession = Depends(get_db)):
    return await subject_service.create_work(db, payload)


@router.get("/subject/{subject_id}", response_model=list[WorkOut])
async def list_works_by_subject(subject_id: int, db: AsyncSession = Depends(get_db)):
    return await subject_service.get_works_by_subject(db, subject_id)


@router.get("/{work_id}", response_model=WorkOut)
async def get_work(work_id: int, db: AsyncSession = Depends(get_db)):
    work = await subject_service.get_work(db, work_id)
    if not work:
        raise HTTPException(status_code=404, detail="Work not found")
    return work
