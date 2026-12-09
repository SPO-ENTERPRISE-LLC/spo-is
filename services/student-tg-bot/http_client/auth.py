import os

import httpx
from http_client.client import get_client
from dotenv import load_dotenv

load_dotenv()

AUTH_URL = os.getenv("AUTH_URL")

async def init_telegram_provider() -> None:
    async with httpx.AsyncClient() as client:
        await client.post(f"{AUTH_URL}/auth/providers", json={"name": "telegram"})


async def get_user_id_by_telegram(telegram_id: int) -> str:
    client = get_client()
    resp = await client.get(
        f"{AUTH_URL}/auth/sessions/current",
        params={"provider": "telegram", "external_id": telegram_id},
    )
    resp.raise_for_status()
    session_data = resp.json()
    return session_data["user_id"]


async def get_corporate_id_by_user_id(user_id: str) -> str:
    client = get_client()
    resp = await client.get(f"{AUTH_URL}/users/{user_id}", params={"user_id": user_id})
    resp.raise_for_status()
    corporate_id = resp.json()["corporate_id"]
    if corporate_id is None:
        raise ValueError("Corporate id not found")
    return corporate_id


async def check_user_authentication(
    telegram_id: str,
) -> bool:
    if telegram_id is None:
        return False
    client = get_client()
    user_data: dict[str, str] = {
        "provider": "telegram",
        "external_id": telegram_id,
    }
    is_authorized = await client.get(
        f"{AUTH_URL}/auth/sessions/current", params=user_data
    )
    return is_authorized.is_success


async def check_user_profile(telegram_id: str) -> str:
    client = get_client()
    session_data = await client.get(
        f"{AUTH_URL}/auth/sessions/current",
        params={"provider": "telegram", "external_id": telegram_id},
    )
    if session_data.status_code in (401, 403, 404):
        raise ValueError(
            "Session not found", session_data.status_code, session_data.text
        )
    session_data = session_data.json()
    user_id = session_data.get("user_id")

    user_data = await client.get(f"{AUTH_URL}/users/{user_id}")
    if user_data.status_code in (401, 403, 404):
        raise ValueError("User not found", user_data.status_code, user_data.text)
    user_data = user_data.json()
    print(user_data)
    user_login = user_data.get("login")

    if user_login is None:
        raise ValueError("Логин не можеть быть пустым")

    return user_login


async def delete_user_session(telegram_id: str) -> None:
    client = get_client()
    session_data = await client.get(
        f"{AUTH_URL}/auth/sessions/current",
        params={"provider": "telegram", "external_id": telegram_id},
    )
    if session_data.is_success:
        session_id = session_data.json().get("session_id")
        resp = await client.delete(f"{AUTH_URL}/auth/sessions/{session_id}")
        print(f"удаление сессии {resp.status_code}, resp.text: {resp.text}")


async def create_user_session(telegram_id: str, login: str, password: str) -> httpx.Response:
    client = get_client()
    resp = await client.post(
        f"{AUTH_URL}/auth/sessions",
        json={
            "password": password,
            "provider": "telegram",
            "external_id": telegram_id,
            "login": login,
        },
    )
    return resp


async def create_user(telegram_id: str, login: str, password: str) -> None:
    client = get_client()
    resp = await client.post(
        f"{AUTH_URL}/users",
        json={
            "login": login,
            "password": password,
            "corporate_id": telegram_id,
        },
    )
    print(f"пользователь {resp.status_code}")
