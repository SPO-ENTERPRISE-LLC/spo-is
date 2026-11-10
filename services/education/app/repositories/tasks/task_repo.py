from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.task import Task
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, session):
        super().__init__(Task, session)

    async def list_by_work(self, work_id: int) -> list[Task]:
        result = await self.session.execute(
            select(Task).where(Task.work_id == work_id).options(selectinload(Task.work))
        )
        return list(result.scalars().all())

    async def list_with_work(self) -> list[Task]:
        result = await self.session.execute(
            select(Task).options(selectinload(Task.work))
        )
        return list(result.scalars().all())

    async def list_by_group(self, group_id: int) -> list[Task]:
        result = await self.session.execute(
            select(Task)
            .where(Task.group_id == group_id)
            .options(selectinload(Task.work))
        )
        return list(result.scalars().all())

    async def get_with_relations(self, task_id: int) -> Task | None:
        result = await self.session.execute(
            select(Task)
            .where(Task.id == task_id)
            .options(selectinload(Task.work), selectinload(Task.group))
        )
        return result.scalar_one_or_none()
