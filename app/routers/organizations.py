from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.organization import Organization
from app.models.membership import Membership, RoleType
from app.models.user import User
from app.schemas.organization import OrganizationCreate, OrganizationResponse, OrganizationUpdate
from app.auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer
import re
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/organizations", tags=["Organizations"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    username = decode_access_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def generate_slug(name: str) -> str:
    slug = name.lower()
    slug = re.sub(r'[^a-z0-9\s-]','', slug)
    slug = re.sub(r'\s+','-', slug)
    return slug.strip('-')

def get_member_role(user_id: int, org_id: int, db: Session):
    membership = db.query(Membership).filter(Membership.user == user_id, Membership.org_id == org_id).first()
    return membership.role if membership else None

@router.post("/", response_model=OrganizationResponse, status_code=201)
def create_organization(org: OrganizationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    slug = generate_slug(org.name)
    existing = db.query(Organization).filter(Organization.slug == slug).first()
    if existing:
        slug = f"{slug}={current_user.id}"

    new_org = Organization( name= org.name, slug = slug)
    db.add(new_org)
    db.flush()

    membership = Membership(
        user_id = current_user.id,
        org_id = new_org.id,
        role = RoleType.owner
    )
    db.add(membership)
    db.commit()
    db.refresh(membership)
    logger.info(f"Organization created {org.name} by {current_user.username}")
    return new_org

@router.get("/mine", response_model=list[OrganizationResponse])
def get_my_organization(db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    memberships = db.query(Membership).filter(Membership.user_id == current_user.id).all()
    org_ids = [m.org_id for m in memberships]
    return db.query(Organization).filter(Organization.id.in_(org_ids)).all()

@router.get("/{slug}", response_model=OrganizationResponse)
def get_organization(slug : str, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    role = get_member_role(current_user.id, org.id, db)
    if not role:
        raise HTTPException(status_code=403, detail="Not a member")
    return org

@router.put("/{slug}", response_model=OrganizationResponse)
def update_organization(slug: str, update: OrganizationUpdate, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    org = db.query(Organization).filter(Organization.slug == slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    role = get_member_role(current_user.id, org.id, db)
    if role != RoleType.owner:
        raise HTTPException(status_code=404, detail="Only owner can update organization")
    if update.name is not None:
        org.name = update.name
    if update.plan is not None:
        org.plan = update.plan
    db.commit()
    db.refresh(org)
    return org