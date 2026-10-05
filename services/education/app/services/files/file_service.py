import hashlib

from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.models.file import File
from services.education.app.repositories.files import FileRepository


async def upload_file(
    db: AsyncSession, name: str, mime_type: str, content: bytes
) -> File:
    sha256 = hashlib.sha256(content).hexdigest()
    repo = FileRepository(db)

    existing = await repo.get_by_sha256(sha256)
    if existing:
        return existing

    file = await repo.create(
        File(
            name=name,
            mime_type=mime_type,
            size_bytes=len(content),
            sha256=sha256,
            data=content,
        )
    )
    await db.commit()
    await db.refresh(file)
    return file


async def get_file(db: AsyncSession, file_id: int) -> File | None:
    repo = FileRepository(db)
    return await repo.get(file_id)


async def get_all_files(db: AsyncSession) -> list[File]:
    repo = FileRepository(db)
    return await repo.list()
