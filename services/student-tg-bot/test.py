import asyncio

from http_client.auth import AUTH_URL
from http_client.client import get_client


async def delete_user_test(telegram_id: str):
    client = get_client()

    session_resp = await client.get(
        f"{AUTH_URL}/auth/sessions/current",
        params={"provider": "telegram", "external_id": str(telegram_id)},
    )
    print("Session response:", session_resp.status_code, session_resp.text)

    if session_resp.status_code == 200:
        session_data = session_resp.json()
        session_id = session_data.get("session_id")
        user_id = session_data.get("user_id")

        if session_id:
            del_sess = await client.delete(f"{AUTH_URL}/auth/sessions/{session_id}")
            print("Delete session:", del_sess.status_code, del_sess.text)

        if user_id:
            del_user = await client.delete(f"{AUTH_URL}/users/{user_id}")
            print("Delete user:", del_user.status_code, del_user.text)
    else:
        print("Сессия не найдена, возможно юзер и так разлогинен.")


async def main():
    await delete_user_test("5986419522")


if __name__ == "__main__":
    asyncio.run(main())
