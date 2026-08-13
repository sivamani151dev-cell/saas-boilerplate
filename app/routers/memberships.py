from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.organization import Organization
from app.models.membership import Membership, RoleType
from app.models.user import User
from app.schemas.membership import InviteUser, UpdateRole, MembershipResponse
from app.auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/organizations", tags=["Memberships"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    username = decode_access_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/{slug}/invite", response_model=MembershipResponse, status_code=201)
def invite_user(slug: str, invite: InviteUser, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    current_membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == org.id).first()
    if not current_membership or current_membership.role not in [RoleType.owner, RoleType.admin]:
        raise HTTPException(status_code=403, detail="Only owner or admin can invite")

    user_to_invite = db.query(User).filter(User.username == invite.username).first()
    if not user_to_invite:
        raise HTTPException(status_code=404, detail="User not found")

    existing = db.query(Membership).filter(Membership.user_id == user_to_invite.id, Membership.org_id == org.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already a member")

    new_membership = Membership(
        user_id = user_to_invite.id,
        org_id = org.id,
        role = invite.role
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    return new_membership

@router.get("/{slug}/members", response_model=list[MembershipResponse])
def get_members(slug: str, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Oragnization not found")
    return db.query(Membership).filter(Membership.org_id == org.id).all()

@router.delete("/{slug}/memebers/{user_id}", status_code=204)
def remove_member(slug: str, user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    current_membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == org.id).first()
    if not current_membership or current_membership.role != RoleType.owner:
        raise HTTPException(status_code=403, detail="Only owner can remove memebers")

    membership = db.query(Membership).filter(Membership.user_id == user_id, Membership.org_id == org.id).first()
    if not membership:
        raise HTTPException(status_code=404, detail="Member not found")
    db.delete(membership)
    db.commit()
    return None