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

from app.auth import lecturer_required, get_current_user

# Import our DB session dependency
from app.database import SessionLocal

# Import ORM models and Pydantic schemas
from app.models import LectureCode, Attendance, User
from app.schemas import LectureCodeOut
from app.schemas import AttendanceOut
from pydantic import BaseModel

router = APIRouter()


# router = APIRouter(
#     prefix="/lecturer",
#     dependencies=[Depends(lecturer_required)],
#     tags=["lecturer"],
# )

router = APIRouter(
    #  dependencies=[Depends(lecturer_required)],
     tags=["lecturer"],
)

#####################

def get_db() -> Generator[Session, None, None]:
    """
    Provides a new database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

<<<<<<< HEAD
@router.post("/generate-code", response_model=LectureCodeOut)
=======


class AttendanceRecordOut(BaseModel):
    id:                 int
    student_full_name:  str
    lecture_code_id:    int
        orm_mode = True

class ManualIn(BaseModel):
    student_id: int

class ManualOut(BaseModel):
    student_full_name: str
    student_id: int
    timestamp: datetime

    class Config:
        orm_mode = True

@router.post("/manual-add", response_model=ManualOut)
def manual_add(
    payload: ManualIn,
    db: Session = Depends(get_db),
):
    # attach to the latest code (even if expired)
    code = db.query(LectureCode).order_by(LectureCode.created_at.desc()).first()
    if not code:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No lecture code to attach to")
    # verify the student exists
    student = db.query(User).filter(User.id == payload.student_id, User.role == "student").first()
    if not student:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Student not found")
    # record attendance
    rec = Attendance(student_id=student.id, lecture_code_id=code.id)
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return ManualOut(
        student_full_name=student.full_name,
        student_id=student.id,
        timestamp=rec.timestamp
    )


@router.post("/generate-code", dependencies=[Depends(lecturer_required)], response_model=LectureCodeOut)
>>>>>>> eba2700 (Improved Web Design and functionality)
def generate_attendance_code(
    request: Request,              # Needed to get lecturer's cookie
    db: Session = Depends(get_db)  # Get a database session
):
    """
    Endpoint for a lecturer to generate a new 6-digit attendance code.
    Steps:
    1. Retrieve the lecturer's ID from the "user_id" cookie.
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
<<<<<<< HEAD
    expires_at = now + timedelta(minutes=5)
=======
    # expires_at = now + timedelta(minutes=5)
    expires_at = now + timedelta(minutes=1)
>>>>>>> eba2700 (Improved Web Design and functionality)
    
    # Create a new LectureCode record
    lecture_code = LectureCode(
        code=code,
        created_at=now,
        expires_at=expires_at,
        lecturer_id=lecturer.id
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

=======
    return {
        "id":           lecture_code.id,
        "code":         lecture_code.code,
        "created_at":   lecture_code.created_at,
        "expires_at":   lecture_code.expires_at,
        "lecturer_id":  lecture_code.lecturer_id
    }

@router.get(
    "/records",
    dependencies=[Depends(lecturer_required)],
    response_model=List[AttendanceRecordOut]
)
def get_attendance_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # find latest active code for this lecturer
    now = datetime.utcnow()
    code = (
        db.query(LectureCode)
          .filter(
             LectureCode.lecturer_id == current_user.id,
             LectureCode.expires_at > now
          )
          .order_by(LectureCode.created_at.desc())
          .first()
    )
    if not code:
        raise HTTPException(
          status_code=status.HTTP_404_NOT_FOUND,
          detail="No active attendance code found"
        )

    recs = (
      db.query(Attendance)
        .filter(Attendance.lecture_code_id == code.id)
        .all()
    )
    # build the output
    out = []
    for r in recs:
        out.append(AttendanceRecordOut(
            id                = r.id,
            student_full_name = r.student.full_name,
            lecture_code_id   = r.lecture_code_id,
            timestamp         = r.timestamp
        ))
    return out

@router.get("/current-code", response_model=LectureCodeOut)
def current_attendance_code(db: Session = Depends(get_db)):
    """
    Public: returns the most‐recent *active* code (expires_at > now),
    or 404 if there's no live window.
    """
    now = datetime.utcnow()
    code = (
        db.query(LectureCode)
          .filter(LectureCode.expires_at > now)
          .order_by(LectureCode.created_at.desc())
          .first()
    )
    if not code:
        # no live window → client will hide the countdown
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No active attendance code")
    return code
>>>>>>> eba2700 (Improved Web Design and functionality)
