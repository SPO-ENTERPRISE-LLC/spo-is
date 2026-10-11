from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import SessionProvider


class SessionProviderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
            self, provider_id: int
    ) -> SessionProvider | None:
        return await self.session.get(SessionProvider, provider_id)

    async def get_by_name(self, name: str) -> SessionProvider | None:
        return (
            await self.session.scalars(
                select(SessionProvider).where(SessionProvider.name == name)
            )
        ).one_or_none()

    async def get_all(self) -> list[SessionProvider]:
        return list(
            (
                await self.session.scalars(
                    select(SessionProvider).order_by(SessionProvider.id)
                )
            ).all()
        )

    async def create(self, name: str) -> SessionProvider:
        provider = SessionProvider(name=name)
        self.session.add(provider)

        await self.session.flush()

        return provider
