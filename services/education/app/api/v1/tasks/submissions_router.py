from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.tasks import SubmittedTaskCreate, SubmittedTaskOut
from services.education.app.services.tasks import task_service

router = APIRouter()


@router.post("/", response_model=SubmittedTaskOut)
async def submit_task(payload: SubmittedTaskCreate, db: AsyncSession = Depends(get_db)):
    return await task_service.submit_task(db, payload)


@router.get("/", response_model=list[SubmittedTaskOut])
async def list_all_submissions(db: AsyncSession = Depends(get_db)):
    return await task_service.get_all_submissions(db)


@router.get("/task/{task_id}", response_model=list[SubmittedTaskOut])
async def list_submissions_by_task(task_id: int, db: AsyncSession = Depends(get_db)):
    return await task_service.get_submissions_by_task(db, task_id)


@router.get("/student/{student_id}", response_model=list[SubmittedTaskOut])
async def list_submissions_by_student(
    student_id: int, db: AsyncSession = Depends(get_db)
):
    return await task_service.get_submissions_by_student(db, student_id)


@router.get("/{submission_id}", response_model=SubmittedTaskOut)
async def get_submission(submission_id: int, db: AsyncSession = Depends(get_db)):
    submission = await task_service.get_submission(db, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission
