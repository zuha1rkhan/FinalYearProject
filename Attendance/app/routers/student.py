"""
Student Router:
Handles endpoints for students to submit their attendance code 
and view their own attendance records.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
from typing import Generator

from sqlalchemy.exc import IntegrityError
from fastapi import status
import re

# Import the SessionLocal dependency from our database module
from app.database import SessionLocal

# Import our Pydantic schemas for attendance
from app.schemas import AttendanceCreate, AttendanceOut

# Import our ORM model for Attendance
from app.models import Attendance, LectureCode

# Create a new APIRouter instance for student endpoints
router = APIRouter()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to provide a database session to endpoints.
    Uses SessionLocal to create a new session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/submit-attendance", response_model=AttendanceOut)
def submit_attendance(
    attendance: AttendanceCreate,  # Attendance submission data (contains the code)
    request: Request,              # Request to read cookies
    db: Session = Depends(get_db)  # Get a DB session via dependency injection
):
    """
    Endpoint for a student to submit an attendance code.
    Steps:
    1. Retrieve the student's ID from the "user_id" cookie.
    2. Validate that the submitted attendance code exists.
    3. Check that the attendance code has not expired.
    4. Create and persist a new Attendance record with the current timestamp.
    """
    # Retrieve the student's ID from the cookie
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    if not re.fullmatch(r'\d{6}', attendance.code):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Attendance code is invalid")

    # Look up the lecture code using the submitted code
    lecture_code = db.query(LectureCode).filter(LectureCode.code == attendance.code).first()
    if not lecture_code:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance code not found"
        )
    
    if not lecture_code:
       # wrong code → 400 so students know it’s invalid
       raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid attendance code")


   # Enforce expiry with custom student-facing message
    if datetime.utcnow() > lecture_code.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Code expired — please raise your hand and tell the lecturer your name and student ID."
        )
    
    # prevent replay / duplicate submissions
    existing = db.query(Attendance).filter(
        Attendance.student_id == int(user_id),
        Attendance.lecture_code_id == lecture_code.id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already submitted attendance for this code"
        )

    # Create a new Attendance record
    attendance_record = Attendance(
        student_id=int(user_id),
        lecture_code_id=lecture_code.id,
        timestamp=datetime.utcnow()
    )
    db.add(attendance_record)
    db.commit()

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Duplicate attendance not allowed")

    db.refresh(attendance_record)  # Refresh to load any generated fields (e.g., id)
    
    return attendance_record

@router.get("/my-attendance", response_model=List[AttendanceOut])
def get_my_attendance(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Endpoint for a student to retrieve their attendance records.
    The student's identity is determined by the "user_id" cookie.
    """
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Query all attendance records for the student
    records = db.query(Attendance).filter(Attendance.student_id == int(user_id)).all()
    return records
