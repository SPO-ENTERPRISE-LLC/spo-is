from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.auth import Users


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: UUID) -> Users | None:
        return await self.session.get(Users, user_id)

    async def get_by_login(self, login: str) -> Users | None:
        statement = select(Users).where(Users.login == login)
        result = await self.session.scalars(statement)

        return result.one_or_none()

    async def get_by_corporate_id(self, corporate_id: str) -> Users | None:
        statement = select(Users).where(Users.corporate_id == corporate_id)
        result = await self.session.scalars(statement)

        return result.one_or_none()

    async def create(
        self,
        login: str,
        password_hash: str,
        corporate_id: str | None,
    ) -> Users:
        user = Users(
            login=login,
            password_hash=password_hash,
            corporate_id=corporate_id,
        )

        self.session.add(user)

        await self.session.flush()
        await self.session.refresh(user)

        return user

    async def deactivate(self, user_id: UUID) -> Users | None:
        user = await self.get_by_id(user_id)
        if user is None:
            return None

        if user.is_active:
            user.is_active = False
            await self.session.flush()

        return user
