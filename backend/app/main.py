from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models  # noqa: F401  (registers all models on Base.metadata)
from app.api import auth, bookings, events, users
from app.api.error_handlers import register_exception_handlers
from app.db.base import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="Event Ticket Booking System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(bookings.router)
register_exception_handlers(app)


@app.get("/health")
def health_check():
    return {"status": "healthy"}