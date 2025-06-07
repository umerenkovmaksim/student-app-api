from typing import Any, Type, List, Tuple, Dict
from sqlalchemy import delete as sqlalchemy_delete
from sqlalchemy import update as sqlalchemy_update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select


class BaseDAO:
    model: Type
    order_by: str | None = None

    @classmethod
    async def find_all(
        cls, session: AsyncSession, order_by: str | None = None, **filter_by: Any
    ) -> List[Any]:
        query = select(cls.model).filter_by(**filter_by)
        if order_by:
            query = query.order_by(getattr(cls.model, order_by))
        result = await session.execute(query)
        return result.scalars().all()

    @classmethod
    async def find_one_or_none(
        cls, session: AsyncSession, **filter_by: Any
    ) -> Any | None:
        query = select(cls.model).filter_by(**filter_by)
        result = await session.execute(query)
        return result.scalar_one_or_none()

    @classmethod
    async def add(cls, session: AsyncSession, **values: Any) -> Any:
        new_instance = cls.model(**values)
        session.add(new_instance)
        try:
            await session.commit()
            return new_instance
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def add_many(
        cls, session: AsyncSession, items: List[Dict[str, Any]]
    ) -> List[Any]:
        objects = []
        try:
            for item in items:
                new_instance = cls.model(**item)
                session.add(new_instance)
                objects.append(new_instance)
            await session.commit()
            return objects
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def update(
        cls, session: AsyncSession, filter_by: Dict[str, Any], **values: Any
    ) -> int:
        query = (
            sqlalchemy_update(cls.model)
            .where(*[getattr(cls.model, k) == v for k, v in filter_by.items()])
            .values(**values)
            .execution_options(synchronize_session="fetch")
        )
        try:
            result = await session.execute(query)
            await session.commit()
            return result.rowcount
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def delete(
        cls, session: AsyncSession, delete_all: bool = False, **filter_by: Any
    ) -> int:
        if not delete_all and not filter_by:
            raise ValueError("No objects to delete")

        query = sqlalchemy_delete(cls.model).filter_by(**filter_by)
        try:
            result = await session.execute(query)
            await session.commit()
            return result.rowcount
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def get_or_create(
        cls, session: AsyncSession, **values: Any
    ) -> Tuple[Any, bool]:
        try:
            instance = await cls.find_one_or_none(session=session, **values)
            if instance:
                return instance, False
            instance = await cls.add(session=session, **values)
            return instance, True
        except IntegrityError:
            return await cls.find_one_or_none(session=session, **values), False
