"""
Lecturer Router:
Handles endpoints for lecturers to generate a new attendance code 
and to view attendance records for their generated codes.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from typing import List
from typing import Generator

# Import our DB session dependency
from app.database import SessionLocal

# Import ORM models and Pydantic schemas
from app.models import LectureCode, Attendance, User
from app.schemas import LectureCodeOut
from app.schemas import AttendanceOut

router = APIRouter()

def get_db() -> Generator[Session, None, None]:
    """
    Provides a new database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate-code", response_model=LectureCodeOut)
def generate_attendance_code(
    request: Request,              # Needed to get lecturer's cookie
    db: Session = Depends(get_db)  # Get a database session
):
    """
    Endpoint for a lecturer to generate a new 6-digit attendance code.
    Steps:
    1. Retrieve the lecturer's ID from the "user_id" cookie.
    2. Verify that the user is a lecturer.
    3. Generate a random 6-digit code.
    4. Create a LectureCode record with current timestamp and expiry (5 minutes from now).
    5. Save and return the LectureCode.
    """
    # Retrieve the lecturer's user ID from the cookie
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Ensure the user is indeed a lecturer
    lecturer = db.query(User).filter(User.id == int(user_id), User.role == "lecturer").first()
    if not lecturer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized as lecturer"
        )
    
    # Generate a random 6-digit code
    code = str(random.randint(100000, 999999))
    
    # Set timestamps: code is created now and expires in 5 minutes
    now = datetime.utcnow()
    expires_at = now + timedelta(minutes=5)
    
    # Create a new LectureCode record
    lecture_code = LectureCode(
        code=code,
        created_at=now,
        expires_at=expires_at,
        lecturer_id=lecturer.id
    )
    db.add(lecture_code)
    db.commit()
    db.refresh(lecture_code)
    
    return lecture_code

@router.get("/records", response_model=List[AttendanceOut])
def get_attendance_records(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    lecturer = db.query(User).filter(User.id == int(user_id), User.role == "lecturer").first()
    if not lecturer:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized as lecturer")
    
    lecture_code = (
        db.query(LectureCode)
        .filter(LectureCode.lecturer_id == lecturer.id, LectureCode.expires_at > datetime.utcnow())
        .order_by(LectureCode.created_at.desc())
        .first()
    )
    
    if not lecture_code:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active attendance code found")
    
    records = db.query(Attendance).filter(Attendance.lecture_code_id == lecture_code.id).all()
    return records

