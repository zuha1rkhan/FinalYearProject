from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# -----------------------------
# USER SCHEMAS
# -----------------------------

# Base schema shared by all users
class UserBase(BaseModel):
    username: str = Field(..., example="student1")

# For user creation (registration or seeding)
class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    role: str = Field(..., example="student")  # 'student' or 'lecturer'

# For user login
class UserLogin(BaseModel):
    username: str
    password: str

# For sending user data back in responses (excluding password)
class UserOut(UserBase):
    id: int
    role: str

    class Config:
        orm_mode = True  # Allows conversion from SQLAlchemy model to response


# -----------------------------
# LECTURE CODE SCHEMAS
# -----------------------------

# Schema to return a generated code
class LectureCodeOut(BaseModel):
    id: int
    code: str
    created_at: datetime
    expires_at: datetime
    lecturer_id: int

    class Config:
        orm_mode = True


# -----------------------------
# ATTENDANCE SCHEMAS
# -----------------------------

# For attendance submission
class AttendanceCreate(BaseModel):
    code: str  # 6-digit code submitted by student


# Attendance response
class AttendanceOut(BaseModel):
    id: int
    student_id: int
    lecture_code_id: int
    timestamp: datetime

    class Config:
        orm_mode = True
