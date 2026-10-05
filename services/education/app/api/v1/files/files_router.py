from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from services.education.app.db.session import get_db
from services.education.app.schemas.files import FileOut
from services.education.app.services.files import file_service

router = APIRouter()


@router.post("/", response_model=FileOut)
async def upload_file(file: UploadFile, db: AsyncSession = Depends(get_db)):
    content = await file.read()
    return await file_service.upload_file(
        db, name=file.filename, mime_type=file.content_type, content=content
    )


@router.get("/", response_model=list[FileOut])
async def list_files(db: AsyncSession = Depends(get_db)):
    return await file_service.get_all_files(db)


@router.get("/{file_id}", response_model=FileOut)
async def get_file_meta(file_id: int, db: AsyncSession = Depends(get_db)):
    file = await file_service.get_file(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file


@router.get("/{file_id}/download")
async def download_file(file_id: int, db: AsyncSession = Depends(get_db)):
    file = await file_service.get_file(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return Response(
        content=file.data,
        media_type=file.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{file.name}"'},
    )
