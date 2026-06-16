from datetime import time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import hash_password
from app.models import Room, TimeSlot, User, UserRole

ROOMS = [
    ("Кайфовая комната", [(time(9, 0), time(11, 0)), (time(13, 0), time(16, 0))]),
    ("Банька", [(time(9, 0), time(12, 0)), (time(14, 0), time(17, 0))]),
    ("Диджитал комната", [(time(10, 0), time(12, 0)), (time(15, 0), time(18, 0))]),
]

USERS = [
    ("ivan", "1qaz2wsx", UserRole.employee),
    ("maria", "qwerty12345", UserRole.employee),
    ("admin", "admin-password", UserRole.admin),
]


async def seed_data(db: AsyncSession) -> None:
    existing = await db.execute(select(User).limit(1))
    if existing.scalar_one_or_none():
        return

    for login, password, role in USERS:
        db.add(User(login=login, password_hash=hash_password(password), role=role))

    for room_name, slots in ROOMS:
        room = Room(name=room_name)
        db.add(room)
        await db.flush()
        for start, end in slots:
            db.add(TimeSlot(room_id=room.id, start_time=start, end_time=end))

    await db.commit()
