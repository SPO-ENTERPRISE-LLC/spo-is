import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage

from handlers import main_handlers


class AuthenticationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.storage = MemoryStorage()
        self.state = FSMContext(
            self.storage, StorageKey(bot_id=1, chat_id=2, user_id=3)
        )
        await self.state.set_state(main_handlers.Text.password)
        await self.state.update_data(login="student")
        self.message = SimpleNamespace(
            from_user=SimpleNamespace(id=3),
            text="test-password",
            answer=AsyncMock(),
        )
        self.lookup = AsyncMock(return_value=False)
        self.create = AsyncMock(return_value=httpx.Response(201))
        self.menu = AsyncMock()
        for name, mock in (
            ("check_user_authentication", self.lookup),
            ("create_user_session", self.create),
            ("start_message", self.menu),
        ):
            patcher = patch.object(main_handlers, name, mock)
            patcher.start()
            self.addCleanup(patcher.stop)

    async def asyncTearDown(self):
        await self.storage.close()

    async def assert_can_retry(self):
        self.assertEqual(await self.state.get_state(), "Text:password")
        self.assertEqual(await self.state.get_data(), {"login": "student"})
        self.message.answer.assert_awaited()
        self.menu.assert_not_awaited()

    async def test_wrong_password_can_be_retried_successfully(self):
        self.create.return_value = httpx.Response(401)
        await main_handlers.handle_user_password(self.message, self.state)
        await self.assert_can_retry()

        self.message.text = "corrected-password"
        self.create.return_value = httpx.Response(201)
        await main_handlers.handle_user_password(self.message, self.state)
        self.create.assert_awaited_with("3", "student", "corrected-password")
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})
        self.menu.assert_awaited_once_with(self.message)

    async def test_unexpected_status_preserves_login_and_reports_failure(self):
        for status in (404, 422, 500, 503):
            with self.subTest(status=status):
                self.message.answer.reset_mock()
                self.create.return_value = httpx.Response(status)
                await main_handlers.handle_user_password(self.message, self.state)
                await self.assert_can_retry()

    async def test_session_lookup_network_failure_allows_retry(self):
        self.lookup.side_effect = httpx.ConnectError("auth unavailable")
        await main_handlers.handle_user_password(self.message, self.state)
        await self.assert_can_retry()
        self.create.assert_not_awaited()

    async def test_session_creation_network_failure_allows_retry(self):
        self.create.side_effect = httpx.ReadTimeout("auth unavailable")
        await main_handlers.handle_user_password(self.message, self.state)
        await self.assert_can_retry()

    async def test_success_opens_menu_and_clears_state(self):
        await main_handlers.handle_user_password(self.message, self.state)
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})
        self.menu.assert_awaited_once_with(self.message)

    async def test_existing_session_opens_menu_without_creating_session(self):
        self.lookup.return_value = True
        await main_handlers.handle_user_password(self.message, self.state)
        self.create.assert_not_awaited()
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})
        self.menu.assert_awaited_once_with(self.message)

    async def test_conflicting_session_opens_menu(self):
        self.create.return_value = httpx.Response(409)
        await main_handlers.handle_user_password(self.message, self.state)
        self.assertIsNone(await self.state.get_state())
        self.assertEqual(await self.state.get_data(), {})
        self.menu.assert_awaited_once_with(self.message)

    async def test_missing_password_does_not_call_auth(self):
        self.message.text = None
        await main_handlers.handle_user_password(self.message, self.state)
        await self.assert_can_retry()
        self.lookup.assert_not_awaited()
        self.create.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
