from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.passwords import hash_password
from app.db.database import get_session
from app.models import User
from app.repository.session import UserSessionRepository
from app.repository.user import UserRepository
from app.schemas.user import UserResponse, UserCreate

router = APIRouter(prefix="/users", tags=["users"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, session: SessionDep) -> User:
    repository = UserRepository(session)

    if await repository.get_by_login(payload.login):
        raise HTTPException(status_code=409, detail="Login already exists")

    if payload.corporate_id is not None and await repository.get_by_corporate_id(
        payload.corporate_id
    ):
        raise HTTPException(status_code=409, detail="Corporate ID already exists")

    password_hash = await run_in_threadpool(hash_password, payload.password)
    try:
        user = await repository.create(
            login=payload.login,
            password_hash=password_hash,
            corporate_id=payload.corporate_id,
        )
        await session.commit()

    except IntegrityError as exc:
        await session.rollback()

        raise HTTPException(status_code=409, detail="User already exists") from exc

    return user

@router.get("", response_model=list[UserResponse])
async def list_users(session: SessionDep) -> list[User]:
    return await UserRepository(session).get_all()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: UUID, session: SessionDep) -> User:
    user = await UserRepository(session).get_by_id(user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: UUID, session: SessionDep) -> None:
    user = await UserRepository(session).deactivate(user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    await UserSessionRepository(session).revoke_active_by_user_id(user_id)

    await session.commit()
