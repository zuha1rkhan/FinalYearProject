# seed_data.py
"""
This script seeds the PostgreSQL database with dummy data for the Student Attendance System.
It creates sample lecturer and student users, generates a dummy attendance code for the lecturer,
and creates an attendance record for the student using that code.
"""

from datetime import datetime, timedelta
import random
import bcrypt

from .database import SessionLocal
from .models import User, LectureCode, Attendance

# Utility function to hash a plain password using bcrypt
def hash_password(plain_password: str) -> str:
    """
    Hash the plain text password using bcrypt.
    Returns the hashed password as a string.
    """
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")

def seed():
    # Create a new database session
    session = SessionLocal()
    try:
        # --- Create Dummy Users ---
        # Create a lecturer user
        lecturer = User(
            username="lecturer1",
            password_hash=hash_password("lecturerpass"),  # Replace with your desired password
            role="lecturer"
        )
        # Create a student user
        student = User(
            username="student1",
            password_hash=hash_password("studentpass"),  # Replace with your desired password
            role="student"
        )
        # Add both users to the session and commit
        session.add_all([lecturer, student])
        session.commit()
        # Refresh to load generated IDs
        session.refresh(lecturer)
        session.refresh(student)

        # --- Create Dummy Lecture Code ---
        now = datetime.utcnow()
        # Generate a random 6-digit code
        code = str(random.randint(100000, 999999))
        lecture_code = LectureCode(
            code=code,
            created_at=now,
            expires_at=now + timedelta(minutes=5),  # Expires in 5 minutes
            lecturer_id=lecturer.id
        )
        session.add(lecture_code)
        session.commit()
        session.refresh(lecture_code)

        # --- Create Dummy Attendance Record ---
        # Assume the student submits the attendance using the generated code
        attendance = Attendance(
            student_id=student.id,
            lecture_code_id=lecture_code.id,
            timestamp=datetime.utcnow()
        )
        session.add(attendance)
        session.commit()

        print("Dummy data seeded successfully!")
    except Exception as e:
        session.rollback()
        print("Error seeding data:", e)
    finally:
        session.close()

if __name__ == "__main__":
    seed()
