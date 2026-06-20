from sqlalchemy.orm import Session
from models.ticket import Ticket
from schemas.ticket import TicketCreate
from typing import List

def create_ticket(db: Session, ticket: TicketCreate) -> Ticket:
    db_ticket = Ticket(
        event_name=ticket.event_name,
        price=ticket.price,
        stock=ticket.stock
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def get_tickets(db: Session, skip: int = 0, limit: int = 100) -> List[Ticket]:
    return db.query(Ticket).offset(skip).limit(limit).all()
