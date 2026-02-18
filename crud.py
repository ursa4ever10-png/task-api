"""CRUD operations for Users and Tasks."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
import models
import schemas
from auth import hash_password


# ============== USER CRUD ==============

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get a user by email address."""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    """Get a user by ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user."""
    hashed_password = hash_password(user.password)
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# ============== TASK CRUD ==============

def get_task(db: Session, task_id: int, owner_id: int) -> Optional[models.Task]:
    """Get a single task by ID and owner."""
    return db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == owner_id
    ).first()


def get_tasks(
    db: Session,
    owner_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    due_before = None,
    due_after = None
) -> List[models.Task]:
    """Get tasks with optional filtering."""
    query = db.query(models.Task).filter(models.Task.owner_id == owner_id)
    
    # Apply filters
    if status:
        query = query.filter(models.Task.status == status)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if category:
        query = query.filter(models.Task.category == category)
    if due_before:
        query = query.filter(models.Task.due_date <= due_before)
    if due_after:
        query = query.filter(models.Task.due_date >= due_after)
    
    return query.offset(skip).limit(limit).all()


def create_task(
    db: Session,
    task: schemas.TaskCreate,
    owner_id: int
) -> models.Task:
    """Create a new task."""
    task_data = task.model_dump()
    db_task = models.Task(**task_data, owner_id=owner_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def update_task(
    db: Session,
    task: models.Task,
    task_update: schemas.TaskUpdate
) -> models.Task:
    """Update an existing task."""
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: models.Task) -> bool:
    """Delete a task."""
    db.delete(task)
    db.commit()
    return True


def mark_task_status(
    db: Session,
    task: models.Task,
    status: str
) -> models.Task:
    """Mark task with a specific status."""
    task.status = status
    db.commit()
    db.refresh(task)
    return task
