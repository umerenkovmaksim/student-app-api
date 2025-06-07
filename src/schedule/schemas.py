from __future__ import annotations

from datetime import time, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator



class SLesson(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str = Field(..., max_length=300)
    teacher_id: int | None = None
    group_id: int = Field(...)
    building: int | None = None
    cabinet: str | None = None
    time_from: time = Field(...)
    time_to: time = Field(...)
    day_of_week: int = Field(...)
    split: int = Field(...)


class SLessonAdd(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str = Field(..., max_length=300)
    teacher_id: int = Field(...)
    group_id: int = Field(...)
    building: int | None = None
    cabinet: str | None = None
    time_from: time = Field(...)
    time_to: time = Field(...)
    day_of_week: int = Field(...)
    split: int = Field(...)


class SLessonUpd(BaseModel):
    name: str | None = Field(None, max_length=300)
    teacher_id: int | None = None
    group_id: int | None = None
    building: int | None = None
    cabinet: str | None = None
    time_from: time | None = None
    time_to: time | None = None
    day_of_week: int | None = None
    split: int | None = None


class SLessonFilter(BaseModel):
    name: str | None = Field(None, max_length=300)
    teacher_id: int | None = None
    group_id: int | None = None
    building: int | None = None
    cabinet: str | None = None
    time_from: time | None = None
    time_to: time | None = None
    day_of_week: int | None = None
    split: list[int] | None = None
    date: datetime | None = None

    @model_validator(mode="after")
    def compute_fields(self) -> SLessonFilter:
        if self.date:
            self.day_of_week = self.date.isoweekday() - 1
            week_number = self.date.isocalendar()[1]
            self.split = [0, 1] if week_number % 2 == 0 else [0, 2]
            self.date = None
        return self


class STeacher(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    telegram_id: int | None = None
    first_name: str | None = None
    middle_name: str | None = None
    last_name: str | None = None
    short_name: str = Field(..., max_length=100)


class STeacherAdd(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    telegram_id: int | None = None
    first_name: str | None = None
    middle_name: str | None = None
    last_name: str | None = None
    short_name: str = Field(..., max_length=100)


class STeacherFilter(BaseModel):
    telegram_id: int | None = None
    first_name: str | None = None
    middle_name: str | None = None
    last_name: str | None = None
    short_name: str | None = None