from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        return await self.session.get(User, user_id)

    async def get_all(self) -> list[User]:
        return list(
            (
                await self.session.scalars(
                    select(User).order_by(User.id)
                )
            ).all()
        )

    async def get_by_login(self, login: str) -> User | None:
        return (
            await self.session.scalars(
                select(User).where(User.login == login)
            )
        ).one_or_none()

    async def get_by_corporate_id(self, corporate_id: str) -> User | None:
        return (
            await self.session.scalars(select(User).where(User.corporate_id == corporate_id))
        ).one_or_none()

    async def create(
        self,
        login: str,
        password_hash: str,
        corporate_id: str | None,
    ) -> User:
        user = User(
            login=login,
            password_hash=password_hash,
            corporate_id=corporate_id,
        )

        self.session.add(user)

        await self.session.flush()
        await self.session.refresh(user)

        return user

    async def deactivate(self, user_id: UUID) -> User | None:
        user = await self.get_by_id(user_id)

        if user is not None and user.is_active:
            user.is_active = False
            await self.session.flush()

        return user
