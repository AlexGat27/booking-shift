from datetime import date

import pytest
from sqlalchemy import select

from app.models import Booking, User, UserRole


@pytest.mark.asyncio
async def test_create_booking(db_session):
    user = (await db_session.execute(select(User).where(User.login == "ivan"))).scalar_one()
    room_id = 1
    slot_id = 1
    booking_date = date(2026, 6, 20)

    booking = Booking(user_id=user.id, room_id=room_id, slot_id=slot_id, booking_date=booking_date)
    db_session.add(booking)
    await db_session.commit()

    result = await db_session.execute(select(Booking).where(Booking.id == booking.id))
    assert result.scalar_one().user_id == user.id


@pytest.mark.asyncio
async def test_duplicate_booking_raises(db_session):
    user = (await db_session.execute(select(User).where(User.login == "ivan"))).scalar_one()
    booking_date = date(2026, 6, 21)

    db_session.add(Booking(user_id=user.id, room_id=1, slot_id=1, booking_date=booking_date))
    await db_session.commit()

    db_session.add(Booking(user_id=user.id, room_id=1, slot_id=1, booking_date=booking_date))
    with pytest.raises(Exception):
        await db_session.commit()
