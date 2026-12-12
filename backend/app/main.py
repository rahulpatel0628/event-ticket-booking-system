from fastapi import FastAPI

from app.api import auth, bookings, events, users
from app.api.error_handlers import register_exception_handlers

app = FastAPI(
    title="Event Ticket Booking System",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(events.router)
app.include_router(bookings.router)
register_exception_handlers(app)


@app.get("/health")
def health_check():
    return {"status": "healthy"}