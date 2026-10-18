from app.repositories.files import FileRepository
from app.repositories.students import StudentGroupRepository, StudentRepository
from app.repositories.subjects import SubjectRepository, WorkRepository
from app.repositories.tasks import SubmittedTaskRepository, TaskRepository

__all__ = [
    "StudentRepository",
    "StudentGroupRepository",
    "SubjectRepository",
    "WorkRepository",
    "TaskRepository",
    "SubmittedTaskRepository",
    "FileRepository",
]
