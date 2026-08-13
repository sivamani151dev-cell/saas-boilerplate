from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.task import Task
from app.models.project import Project
from app.models.membership import Membership
from app.models.user import User
from app.schemas.task import TaskCreate, TaskResponse, TaskStatus, TaskUpdate
from app.auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tasks", tags=["Tasks"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    username = decode_access_token(token)
    if not username:
        raise HTTPException(status_code=401,detail="Invalid or expired token")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == project.org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    new_task = Task(
        title = task.title,
        description = task.description,
        project_id = task.project_id,
        assigned_to = task.assigned_to
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.get("/", response_model=list[TaskResponse])
def get_tasks(project_id: int, db : Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = db.query(Membership).filter(Membership.user_id == current_user.id, Membership.org_id == project.org_id).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not a member")
    return db.query(Task).filter(Task.project_id == project_id).all()

@router.get("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, update: TaskUpdate, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if update.title is not None:
        task.title = update.title
    if update.description is not None:
        task.description = update.description
    if update.project_id is not None:
        task.project_id = update.project_id
    if update.assigned_to is not None:
        task.assigned_to = update.assigned_to
    db.commit()
    db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user : User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return None