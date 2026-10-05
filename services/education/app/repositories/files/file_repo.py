from sqlalchemy import select

from services.education.app.models.file import File
from services.education.app.repositories.base import BaseRepository


class FileRepository(BaseRepository[File]):
    def __init__(self, session):
        super().__init__(File, session)

    async def get_by_sha256(self, sha256: str) -> File | None:
        result = await self.session.execute(select(File).where(File.sha256 == sha256))
        return result.scalar_one_or_none()
