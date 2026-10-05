from sqlalchemy import select
from sqlalchemy.orm import selectinload

from services.education.app.models.task import SubmittedTask
from services.education.app.repositories.base import BaseRepository


class SubmittedTaskRepository(BaseRepository[SubmittedTask]):
    def __init__(self, session):
        super().__init__(SubmittedTask, session)

    async def get_by_task_and_student(
        self, task_id: int, student_id: int
    ) -> SubmittedTask | None:
        result = await self.session.execute(
            select(SubmittedTask).where(
                SubmittedTask.task_id == task_id,
                SubmittedTask.student_id == student_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_task(self, task_id: int) -> list[SubmittedTask]:
        result = await self.session.execute(
            select(SubmittedTask)
            .where(SubmittedTask.task_id == task_id)
            .options(
                selectinload(SubmittedTask.student),
                selectinload(SubmittedTask.file),
            )
        )
        return list(result.scalars().all())

    async def list_by_student(self, student_id: int) -> list[SubmittedTask]:
        result = await self.session.execute(
            select(SubmittedTask)
            .where(SubmittedTask.student_id == student_id)
            .options(selectinload(SubmittedTask.task))
        )
        return list(result.scalars().all())

    async def list_all(self, limit: int = 100, offset: int = 0) -> list[SubmittedTask]:
        result = await self.session.execute(
            select(SubmittedTask)
            .limit(limit)
            .offset(offset)
            .options(
                selectinload(SubmittedTask.student),
                selectinload(SubmittedTask.task),
                selectinload(SubmittedTask.file),
            )
        )
        return list(result.scalars().all())
