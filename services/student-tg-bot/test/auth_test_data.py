from http_client.client import get_client
from http_client.auth import AUTH_URL


async def create_user(corporate_id: str, login: str, password: str) -> None:
    client = get_client()
    resp = await client.post(
        f"{AUTH_URL}/users",
        json={
            "login": login,
            "password": password,
            "corporate_id": corporate_id,
        },
    )
    print(f"пользователь {resp.status_code}")
