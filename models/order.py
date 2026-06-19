from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from core.database import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    status = Column(String, default="pending", nullable=False)  # pending, success, failed
    created_at = Column(DateTime, default=func.now(), nullable=False)
