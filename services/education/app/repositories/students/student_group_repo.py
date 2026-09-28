from services.education.app.models.student import StudentGroup
from services.education.app.repositories.base import BaseRepository


class StudentGroupRepository(BaseRepository[StudentGroup]):
    def __init__(self, session):
        super().__init__(StudentGroup, session)
