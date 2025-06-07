from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict

from src.database import SessionDep
from src.schedule.dao import LessonDAO, TeacherDAO
from src.schedule.schemas import (
    SLesson,
    SLessonAdd,
    SLessonFilter,
    STeacher,
    STeacherAdd,
    STeacherFilter,
)

router = APIRouter(prefix="/schedule", tags=["Расписание"])


@router.get("/lessons", summary="Получить все пары")
async def get_lessons(
    session: SessionDep, request_body: SLessonFilter = Query()
) -> List[SLesson]:
    return await LessonDAO.find_all(
        session=session, **request_body.model_dump(exclude_none=True)
    )


@router.get("/lessons/{id}", summary="Получить пару по ID")
async def get_lesson_by_id(session: SessionDep, id: int) -> SLesson:
    lesson = await LessonDAO.find_one_or_none(session=session, id=id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("/lessons", summary="Добавить пару")
async def add_lesson(
    session: SessionDep,
    lesson: SLessonAdd,
) -> SLesson:
    return await LessonDAO.add(session=session, **lesson.model_dump(exclude_none=True))


@router.patch("/lessons/{id}", summary="Обновить данные о паре")
async def update_lesson(
    session: SessionDep, id: int, request_body: SLessonFilter = Query()
) -> Dict[str, str]:
    updated = await LessonDAO.update(
        session=session, filter_by={"id": id}, **request_body.model_dump(exclude_none=True)
    )
    if updated:
        return {"message": f"{updated} lines was updated"}
    raise HTTPException(status_code=404, detail="Lesson not found")


@router.delete("/lessons/{id}", summary="Удалить данные о паре")
async def delete_lesson(session: SessionDep, id: int) -> Dict[str, str]:
    deleted = await LessonDAO.delete(session=session, id=id)
    if deleted:
        return {"message": "Lesson was deleted"}
    raise HTTPException(status_code=404, detail="Lesson not found")


@router.get(
    "/teachers", summary="Получить всех преподавателей"
)
async def get_teachers(session: SessionDep, filter: STeacherFilter = Query()) -> List[STeacher]:
    return await TeacherDAO.find_all(session=session, order_by="short_name", **filter.model_dump(exclude_none=True))


@router.post("/teachers", summary="Создать преподавателя")
async def create_teacher(session: SessionDep, teacher: STeacherAdd) -> STeacher:
    return await TeacherDAO.add(session=session, **teacher.model_dump(exclude_none=True))


@router.get(
    "/teachers/{id}", summary="Получить преподавателя по ID"
)
async def get_teacher_by_id(session: SessionDep, id: int) -> STeacher:
    teacher = await TeacherDAO.find_one_or_none(session=session, id=id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher
