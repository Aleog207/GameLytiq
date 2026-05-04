import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AppSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(AppSchema):
    created_at: datetime
    updated_at: datetime


class UUIDSchema(AppSchema):
    id: uuid.UUID
