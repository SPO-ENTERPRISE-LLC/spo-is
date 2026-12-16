import os
from typing import Any

from http_client.client import get_client
from dotenv import load_dotenv

from datetime import datetime

load_dotenv()

EDUCATION_URL = os.getenv("EDUCATION_URL")


async def get_student_name(
        corporate_id: str,
) -> tuple[str, str, str]:
    client = get_client()
    resp = await client.get(
        f"{EDUCATION_URL}/students/corporate/{corporate_id}",
    )

    print(
        "get student name:",
        resp.status_code,
        resp.text,
        f"{EDUCATION_URL}/students/{corporate_id}",
    )
    return (
        resp.json().get("name"),
        resp.json().get("surname"),
        resp.json().get("last_name"),
    )


async def check_student(corporate_id: str):
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/students/{corporate_id}")
    return resp.is_success


async def get_student_id_by_corporate(corporate_id: str) -> int:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/students/corporate/{corporate_id}")
    resp.raise_for_status()
    return resp.json()["id"]


async def get_groups() -> list[dict[str, Any]]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/students/groups/")
    print("Status:", resp.status_code)
    print("Response:", resp.text)
    return resp.json()


async def get_group_id_by_corporate_id(corporate_id: str) -> int:
    user_group: str = corporate_id[1:-2].replace("s", "c")
    client = get_client()
    groups = await client.get(f"{EDUCATION_URL}/students/groups/")
    resp: int | None = next(
        (g["id"] for g in groups.json() if g["name"] == user_group), None
    )
    if resp is None:
        raise ValueError("Group not found")
    return resp


async def get_subjects() -> list[tuple[str, str]]:
    subjects: list[tuple[str, str]] = []
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/subjects/")
    for subject in resp.json():
        subjects.append((subject["id"], subject["name"]))
    return subjects


async def get_subject_ids() -> list[int]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/subjects/")
    return [subject["id"] for subject in resp.json()]


async def get_group_id_by_corporate(corporate_id: str) -> int:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/students/corporate/{corporate_id}")
    if resp in (401, 402, 403, 404):
        raise ValueError("get_group_id_by_corporate:", resp.status_code, resp.text)
    resp_dict = resp.json()
    return resp_dict["group_id"]


async def get_tasks_by_group_id(group_id: int) -> list[dict[str, Any]]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/tasks/group/{group_id}")
    return resp.json()


async def get_task_ids() -> list[int]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/tasks/")
    return [task["id"] for task in resp.json()]


async def get_work_data_by_subject_ids(
        subject_ids: list[int],
) -> list[tuple[list[int], list[str]]]:
    client = get_client()
    resps: list[tuple[list[int], list[str]]] = []
    for subject_id in subject_ids:
        resp = await client.get(f"{EDUCATION_URL}/subjects/works/subject/{subject_id}")
        resps.append(
            (
                [work["id"] for work in resp.json()],
                [work["title"] for work in resp.json()],
            )
        )
    return resps


async def get_group_ids() -> list[int]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/students/groups/")
    return [group["id"] for group in resp.json()]


async def get_work_data(work_id: int) -> tuple[str, str, int]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/subjects/works/{work_id}")
    if resp.json() is None or resp.status_code in (401, 402, 404):
        raise ValueError("get_work_data:", resp.status_code, resp.text)

    resp_dict: dict[str, Any] = resp.json()
    title: str = resp_dict["title"]
    description: str = resp_dict["description"]
    file_id: int = resp_dict["file_id"]
    return title, description, file_id


async def get_task_data(task_id: int) -> tuple[int, str, str, str]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/tasks/{task_id}")
    if resp.json() is None or resp.status_code in (401, 402, 404):
        raise ValueError("get_task_data:", resp.status_code, resp.text)
    task: dict[str, Any] = resp.json()

    work_id: int = task["work_id"]
    created_at: datetime = datetime.fromisoformat(task["created_at"])
    starts_at: datetime = datetime.fromisoformat(task["starts_at"])
    ends_at: datetime = datetime.fromisoformat(task["ends_at"])

    created_at_formated, starts_at_formated, ends_at_formated = created_at.strftime("%Y-%m-%d | %H:%m"), starts_at.strftime(
        "%Y-%m-%d | %H:%m"), ends_at.strftime("%Y-%m-%d | %H:%m")

    return work_id, created_at_formated, starts_at_formated, ends_at_formated


async def get_works_by_subject_id(subject_id: int) -> list[dict[str, Any]]:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/subjects/works/subject/{subject_id}")
    return resp.json()


async def download_file(file_id: int) -> bytes:
    client = get_client()
    resp = await client.get(f"{EDUCATION_URL}/files/{file_id}/download")
    return resp.content


async def upload_file(
        binary_data: bytes,
        filename: str = "upload",
        content_type: str = "application/octet-stream",
) -> int:
    client = get_client()
    resp = await client.post(
        f"{EDUCATION_URL}/files/",
        files={"file": (filename, binary_data, content_type)},
    )
    resp.raise_for_status()
    print("Upload file:", resp.status_code, resp.text)
    return resp.json()["id"]


async def submit_task(
        task_id: int, corporate_id: str, file_id: int, submitted_by_user_id: str
) -> None:
    student_id = await get_student_id_by_corporate(corporate_id)
    client = get_client()
    submission: dict[str, Any] = {
        "task_id": task_id,
        "student_id": student_id,
        "submitted_by_user_id": submitted_by_user_id,
        "submitted_via": "telegram",
        "file_id": file_id,
    }
    resp = await client.post(f"{EDUCATION_URL}/tasks/submissions/", json=submission)
    resp.raise_for_status()
    print("submit task: ", resp.status_code, resp.text)
