from http import HTTPStatus

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.students.models import Student
from src.students.schemas import SStudent


@pytest.mark.anyio
async def test_root(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == HTTPStatus.OK


@pytest.mark.run(order=1)
@pytest.mark.anyio
async def test_create_one_valid_student(client: AsyncClient, db_session: AsyncSession):
    student = {"email": "test@gmail.com"}
    response = await client.post("/students", json=student)
    result = await db_session.execute(select(Student))
    objects = result.fetchall()
    assert response.status_code == HTTPStatus.CREATED
    assert len(objects) == 1


@pytest.mark.run(order=1)
@pytest.mark.anyio
async def test_create_one_invalid_student(
    client: AsyncClient, db_session: AsyncSession
):
    student = {"email": "testgmail.com"}
    response = await client.post("/students", json=student)
    result = await db_session.execute(select(Student))
    objects = result.fetchall()

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert len(objects) == 0


@pytest.mark.anyio
async def test_get_student_with_valid_id(client: AsyncClient):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    response = await client.get("/students/1")

    assert response.status_code == HTTPStatus.OK
    assert (
        response.json()
        == SStudent(**{
            "id": 1,
            "student_id": None,
            "telegram_id": None,
            "email": "test@gmail.com",
            "first_name": None,
            "last_name": None,
            "group_id": None,
        }).model_dump()
    )


@pytest.mark.anyio
async def test_get_student_with_invalid_id(client: AsyncClient):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    user = await client.get("/students/2")

    assert user.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.anyio
async def test_update_student_with_valid_data(client: AsyncClient):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    new_data = {"email": "new_email@gmail.com", "first_name": "Maksim"}
    response = await client.patch("/students/1", json=new_data)
    user = (await client.get("/students/1")).json()

    for field in user:
        if user[field] and field != "id":
            assert user[field] == new_data[field]

    assert response.status_code == HTTPStatus.NO_CONTENT


@pytest.mark.anyio
async def test_update_student_with_invalid_data(client: AsyncClient):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    new_data = {"email": "invalidemailgmail.com", "first_name": "Maksim"}
    response = await client.patch("/students/1", json=new_data)
    user = (await client.get("/students/1")).json()

    for field in user:
        if user[field]:
            assert user[field] == student[field]

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


@pytest.mark.anyio
async def test_delete_student_with_valid_id(
    client: AsyncClient, db_session: AsyncSession
):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    response = await client.delete("/students/1")
    cursor = await db_session.execute(select(Student))
    objects = cursor.fetchall()

    assert len(objects) == 0
    assert response.status_code == HTTPStatus.OK


@pytest.mark.anyio
async def test_delete_student_with_invalid_id(
    client: AsyncClient, db_session: AsyncSession
):
    student = {"id": 1, "email": "test@gmail.com"}
    await client.post("/students", json=student)

    response = await client.delete("/students/2")
    cursor = await db_session.execute(select(Student))
    objects = cursor.fetchall()

    assert len(objects) == 1
    assert response.status_code == HTTPStatus.NOT_FOUND
