from fastapi import FastAPI
from core.database import engine, Base
import models  # Import models package to register models with Base
from api.routes import users_router, tickets_router, orders_router

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Ticket Flash Sale Engine",
    description="Backend for handling high concurrency ticket flash sales.",
    version="0.1.0"
)

# Register routes
app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(orders_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Ticket Flash Sale Engine API"}

