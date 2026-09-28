from services.education.app.models.subject import Subject
from services.education.app.repositories.base import BaseRepository


class SubjectRepository(BaseRepository[Subject]):
    def __init__(self, session):
        super().__init__(Subject, session)
