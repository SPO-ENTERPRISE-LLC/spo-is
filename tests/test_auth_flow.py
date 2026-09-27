import unittest

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from db.database import get_session
from main import app
from models.auth.base import Base


class AuthFlowTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        # Отдельная тестовая БД в памяти
        self.engine = create_async_engine(
            "sqlite+aiosqlite:///:memory:",
            poolclass=StaticPool,
        )

        self.session_factory = async_sessionmaker(
            self.engine,
            expire_on_commit=False,
        )

        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        # Подменяем настоящую БД на тестовую
        async def get_test_session():
            async with self.session_factory() as session:
                yield session

        app.dependency_overrides[get_session] = get_test_session

        self.client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        )

    async def asyncTearDown(self) -> None:
        app.dependency_overrides.clear()
        await self.client.aclose()
        await self.engine.dispose()

    async def test_complete_user_identity_flow(self) -> None:
        # 1. Создаём провайдера Telegram
        provider_response = await self.client.post(
            "/identity-providers",
            json={
                "name": "telegram",
            },
        )

        self.assertEqual(provider_response.status_code, 201)

        provider = provider_response.json()

        self.assertEqual(provider["name"], "telegram")
        provider_id = provider["id"]

        # 2. Создаём внутреннего пользователя
        user_response = await self.client.post(
            "/users",
            json={
                "login": "ivan",
                "password": "secret-password",
                "corporate_id": "student-123",
            },
        )

        self.assertEqual(user_response.status_code, 201)

        user = user_response.json()
        user_id = user["id"]

        self.assertEqual(user["login"], "ivan")
        self.assertEqual(user["corporate_id"], "student-123")
        self.assertTrue(user["is_active"])

        # Пароль и его хеш не должны возвращаться клиенту
        self.assertNotIn("password", user)
        self.assertNotIn("password_hash", user)

        # 3. Привязываем Telegram-аккаунт к пользователю
        identity_response = await self.client.post(
            "/auth/identities",
            json={
                "corporate_id": "student-123",
                "password": "secret-password",
                "provider": "telegram",
                "external_id": "845021337",
            },
        )

        self.assertEqual(identity_response.status_code, 201)

        identity = identity_response.json()
        identity_id = identity["id"]

        self.assertEqual(identity["user_id"], user_id)
        self.assertEqual(identity["provider_id"], provider_id)
        self.assertEqual(identity["external_id"], "845021337")
        self.assertIsNone(identity["revoked_at"])

        # Ту же ручку можно вызвать через login вместо corporate_id
        login_identity_response = await self.client.post(
            "/auth/identities",
            json={
                "login": "ivan",
                "password": "secret-password",
                "provider": "telegram",
                "external_id": "845021338",
            },
        )
        self.assertEqual(login_identity_response.status_code, 201)
        login_identity_id = login_identity_response.json()["id"]

        # 4. Проверяем identities пользователя
        identities_response = await self.client.get(
            f"/users/{user_id}/identities",
        )

        self.assertEqual(identities_response.status_code, 200)

        identities = identities_response.json()

        self.assertEqual(len(identities), 2)
        self.assertEqual(
            {item["id"] for item in identities},
            {identity_id, login_identity_id},
        )

        # 5. Ищем пользователя по Telegram ID
        lookup_response = await self.client.get(
            "/auth/identities",
            params={
                "provider": "telegram",
                "external_id": "845021337",
            },
        )

        self.assertEqual(lookup_response.status_code, 200)
        self.assertEqual(
            lookup_response.json(),
            {
                "user_id": user_id,
                "corporate_id": "student-123",
            },
        )

        # 6. Отзываем Telegram identity
        revoke_response = await self.client.delete(
            f"/auth/identities/{identity_id}",
        )

        self.assertEqual(revoke_response.status_code, 204)

        # 7. Отозванная identity больше не находится
        lookup_after_revoke = await self.client.get(
            "/auth/identities",
            params={
                "provider": "telegram",
                "external_id": "845021337",
            },
        )

        self.assertEqual(lookup_after_revoke.status_code, 404)
