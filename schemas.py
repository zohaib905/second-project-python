from pydantic import BaseModel, EmailStr, constr
from datetime import datetime
from typing import Optional

# -----------------------------
# USER SCHEMAS
# -----------------------------
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: constr(max_length=72)

class User(UserBase):
    id: int
    role: str

    class Config:
        from_attributes = True

class UserResponse(User):
    pass

# -----------------------------
# TASK SCHEMAS
# -----------------------------
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "pending"
    due_date: Optional[datetime] = None

class TaskCreate(TaskBase):
    assignee_id: Optional[int] = None

class TaskResponse(TaskBase):
    id: int
    assignee_id: Optional[int]
    reporter_id: Optional[int]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
