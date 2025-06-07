from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.dao import BaseDAO
from src.schedule.models import Lesson, Teacher


class LessonDAO(BaseDAO):
    model = Lesson

    @classmethod
    async def find_all(cls, session: AsyncSession, order_by: str | None = "time_from", **filter_by):
        query = select(cls.model)

        if split := filter_by.get("split"):
            del filter_by["split"]
            query = query.filter(Lesson.split.in_(split))
        if order_by:
            query = query.order_by(getattr(cls.model, order_by))
        query = query.filter_by(**filter_by)
        result = await session.execute(query)
        return result.scalars().all()


class TeacherDAO(BaseDAO):
    model = Teacher
