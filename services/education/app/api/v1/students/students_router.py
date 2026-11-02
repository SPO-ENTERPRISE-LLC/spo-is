from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.students import StudentCreate, StudentOut
from app.services.students import student_service

router = APIRouter()


@router.post("/", response_model=StudentOut)
async def create_student(payload: StudentCreate, db: AsyncSession = Depends(get_db)):
    return await student_service.create_student(db, payload)


@router.get("/", response_model=list[StudentOut])
async def list_students(db: AsyncSession = Depends(get_db)):
    return await student_service.get_all_students(db)


@router.get("/group/{group_id}", response_model=list[StudentOut])
async def list_students_by_group(group_id: int, db: AsyncSession = Depends(get_db)):
    return await student_service.get_students_by_group(db, group_id)


@router.get("/{student_id}", response_model=StudentOut)
async def get_student(student_id: int, db: AsyncSession = Depends(get_db)):
    student = await student_service.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.get("/corporate/{corporate_id}", response_model=StudentOut)
async def get_student_by_corporate_id(
    corporate_id: int, db: AsyncSession = Depends(get_db)
):
    student = await student_service.get_student_by_corporate_id(db, corporate_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student
