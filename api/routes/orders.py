import asyncio
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from core.database import get_db
from schemas.order import OrderCreate, OrderResponse
from crud.crud_order import create_order

router = APIRouter(prefix="/orders", tags=["orders"])

order_lock = asyncio.Lock()

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_new_order(order: OrderCreate, user_id: int, db: Session = Depends(get_db)):
    async with order_lock:
        return create_order(db=db, order=order, user_id=user_id)
