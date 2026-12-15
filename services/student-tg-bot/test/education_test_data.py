from datetime import UTC, datetime, timedelta

import httpx


GROUPS = ("08c33", "09c34", "09c35")
SUBJECTS = ("ВНЕДРЕНИЕ ИС", "УПР. И АВТ. БД", "СТАНД. СЕРТ. И ТЕХ. ДОКУМЕНТ")
WORKS = ("work1", "work2", "work3")


async def init_named_records(
    education: httpx.AsyncClient, path: str, names: tuple[str, ...]
) -> dict[str, int]:
    response = await education.get(path)
    response.raise_for_status()
    ids = {row["name"]: row["id"] for row in response.json()}
    for name in names:
        if name not in ids:
            response = await education.post(path, json={"name": name})
            response.raise_for_status()
            ids[name] = response.json()["id"]
    return {name: ids[name] for name in names}


async def init_works(education: httpx.AsyncClient, subject_id: int) -> list[int]:
    response = await education.get(f"/subjects/works/subject/{subject_id}")
    response.raise_for_status()
    ids = {work["title"]: work["id"] for work in response.json()}
    for title in WORKS:
        if title not in ids:
            response = await education.post(
                "/subjects/works/",
                json={"subject_id": subject_id, "title": title, "description": "test"},
            )
            response.raise_for_status()
            ids[title] = response.json()["id"]
    return [ids[title] for title in WORKS]


async def init_tasks(
    education: httpx.AsyncClient, group_id: int, work_ids: list[int]
) -> None:
    response = await education.get(f"/tasks/group/{group_id}")
    response.raise_for_status()
    assigned = {task["work_id"] for task in response.json()}
    start = datetime.now(UTC)
    for work_id in work_ids:
        if work_id not in assigned:
            response = await education.post(
                "/tasks/",
                json={
                    "work_id": work_id,
                    "group_id": group_id,
                    "starts_at": start.isoformat(),
                    "ends_at": (start + timedelta(days=7)).isoformat(),
                },
            )
            response.raise_for_status()


async def create_student(
    education: httpx.AsyncClient, corporate_id: str, group_id: int
) -> int:
    response = await education.post(
        "/students/",
        json={
            "group_id": group_id,
            "corporate_id": corporate_id,
            "name": "test",
            "surname": "test",
            "last_name": "test",
        },
    )
    response.raise_for_status()
    return response.json()["id"]


async def init_student(
    education: httpx.AsyncClient, corporate_id: str, group_id: int
) -> int:
    response = await education.get(f"/students/corporate/{corporate_id}")
    if response.status_code == 404:
        return await create_student(education, corporate_id, group_id)
    response.raise_for_status()
    student = response.json()
    if student["group_id"] != group_id:
        raise ValueError(f"Студент {corporate_id} уже зарегистрирован в другой группе")
    return student["id"]
