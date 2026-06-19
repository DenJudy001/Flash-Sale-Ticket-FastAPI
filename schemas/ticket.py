from pydantic import BaseModel, ConfigDict

class TicketCreate(BaseModel):
    event_name: str
    price: float
    stock: int

class TicketResponse(TicketCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)
