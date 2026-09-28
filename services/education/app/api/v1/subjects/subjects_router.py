from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.subjects import SubjectCreate, SubjectOut
from services.education.app.services.subjects import subject_service

router = APIRouter()


@router.post("/", response_model=SubjectOut)
async def create_subject(payload: SubjectCreate, db: AsyncSession = Depends(get_db)):
    return await subject_service.create_subject(db, payload)


@router.get("/", response_model=list[SubjectOut])
async def list_subjects(db: AsyncSession = Depends(get_db)):
    return await subject_service.get_all_subjects(db)


@router.get("/{subject_id}", response_model=SubjectOut)
async def get_subject(subject_id: int, db: AsyncSession = Depends(get_db)):
    subject = await subject_service.get_subject(db, subject_id)
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject
