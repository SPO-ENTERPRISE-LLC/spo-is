import httpx


async def init_telegram_provider(auth: httpx.AsyncClient) -> None:
    response = await auth.post("/auth/providers", json={"name": "telegram"})
    if response.status_code != 409:
        response.raise_for_status()


async def create_user(
    auth: httpx.AsyncClient, corporate_id: str, login: str, password: str
) -> None:
    response = await auth.post(
        "/users",
        json={"corporate_id": corporate_id, "login": login, "password": password},
    )
    if response.status_code == 409:
        print(f"Auth: логин или corporate_id уже занят ({response.json()['detail']}).")
        return
    response.raise_for_status()
