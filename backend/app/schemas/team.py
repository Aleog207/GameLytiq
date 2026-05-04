from app.schemas.base import AppSchema, TimestampSchema, UUIDSchema


class TeamCreate(AppSchema):
    name: str
    city: str
    abbreviation: str
    logo_url: str | None = None


class TeamUpdate(AppSchema):
    name: str | None = None
    city: str | None = None
    abbreviation: str | None = None
    logo_url: str | None = None


class TeamRead(UUIDSchema, TimestampSchema):
    name: str
    city: str
    abbreviation: str
    logo_url: str | None
