from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from src.database import SessionDep
from src.students.dao import GroupDAO, StudentDAO
from src.students.schemas import (
    SGroup,
    SGroupAdd,
    SGroupFilter,
    SGroupUpdate,
    SStudent,
    SStudentAdd,
    SStudentFilter,
    SStudentUpdate,
)

router = APIRouter(prefix="", tags=["Студенты"])


@router.get("/students", summary="Получить всех студентов", status_code=200)
async def get_students(
    session: SessionDep, request_body: SStudentFilter = Query()
) -> list[SStudent]:
    return await StudentDAO.find_all(session=session, **request_body.model_dump(exclude_none=True))


@router.post("/students", summary="Добавить студента", status_code=201)
async def add_student(student: SStudentAdd, session: SessionDep) -> SStudent:
    return await StudentDAO.add(session=session, **student.model_dump(exclude_none=True))


@router.patch(
    "/students/{id}", summary="Изменить данные студента по ID", status_code=204
)
async def update_student_by_id(id: int, data: SStudentUpdate, session: SessionDep):
    await StudentDAO.update(
        session=session, filter_by={"id": id}, **data.model_dump(exclude_none=True)
    )


@router.get("/students/{id}", summary="Получить данные студента по ID", status_code=200)
async def get_student_by_id(id: int, session: SessionDep) -> SStudent:
    student = await StudentDAO.find_one_or_none(id=id, session=session)
    if student:
        return student
    raise HTTPException(status_code=404, detail="invalid id")


@router.delete("/students/{id}", summary="Удалить данные студента по ID")
async def delete_student_by_id(id: int, session: SessionDep):
    rows = await StudentDAO.delete(session=session, id=id)
    if not rows:
        raise HTTPException(status_code=404, detail="student is not found")


@router.get("/groups", summary="Получить все группы")
async def get_groups(
    session: SessionDep, request_body: SGroupFilter = Query()
) -> list[SGroup]:
    return await GroupDAO.find_all(session=session, **request_body.model_dump(exclude_none=True))


@router.post("/groups", summary="Добавить группу", status_code=201)
async def add_groups(group: SGroupAdd | list[SGroupAdd], session: SessionDep) -> dict:
    if isinstance(group, list):
        check = await GroupDAO.add_many(
            session=session, items=(item.model_dump(exclude_none=True) for item in group)
        )
        if check:
            return {
                "message": f"{len(check) if isinstance(check, list) else 1} group(s) was added"
            }
        return {"error": "invalid data"}
    check = await GroupDAO.add(session=session, **group.model_dump(exclude_none=True))
    if check:
        return SGroup(**check.__dict__).model_dump(exclude_none=True)
    return {"error": "invalid data"}


@router.get("/groups/{id}", summary="Получить группу по ID")
async def get_group(id: int, session: SessionDep) -> SGroup:
    return await GroupDAO.find_one_or_none(session=session, id=id)


@router.patch("/groups/{id}", summary="Обновить данные группы по ID", status_code=204)
async def update_group(id: int, group: SGroupUpdate, session: SessionDep):
    check = await GroupDAO.update(
        session=session, filter_by={"id": id}, **group.model_dump(exclude_none=True)
    )
    if not check:
        raise HTTPException(status_code=422, detail="invalid data")


@router.delete("/groups/{id}", summary="Удалить группу по ID")
async def delete_group(id: int, session: SessionDep) -> dict:
    count = await GroupDAO.delete(session=session, id=id)
    if count > 0:
        return JSONResponse(
            content={"message": f"{count} group(s) was deleted"}, status_code=200
        )
    raise HTTPException(status_code=404, detail="this group is not found")


@router.get("/institutes", summary="Получить все институты")
async def get_institutes(session: SessionDep) -> list[str]:
    return await GroupDAO.get_institutes(session=session)
