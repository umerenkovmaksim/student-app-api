from http import HTTPStatus

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.students.models import Group


@pytest.mark.anyio
async def test_create_group_with_valid_data(
    client: AsyncClient, db_session: AsyncSession
):
    group = await client.post(
        "/groups",
        json={"short_name": "Группа 1", "degree": 1, "institute": "Институт 1"},
    )

    cursor = await db_session.execute(select(Group))
    objects = cursor.fetchall()

    assert group.status_code == HTTPStatus.CREATED
    assert len(objects) == 1
