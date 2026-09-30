from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from service_auth.models import IdentityProvider


class IdentityProviderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
            self, provider_id: int
    ) -> IdentityProvider | None:
        return await self.session.get(IdentityProvider, provider_id)

    async def get_by_name(self, name: str) -> IdentityProvider | None:
        return (
            await self.session.scalars(
                select(IdentityProvider).where(IdentityProvider.name == name)
            )
        ).one_or_none()

    async def get_all(self) -> list[IdentityProvider]:
        return list(
            (
                await self.session.scalars(
                    select(IdentityProvider).order_by(IdentityProvider.id)
                )
            ).all()
        )

    async def create(self, name: str) -> IdentityProvider:
        provider = IdentityProvider(name=name)
        self.session.add(provider)

        await self.session.flush()

        return provider
