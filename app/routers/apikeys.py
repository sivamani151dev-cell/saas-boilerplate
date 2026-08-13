from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.apikey import APIKey
from app.models.membership import Membership, RoleType
from app.models.organization import Organization
from app.models.user import User
from app.schemas.apikey import APIKeyCreate, APIKeyResponse
from app.auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer
import secrets 
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/apikeys", tags=["API Keys"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    username = decode_access_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/", response_model=APIKeyResponse, status_code=201)
def create_api_key(key_data: APIKeyCreate, org_id: int, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == org_id).first()
    if not membership or membership.role not in [RoleType.owner, RoleType.admin]:
        raise HTTPException(status_code=403, detail="Only owner or admin can create API keys")

    api_key = secrets.token_urlsafe(32)
    new_key = APIKey(
        name = key_data.name,
        key = api_key,
        org_id = org_id
    )
    db.add(new_key)
    db.commit()
    db.refresh(new_key)
    return new_key

@router.get("/", response_model=list[APIKeyResponse])
def get_api_keys(org_id: int, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    return db.query(APIKey).filter(APIKey.org_id == org_id).all()

@router.delete("/{key_id}", status_code=204)
def revoke_api_key(key_id: int, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    key = db.query(APIKey).filter(APIKey.id == key_id).first()
    if not key:
        raise HTTPException(status_code=404, detail="API Key not found")
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == key.org_id).first()
    if not membership or membership.role not in [RoleType.owner , RoleType.admin]:
        raise HTTPException(status_code=403, detail="Not Authorized")
    db.delete(key)
    db.commit()
    return None