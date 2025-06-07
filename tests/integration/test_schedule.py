from http import HTTPStatus

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.schedule.models import Lesson


@pytest.mark.anyio
async def test_add_lesson(client: AsyncClient, db_session: AsyncSession):
    response = await client.post(
        "/schedule/lessons",
        json={
            "teacher_id": 1,
            "group_id": 1,
            "date": "2025-01-01",
            "time": "10:00",
        },
    )
    cursor = await db_session.execute(select(Lesson))
    objects = cursor.fetchall()

    assert response.status_code == HTTPStatus.CREATED
    assert len(objects) == 1


@pytest.mark.anyio
async def test_get_lessons(client: AsyncClient, db_session: AsyncSession):
    response = await client.get("/schedule/lessons")
    cursor = await db_session.execute(select(Lesson))
    objects = cursor.fetchall()

    assert response.status_code == HTTPStatus.OK
    assert len(objects) == 1
