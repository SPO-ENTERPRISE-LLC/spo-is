from services.education.app.schemas.files import FileOut
from services.education.app.schemas.students import (
    StudentCreate,
    StudentGroupCreate,
    StudentGroupOut,
    StudentOut,
)
from services.education.app.schemas.subjects import SubjectCreate, SubjectOut, WorkCreate, WorkOut
from services.education.app.schemas.tasks import (
    SubmittedTaskCreate,
    SubmittedTaskOut,
    TaskCreate,
    TaskOut,
)

__all__ = [
    "StudentCreate",
    "StudentOut",
    "StudentGroupCreate",
    "StudentGroupOut",
    "SubjectCreate",
    "SubjectOut",
    "WorkCreate",
    "WorkOut",
    "TaskCreate",
    "TaskOut",
    "SubmittedTaskCreate",
    "SubmittedTaskOut",
    "FileOut",
]
