from pydantic import BaseModel, ConfigDict
from datetime import datetime

class OrderCreate(BaseModel):
    ticket_id: int

class OrderResponse(BaseModel):
    id: int
    user_id: int
    ticket_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
