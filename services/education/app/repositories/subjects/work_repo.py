from sqlalchemy import select
from sqlalchemy.orm import selectinload

from services.education.app.models.subject import Work
from services.education.app.repositories.base import BaseRepository


class WorkRepository(BaseRepository[Work]):
    def __init__(self, session):
        super().__init__(Work, session)

    async def list_by_subject(self, subject_id: int) -> list[Work]:
        result = await self.session.execute(
            select(Work)
            .where(Work.subject_id == subject_id)
            .options(selectinload(Work.tasks))
        )
        return list(result.scalars().all())

    async def get_with_tasks(self, work_id: int) -> Work | None:
        result = await self.session.execute(
            select(Work).where(Work.id == work_id).options(selectinload(Work.tasks))
        )
        return result.scalar_one_or_none()
