from datetime import date

from pydantic import model_validator

from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema


class SeasonCreate(AppSchema):
    name: str
    start_date: date
    end_date: date
    is_active: bool = False

    @model_validator(mode="after")
    def end_after_start(self) -> "SeasonCreate":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class SeasonUpdate(AppSchema):
    name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None


class SeasonRead(UUIDSchema, TimestampSchema):
    name: str
    start_date: date
    end_date: date
    is_active: bool
