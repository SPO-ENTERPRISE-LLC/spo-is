from services.education.app.repositories.files import FileRepository
from services.education.app.repositories.students import StudentGroupRepository, StudentRepository
from services.education.app.repositories.subjects import SubjectRepository, WorkRepository
from services.education.app.repositories.tasks import SubmittedTaskRepository, TaskRepository

__all__ = [
    "StudentRepository",
    "StudentGroupRepository",
    "SubjectRepository",
    "WorkRepository",
    "TaskRepository",
    "SubmittedTaskRepository",
    "FileRepository",
]
