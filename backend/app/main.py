from fastapi import FastAPI

app = FastAPI(
    title="Event Ticket Booking System",
    version="1.0.0",
)

@app.get("/health")
def health_check():
    return {"status": "healthy"}