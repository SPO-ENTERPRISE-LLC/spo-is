from fastapi import APIRouter

from services.education.app.api.v1.tasks.submissions_router import router as submissions_router
from services.education.app.api.v1.tasks.tasks_router import router as tasks_router

router = APIRouter()
router.include_router(tasks_router, prefix="", tags=["tasks"])
router.include_router(submissions_router, prefix="/submissions", tags=["submissions"])
