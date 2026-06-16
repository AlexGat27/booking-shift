from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth import get_current_user
from app.database import get_db
from app.models import Booking, Room, TimeSlot, User, UserRole
from app.schemas import BookingCreate, BookingOut, RoomAvailability, SlotAvailability

router = APIRouter(tags=["bookings"])


@router.get("/availability", response_model=list[RoomAvailability])
async def get_availability(
    date: date = Query(
        ...,
        description="Дата для проверки занятости в формате YYYY-MM-DD",
        examples=["2026-06-15"],
    ),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    rooms_result = await db.execute(
        select(Room).options(selectinload(Room.slots)).order_by(Room.id)
    )
    rooms = rooms_result.scalars().all()

    bookings_result = await db.execute(select(Booking).where(Booking.booking_date == date))
    booked_slot_ids = {b.slot_id for b in bookings_result.scalars().all()}

    return [
        RoomAvailability(
            room_id=room.id,
            room_name=room.name,
            slots=[
                SlotAvailability(
                    slot_id=slot.id,
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    is_available=slot.id not in booked_slot_ids,
                )
                for slot in sorted(room.slots, key=lambda s: s.start_time)
            ],
        )
        for room in rooms
    ]


@router.post("/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
async def create_booking(
    data: BookingCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    room = await db.get(Room, data.room_id)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Комната не найдена")

    slot = await db.get(TimeSlot, data.slot_id)
    if not slot or slot.room_id != data.room_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Слот не найден")

    existing = await db.execute(
        select(Booking).where(
            Booking.room_id == data.room_id,
            Booking.slot_id == data.slot_id,
            Booking.booking_date == data.booking_date,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Слот уже занят")

    booking = Booking(
        user_id=user.id,
        room_id=data.room_id,
        slot_id=data.slot_id,
        booking_date=data.booking_date,
    )
    db.add(booking)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Слот уже занят")

    await db.refresh(booking)
    return booking


@router.get("/bookings/me", response_model=list[BookingOut])
async def my_bookings(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Booking).where(Booking.user_id == user.id).order_by(Booking.booking_date, Booking.id)
    )
    return result.scalars().all()


@router.delete("/bookings/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_booking(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    booking = await db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Бронь не найдена")

    if booking.user_id != user.id and user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Нет прав на отмену")

    await db.delete(booking)
    await db.commit()
