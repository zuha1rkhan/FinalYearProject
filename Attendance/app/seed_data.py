# seed_data.py
import random, bcrypt
from datetime import datetime, timedelta
from app.database import SessionLocal
from app.models import User, LectureCode

FAKE_NAMES = [
    "Alice Johnson", "Bob Smith", "Carla Brown", "David Wilson", "Eva Davis",
    "Frank Miller", "Grace Lee", "Hank Taylor", "Ivy Anderson", "Jack Thomas",
    "Karen White", "Liam Harris", "Mona Clark", "Nathan Lewis", "Olivia Hall",
    "Paul Young", "Queenie Adams", "Ryan Scott", "Sophie Green", "Tommy Baker",
    "Uma Robinson", "Victor Allen", "Wendy Martinez", "Xander Phillips", "Yara James",
    "Zane Turner", "Abby Campbell", "Blake Mitchell", "Chloe Parker", "Dylan Roberts",
    "Elena Collins", "Finn Edwards", "Gina Stewart", "Harvey Morris", "Isla Rogers",
    "Jasper Cook", "Kylie Morgan", "Leo Reed", "Maya Kelly", "Noah Cox",
    "Opal Simmons", "Preston Ward", "Quinn Peterson", "Riley Hughes", "Stella Price",
    "Trent Bell", "Ursula Bennett", "Vera Foster", "Wyatt Graham", "Zoe Bryant"
]


def hash_password(pwd: str) -> str:
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def seed(n_students: int = 50):
    session = SessionLocal()
    try:
        # — create lecturer —
        lecturer = User(
            username="lecturer1",
            full_name="Dr. Emma Lecturer",
            password_hash=hash_password("lecturerpass"),
            role="lecturer"
        )
        session.add(lecturer)
        session.commit()
        session.refresh(lecturer)

        # — create N students —
        students = []
        for i in range(n_students):
            name = FAKE_NAMES[i % len(FAKE_NAMES)]
            stud_num = f"S{10000 + i}"    # e.g. S10000, S10001, …
            u = User(
                username=f"student{i+1}",
                full_name=name,
                student_number=stud_num,
                password_hash=hash_password("studentpass"),
                role="student"
            )
            students.append(u)
        session.add_all(students)
        session.commit()

        # — (optionally) seed one active code for them all —
        now = datetime.utcnow()
        code = str(random.randint(100000, 999999))
        lecture_code = LectureCode(
            code=code,
            created_at=now,
            expires_at=now + timedelta(minutes=5),
            lecturer_id=lecturer.id
        )
        session.add(lecture_code)
        session.commit()
        session.refresh(lecture_code)

        print(f"👉 Lecturer created: {lecturer.full_name} (username={lecturer.username})")
        print(f"👉 {n_students} students created; all use password “studentpass”")
        print(f"👉 Active code = {lecture_code.code} (expires at {lecture_code.expires_at})")

    except Exception as e:
        session.rollback()
        print("Error seeding:", e)
    finally:
        session.close()

if __name__ == "__main__":
    seed(50)
