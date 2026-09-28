from fastapi import APIRouter

from services.education.app.api.v1.students.groups_router import router as groups_router
from services.education.app.api.v1.students.students_router import router as students_router

router = APIRouter()
router.include_router(students_router, prefix="", tags=["students"])
router.include_router(groups_router, prefix="/groups", tags=["student-groups"])
