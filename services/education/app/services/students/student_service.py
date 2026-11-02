from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import Student, StudentGroup
from app.repositories.students import StudentGroupRepository, StudentRepository
from app.schemas.students import StudentCreate, StudentGroupCreate


async def create_group(db: AsyncSession, payload: StudentGroupCreate) -> StudentGroup:
    repo = StudentGroupRepository(db)
    group = await repo.create(StudentGroup(**payload.model_dump()))
    await db.commit()
    await db.refresh(group)
    return group


async def get_all_groups(db: AsyncSession) -> list[StudentGroup]:
    repo = StudentGroupRepository(db)
    return await repo.list()


async def create_student(db: AsyncSession, payload: StudentCreate) -> Student:
    repo = StudentRepository(db)
    existing = await repo.get_by_corporate_id(payload.corporate_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student with this corporate_id already exists",
        )
    student = await repo.create(Student(**payload.model_dump()))
    await db.commit()
    await db.refresh(student)
    return student


async def get_all_students(db: AsyncSession) -> list[Student]:
    repo = StudentRepository(db)
    return await repo.list()


async def get_student(db: AsyncSession, student_id: int) -> Student | None:
    repo = StudentRepository(db)
    return await repo.get(student_id)


async def get_student_by_corporate_id(
    db: AsyncSession, corporate_id: str
) -> Student | None:
    repo = StudentRepository(db)
    return await repo.get_by_corporate_id(corporate_id)


async def get_students_by_group(db: AsyncSession, group_id: int) -> list[Student]:
    repo = StudentRepository(db)
    return await repo.list_by_group(group_id)
