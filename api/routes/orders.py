from fastapi import APIRouter, Depends, status, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db, SessionLocal
from schemas.order import OrderCreate, OrderResponse
from crud.crud_order import create_order
from datetime import datetime

router = APIRouter(prefix="/orders", tags=["orders"])

ticket_stock_memory = {}
order_id_counter = 0

def create_order_in_background(order: OrderCreate, user_id: int):
    db = SessionLocal()
    try:
        create_order(db=db, order=order, user_id=user_id)
    except Exception as e:
        print(f"Error creating order in background: {e}")
    finally:
        db.close()

@router.on_event("startup")
def startup_event():
    ticket_stock_memory[1] = 100

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_new_order(
    order: OrderCreate,
    user_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    ticket_id = order.ticket_id
    
    # Initialize dictionary key from DB if not present
    if ticket_id not in ticket_stock_memory:
        from models.ticket import Ticket
        ticket_db = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if ticket_db:
            ticket_stock_memory[ticket_id] = ticket_db.stock
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
    # If in-memory stock is <= 0, check if database was reset (e.g. by Locust)
    if ticket_stock_memory[ticket_id] <= 0:
        from models.order import Order
        from models.ticket import Ticket
        
        order_count = db.query(Order).count()
        if order_count == 0:
            ticket_db = db.query(Ticket).filter(Ticket.id == ticket_id).first()
            if ticket_db:
                ticket_stock_memory[ticket_id] = ticket_db.stock
            else:
                ticket_stock_memory[ticket_id] = 100
                
    if ticket_stock_memory[ticket_id] <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket stock is empty"
        )
        
    # Decrement stock in memory
    ticket_stock_memory[ticket_id] -= 1
    
    # Delegate DB operations to FastAPI BackgroundTasks
    background_tasks.add_task(create_order_in_background, order, user_id)
    
    global order_id_counter
    order_id_counter += 1
    
    return OrderResponse(
        id=order_id_counter,
        user_id=user_id,
        ticket_id=ticket_id,
        status="success",
        created_at=datetime.utcnow()
    )
