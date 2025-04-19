from sqlalchemy import String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UniqueConstraint
from datetime import datetime
from .database import Base
from typing import List, Optional

# Create a user table which will store all students and lecturers
class User(Base):
    __tablename__ = "users"

    # Primary key ID
    id: Mapped[int] = mapped_column(primary_key=True)

    # No duplicates for usernames allowed
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    # Password will be stored as a hashed string
    password_hash: Mapped[str] = mapped_column(String, nullable=False)


    full_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    student_number: Mapped[Optional[str]] = mapped_column(String(20), unique=True, nullable=True)

    # 'student' or 'lecturer', max 10 characters in the string
    role: Mapped[str] = mapped_column(String(10))

    # If the user is a student - all their attendance submissions
    attendance_records: Mapped[List["Attendance"]] = relationship(back_populates="student", cascade="all, delete")

    # If the user is a lecturer - all their generated codes
    lecture_codes: Mapped[List["LectureCode"]] = relationship(back_populates="lecturer", cascade="all, delete")



class LectureCode(Base):
    __tablename__ = "lecture_codes"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(6), unique=True, nullable=False)

    # Use a callable for default, not the datetime class itself
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    expires_at: Mapped[datetime]

    lecturer_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lecturer: Mapped[User] = relationship(back_populates="lecture_codes")
    attendance_records: Mapped[List["Attendance"]] = relationship(
        back_populates="lecture_code", cascade="all, delete"
    )

# Attendance table - records which student submitted which code
class Attendance(Base):
    __tablename__ = "attendance"


    # Enforcing a "no replay" at the DB layer
    __table_args__ = (
        UniqueConstraint("student_id", "lecture_code_id", name="uq_student_code"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    # Student who submitted the code
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    # LectureCode used by student
    lecture_code_id: Mapped[int] = mapped_column(ForeignKey("lecture_codes.id", ondelete="CASCADE"))

    # Timestamp when attendance was submitted
    timestamp: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # Relationship back to User (student)
    student: Mapped[User] = relationship(back_populates="attendance_records")
    
    # Relationship back to LectureCode
    lecture_code: Mapped[LectureCode] = relationship(back_populates="attendance_records")