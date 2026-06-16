from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Room, TimeSlot, User
from app.schemas import RoomOut, TimeSlotOut

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomOut])
async def list_rooms(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Room).order_by(Room.id))
    return result.scalars().all()


@router.get("/{room_id}/slots", response_model=list[TimeSlotOut])
async def list_room_slots(
    room_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    room = await db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Комната не найдена")

    result = await db.execute(
        select(TimeSlot).where(TimeSlot.room_id == room_id).order_by(TimeSlot.start_time)
    )
    return result.scalars().all()
