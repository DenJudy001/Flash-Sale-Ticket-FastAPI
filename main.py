from fastapi import FastAPI
from core.database import engine, Base
import models  # Import models package to register models with Base

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ticket Flash Sale Engine",
    description="Backend for handling high concurrency ticket flash sales.",
    version="0.1.0"
)

@app.get("/")
def read_root():
    return {"message": "Welcome to Ticket Flash Sale Engine API"}
