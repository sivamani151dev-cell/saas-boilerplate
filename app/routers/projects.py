from fastapi import APIRouter, Depends, HTTPException
from app.auth import decode_access_token
from app.database import get_db
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.models.user import User
from sqlalchemy.orm import Session
from app.models.membership import Membership
from app.models.organization import Organization
from fastapi.security import OAuth2PasswordBearer
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/projects", tags=["Projects"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token : str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    username  = decode_access_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/", response_model=ProjectResponse, status_code=201)
def create_project(project: ProjectCreate, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == project.org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member of this organization")
    new_project = Project(
        name = project.name,
        description = project.description,
        org_id = project.org_id
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project

@router.get("/",response_model=list[ProjectResponse])
def get_projects(org_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    return db.query(Project).filter(Project.org_id == org_id).all()

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, update: ProjectUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == project.org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    if update.name is not None:
        project.name = update.name
    if update.description is not None:
        project.description = update.description
    if update.is_active is not None:
        project.is_active = update.is_active
    db.commit()
    db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == project.org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    db.delete(project)
    db.commit()
    return None