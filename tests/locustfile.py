import os
import sys
from locust import HttpUser, task, between, events

# Add project root directory to path to allow importing modules from core, models, schemas
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.database import Base, engine, SessionLocal
import models  # Imports all models to ensure they are registered with Base metadata
from models.user import User
from models.ticket import Ticket

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    print("\n[DB SETUP] Resetting database tables for load test...")
    # Drop all existing tables and recreate them to ensure a clean state
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # Seed data
    db = SessionLocal()
    try:
        # Create a test user with ID 1
        user = User(
            id=1,
            username="testuser",
            email="testuser@example.com",
            hashed_password="dummy_hash_password123"
        )
        # Create a test ticket with ID 1 and stock of 100
        ticket = Ticket(
            id=1,
            event_name="Konser Musik Flash Sale",
            price=50000.0,
            stock=100
        )
        db.add(user)
        db.add(ticket)
        db.commit()
        print("[DB SETUP] Database successfully reset and seeded.")
    except Exception as e:
        db.rollback()
        print(f"[DB SETUP] Error seeding database: {e}")
        raise e
    finally:
        db.close()

class FlashSaleUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task
    def purchase_ticket(self):
        # JSON payload for OrderCreate matching {"ticket_id": 1}
        payload = {"ticket_id": 1}
        
        # POST /orders/?user_id=1 as query parameter
        self.client.post("/orders/?user_id=1", json=payload)
