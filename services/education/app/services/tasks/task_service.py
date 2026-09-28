from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.models.task import SubmittedTask, Task
from services.education.app.repositories.tasks import SubmittedTaskRepository, TaskRepository
from services.education.app.schemas.tasks import SubmittedTaskCreate, TaskCreate


async def create_task(db: AsyncSession, payload: TaskCreate) -> Task:
    repo = TaskRepository(db)
    task = await repo.create(Task(**payload.model_dump()))
    await db.commit()
    await db.refresh(task)
    return task


async def get_all_tasks(db: AsyncSession) -> list[Task]:
    repo = TaskRepository(db)
    return await repo.list()


async def get_task(db: AsyncSession, task_id: int) -> Task | None:
    repo = TaskRepository(db)
    return await repo.get_with_relations(task_id)


async def get_tasks_by_work(db: AsyncSession, work_id: int) -> list[Task]:
    repo = TaskRepository(db)
    return await repo.list_by_work(work_id)


async def get_tasks_by_group(db: AsyncSession, group_id: int) -> list[Task]:
    repo = TaskRepository(db)
    return await repo.list_by_group(group_id)


async def submit_task(db: AsyncSession, payload: SubmittedTaskCreate) -> SubmittedTask:
    repo = SubmittedTaskRepository(db)
    existing = await repo.get_by_task_and_student(payload.task_id, payload.student_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Task already submitted by this student",
        )
    submission = await repo.create(SubmittedTask(**payload.model_dump()))
    await db.commit()
    await db.refresh(submission)
    return submission


async def get_all_submissions(db: AsyncSession) -> list[SubmittedTask]:
    repo = SubmittedTaskRepository(db)
    return await repo.list_all()


async def get_submission(db: AsyncSession, submission_id: int) -> SubmittedTask | None:
    repo = SubmittedTaskRepository(db)
    return await repo.get(submission_id)


async def get_submissions_by_task(db: AsyncSession, task_id: int) -> list[SubmittedTask]:
    repo = SubmittedTaskRepository(db)
    return await repo.list_by_task(task_id)


async def get_submissions_by_student(
    db: AsyncSession, student_id: int
) -> list[SubmittedTask]:
    repo = SubmittedTaskRepository(db)
    return await repo.list_by_student(student_id)
