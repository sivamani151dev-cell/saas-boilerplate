from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.organization import PlanType

class OrganizationCreate(BaseModel):
    name: str

class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    plan: Optional[str] = None

class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    plan: PlanType
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True