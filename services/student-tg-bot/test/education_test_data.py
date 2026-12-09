from datetime import timedelta, datetime
from typing import Any

from http_client.client import get_client
from http_client.education import EDUCATION_URL, get_subject_ids, get_group_ids, get_work_data_by_subject_ids, \
    get_group_id_by_corporate


async def init_groups():
    client = get_client()
    groups: list[str] = ["08c33", "09c34", "09c35"]
    for group in groups:
        resp = await client.post(
            f"{EDUCATION_URL}/students/groups/", json={"name": group}
        )
        print(f"init group {group}:", resp.status_code, resp.text)


async def init_subjects():
    client = get_client()
    subjects: list[str] = [
        "ВНЕДРЕНИЕ ИС",
        "УПР. И АВТ. БД",
        "СТАНД. СЕРТ. И ТЕХ. ДОКУМЕНТ",
    ]
    for subject in subjects:
        resp = await client.post(f"{EDUCATION_URL}/subjects/", json={"name": subject})
        print(f"init subject {subject}:", resp.status_code, resp.text)


async def init_tasks():
    client = get_client()
    try:
        subject_ids: list[int] = await get_subject_ids()
        work_data = await get_work_data_by_subject_ids(subject_ids)
        group_ids = await get_group_ids()
        starts_at = datetime.now()
        ends_at = starts_at + timedelta(days=7)
        for group_id in group_ids:
            for work_ids, work_names in work_data:
                for work_id in work_ids:
                    task: dict[str, Any] = {
                        "work_id": work_id,
                        "group_id": group_id,
                        "starts_at": starts_at.isoformat(
                            timespec="milliseconds"
                        ).replace("+00:00", "Z"),
                        "ends_at": ends_at.isoformat(timespec="milliseconds").replace(
                            "+00:00", "Z"
                        ),
                    }
                    resp = await client.post(f"{EDUCATION_URL}/tasks/", json=task)
                    print(f"init task {task}:", resp.status_code, resp.text)
    except Exception as e:
        print(e)


async def init_works():
    client = get_client()
    titles: list[str] = ["work1", "work2", "work3"]
    subject_ids: list[int] = await get_subject_ids()
    for subject_id in subject_ids:
        for title in titles:
            resp = await client.post(
                f"{EDUCATION_URL}/subjects/works/",
                json={
                    "subject_id": subject_id,
                    "title": title,
                    "description": "test",
                    "file_id": None,
                },
            )
            print(f"init work {subject_id}:", resp.status_code, resp.text)


async def init_student(corporate_id: str) -> int:
    client = get_client()
    group_id: int = await get_group_id_by_corporate(corporate_id)
    resp = await client.post(
        f"{EDUCATION_URL}/students/",
        json={
            "group_id": group_id,
            "corporate_id": corporate_id,
            "name": "test",
            "surname": "test",
            "last_name": "test",
        },
    )
    print("Init student:", resp.status_code, resp.text)
    return resp.json().get("id")
