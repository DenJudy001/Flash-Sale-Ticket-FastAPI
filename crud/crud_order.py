from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.ticket import Ticket
from models.user import User
from models.order import Order
from schemas.order import OrderCreate

def create_order(db: Session, order: OrderCreate, user_id: int) -> Order:
    # Optional check: Cek apakah user ada untuk menghindari foreign key IntegrityError
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found"
        )

    # 1. Cek apakah tiket dengan ID yang dikirim ada di database.
    ticket = db.query(Ticket).filter(Ticket.id == order.ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # 2. Cek apakah stock dari tiket tersebut > 0. Jika stock <= 0, langsung lemparkan HTTPException status 400.
    if ticket.stock <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket stock is empty"
        )
    
    # 3. Jika stok tersedia, kurangi stock tiket sebanyak 1.
    # Lakukan secara atomik menggunakan update query SQLAlchemy.
    updated_rows = db.query(Ticket).filter(
        Ticket.id == order.ticket_id,
        Ticket.stock > 0
    ).update({"stock": Ticket.stock - 1}, synchronize_session=False)
    
    # Jika updated_rows == 0, berarti stok habis saat di-update oleh request concurrent lain
    if updated_rows == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket stock is empty"
        )
    
    # 4. Buat objek Order baru ke tabel orders.
    db_order = Order(
        user_id=user_id,
        ticket_id=order.ticket_id,
        status="success"
    )
    db.add(db_order)
    
    # 5. Panggil db.commit() dan db.refresh()
    db.commit()
    db.refresh(db_order)
    return db_order
