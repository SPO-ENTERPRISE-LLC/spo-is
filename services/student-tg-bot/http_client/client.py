import httpx

client: httpx.AsyncClient | None = None


def get_client() -> httpx.AsyncClient:
    global client
    if client is None or client.is_closed:
        client = httpx.AsyncClient(
            timeout=httpx.Timeout(10, connect=10), follow_redirects=True
        )
    return client


async def close_client() -> None:
    global client
    if client is not None and not client.is_closed:
        await client.aclose()
    client = None
