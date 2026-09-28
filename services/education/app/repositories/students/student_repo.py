from sqlalchemy import select
from sqlalchemy.orm import selectinload

from services.education.app.models.student import Student
from services.education.app.repositories.base import BaseRepository


class StudentRepository(BaseRepository[Student]):
    def __init__(self, session):
        super().__init__(Student, session)

    async def get_by_corporate_id(self, corporate_id: str) -> Student | None:
        result = await self.session.execute(
            select(Student).where(Student.corporate_id == corporate_id)
        )
        return result.scalar_one_or_none()

    async def list_by_group(self, group_id: int) -> list[Student]:
        result = await self.session.execute(
            select(Student)
            .where(Student.group_id == group_id)
            .options(selectinload(Student.group))
        )
        return list(result.scalars().all())
