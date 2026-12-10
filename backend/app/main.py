from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import auth
from app.database import Base, engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
app.include_router(auth.router)
