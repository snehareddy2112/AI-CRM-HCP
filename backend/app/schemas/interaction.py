from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class InteractionBase(BaseModel):
    hcp_name: str
    interaction_date: Optional[date] = None
    interaction_type: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    follow_up_date: Optional[date] = None
    next_action: Optional[str] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_date: Optional[date] = None
    interaction_type: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    products_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    follow_up_date: Optional[date] = None
    next_action: Optional[str] = None


class InteractionResponse(InteractionBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)