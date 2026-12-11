from fastapi import FastAPI

from app.api import auth

app = FastAPI(
    title="Event Ticket Booking System",
    version="1.0.0",
)

app.include_router(auth.router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}