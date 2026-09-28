from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.students import StudentGroupCreate, StudentGroupOut
from services.education.app.services.students import student_service

router = APIRouter()


@router.post("/", response_model=StudentGroupOut)
async def create_group(payload: StudentGroupCreate, db: AsyncSession = Depends(get_db)):
    return await student_service.create_group(db, payload)


@router.get("/", response_model=list[StudentGroupOut])
async def list_groups(db: AsyncSession = Depends(get_db)):
    return await student_service.get_all_groups(db)
