from fastapi import APIRouter

from services.education.app.api.v1.subjects.subjects_router import router as subjects_router
from services.education.app.api.v1.subjects.works_router import router as works_router

router = APIRouter()
router.include_router(subjects_router, prefix="", tags=["subjects"])
router.include_router(works_router, prefix="/works", tags=["works"])
