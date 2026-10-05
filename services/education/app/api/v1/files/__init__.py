from fastapi import APIRouter

from services.education.app.api.v1.files.files_router import router as files_router

router = APIRouter()
router.include_router(files_router, prefix="", tags=["files"])
