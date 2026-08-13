from pydantic import BaseModel
from datetime import datetime
from app.models.membership import RoleType

class InviteUser(BaseModel):
    username: str
    role: RoleType = RoleType.member

class MembershipResponse(BaseModel):
    id: int
    role: RoleType
    user_id: int
    org_id: int
    created_at: datetime

    class Config:
        from_attributes= True

class UpdateRole(BaseModel):
    role: RoleType