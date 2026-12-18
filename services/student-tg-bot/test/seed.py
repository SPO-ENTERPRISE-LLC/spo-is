import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv

from test.auth_test_data import create_user, init_telegram_provider
from test.education_test_data import (
    GROUPS,
    SUBJECTS,
    init_named_records,
    init_student,
    init_tasks,
    init_works,
)


async def main() -> None:
    load_dotenv()
    auth_url = os.getenv("AUTH_URL")
    education_url = os.getenv("EDUCATION_URL")
    if not auth_url or not education_url:
        raise SystemExit("Укажите AUTH_URL и EDUCATION_URL в .env бота.")

    corporate_id = "p09s3452"
    async with (
        httpx.AsyncClient(base_url=auth_url) as auth,
        httpx.AsyncClient(base_url=education_url) as education,
    ):
        await init_telegram_provider(auth)
        await create_user(auth, corporate_id, login=corporate_id, password="test-student")
        groups = await init_named_records(education, "/students/groups/", GROUPS)
        await init_student(education, corporate_id, groups["09c34"])
        subjects = await init_named_records(education, "/subjects/", SUBJECTS)
        work_ids = []
        for subject_id in subjects.values():
            work_ids.extend(await init_works(education, subject_id))
        for group_id in groups.values():
            await init_tasks(education, group_id, work_ids)
    print("Подготовка тестовых данных завершена.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except httpx.HTTPStatusError as exc:
        sys.exit(f"{exc.request.method} {exc.request.url}: HTTP {exc.response.status_code}")
    except httpx.RequestError as exc:
        sys.exit(f"Ошибка соединения с {exc.request.url}: {exc}")
