from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.models.subject import Subject, Work
from services.education.app.repositories.subjects import SubjectRepository, WorkRepository
from services.education.app.schemas.subjects import SubjectCreate, WorkCreate


async def create_subject(db: AsyncSession, payload: SubjectCreate) -> Subject:
    repo = SubjectRepository(db)
    subject = await repo.create(Subject(**payload.model_dump()))
    await db.commit()
    await db.refresh(subject)
    return subject


async def get_all_subjects(db: AsyncSession) -> list[Subject]:
    repo = SubjectRepository(db)
    return await repo.list()


async def get_subject(db: AsyncSession, subject_id: int) -> Subject | None:
    repo = SubjectRepository(db)
    return await repo.get(subject_id)


async def create_work(db: AsyncSession, payload: WorkCreate) -> Work:
    repo = WorkRepository(db)
    work = await repo.create(Work(**payload.model_dump()))
    await db.commit()
    await db.refresh(work)
    return work


async def get_works_by_subject(db: AsyncSession, subject_id: int) -> list[Work]:
    repo = WorkRepository(db)
    return await repo.list_by_subject(subject_id)


async def get_work(db: AsyncSession, work_id: int) -> Work | None:
    repo = WorkRepository(db)
    return await repo.get_with_tasks(work_id)
