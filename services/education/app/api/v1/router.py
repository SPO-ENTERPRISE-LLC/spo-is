from fastapi import APIRouter

from services.education.app.api.v1 import tasks
from services.education.app.api.v1 import files, students, subjects

api_router = APIRouter()
api_router.include_router(students.router, prefix="/students")
api_router.include_router(subjects.router, prefix="/subjects")
api_router.include_router(tasks.router, prefix="/tasks")
api_router.include_router(files.router, prefix="/files")
