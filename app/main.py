from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import async_session
from app.routers import auth, bookings, rooms
from app.seed import seed_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_session() as db:
        await seed_data(db)
    yield


app = FastAPI(title="Room Booking", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
