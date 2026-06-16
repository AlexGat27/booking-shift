from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field

from app.models import UserRole


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    login: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    role: UserRole


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class TimeSlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    start_time: time
    end_time: time


class SlotAvailability(BaseModel):
    slot_id: int
    start_time: time
    end_time: time
    is_available: bool


class RoomAvailability(BaseModel):
    room_id: int
    room_name: str
    slots: list[SlotAvailability]


class BookingCreate(BaseModel):
    room_id: int
    slot_id: int
    booking_date: date = Field(
        ...,
        description="Дата бронирования в формате YYYY-MM-DD",
        examples=["2026-06-20"],
    )


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    slot_id: int
    booking_date: date
    created_at: datetime
