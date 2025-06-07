from http import HTTPStatus

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.students.models import StudentConfirmation
from src.students.schemas import SStudent


@pytest.mark.anyio
async def test_create_confirmation_code_with_valid_data(
    client: AsyncClient, db_session: AsyncSession
):
    response = await client.post(
        "/auth/students/create_confirmation",
        json={"email": "test@gmail.com", "telegram_id": 123},
    )
    cursor = await db_session.execute(select(StudentConfirmation))
    objects = cursor.fetchall()

    assert response.status_code == HTTPStatus.CREATED
    assert len(objects) == 1


@pytest.mark.anyio
async def test_create_confirmation_code_with_invalid_data(
    client: AsyncClient, db_session: AsyncSession
):
    response = await client.post(
        "/auth/students/create_confirmation",
        json={"email": "testgmail.com", "telegram_id": "qwqwc"},
    )
    cursor = await db_session.execute(select(StudentConfirmation))
    objects = cursor.fetchall()

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert len(objects) == 0


@pytest.mark.anyio
async def test_create_user_with_valid_confirmation(
    client: AsyncClient, db_session: AsyncSession
):
    user = {"id": 1, "email": "test@gmail.com", "telegram_id": 123}
    response = await client.post("/auth/students/create_confirmation", json=user)
    cursor = await db_session.execute(select(StudentConfirmation))
    code = cursor.scalar_one_or_none().code
    response = await client.post(
        "/auth/students/confirm_create", json={"email": "test@gmail.com", "code": code}
    )

    assert response.status_code == HTTPStatus.CREATED
    assert (
        response.json()
        == SStudent(**{
            "id": 1,
            "student_id": None,
            "telegram_id": 123,
            "email": "test@gmail.com",
            "first_name": None,
            "last_name": None,
            "group_id": None,
        }).model_dump()
    )
