from datetime import datetime, timezone

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt, field_validator


class EventCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    starts_at: AwareDatetime  # a timezone is required
    price: int = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        # SQLite drops timezones, so convert to UTC before saving
        return value.astimezone(timezone.utc).replace(tzinfo=None)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: int
    seats_available: int

    @field_validator("starts_at")
    @classmethod
    def mark_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(gt=0)
