# database.py
import sqlite3
import datetime
# from passlib.context import CryptContext

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

#############
import bcrypt

def hash_password(password: str) -> str:
    # Generate a salt and hash the password.
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    # Return the hashed password as a utf-8 string.
    return hashed.decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    # Check if the provided password matches the stored hashed password.
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
#############

class AttendanceDatabase:
    def __init__(self, db_name="attendance.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.init_db()

    def init_db(self):
        c = self.conn.cursor()
        # Users table: stores both students and lecturers
        c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student', 'lecturer'))
        )
        ''')
        # Attendance table: records attendance submissions
        c.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            lecture_code TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
        ''')
        # Lecture codes table: stores generated codes by lecturers
        c.execute('''
        CREATE TABLE IF NOT EXISTS lecture_codes (
            code TEXT PRIMARY KEY,
            lecturer_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            expires_at DATETIME,
            FOREIGN KEY(lecturer_id) REFERENCES users(user_id)
        )
        ''')
        self.conn.commit()

    # def add_user(self, username, password, role):
    #     hashed = pwd_context.hash(password)
    #     try:
    #         self.conn.execute(
    #             "INSERT INTO users (username, hashed_password, role) VALUES (?, ?, ?)",
    #             (username, hashed, role)
    #         )
    #         self.conn.commit()
    #         return True
    #     except sqlite3.IntegrityError:
    #         return False

    ###############
    def add_user(self, username, password, role):
        hashed = hash_password(password)  # Use our new helper
        try:
            self.conn.execute(
                "INSERT INTO users (username, hashed_password, role) VALUES (?, ?, ?)",
                (username, hashed, role)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    ###############


    def get_user_by_username(self, username):
        c = self.conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        return c.fetchone()

    def get_user_by_id(self, user_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return c.fetchone()

    # def verify_user(self, username, password, role):
    #     user = self.get_user_by_username(username)
    #     if user and user["role"] == role and pwd_context.verify(password, user["hashed_password"]):
    #         return user
    #     return None

    ########
    def verify_user(self, username, password, role):
        user = self.get_user_by_username(username)
        if user and user["role"] == role and verify_password(password, user["hashed_password"]):
            return user
        return None
    ########

    def add_attendance(self, user_id, lecture_code):
        self.conn.execute(
            "INSERT INTO attendance (user_id, lecture_code) VALUES (?, ?)",
            (user_id, lecture_code)
        )
        self.conn.commit()

    def add_lecture_code(self, code, lecturer_id, valid_minutes=5):
        now = datetime.datetime.now()
        expires_at = (now + datetime.timedelta(minutes=valid_minutes)).isoformat()

        try:
            self.conn.execute(
                "INSERT INTO lecture_codes (code, lecturer_id, expires_at) VALUES (?, ?, ?)",
                (code, lecturer_id, expires_at)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_active_lecture_code(self):
        now = datetime.datetime.now()
        c = self.conn.cursor()
        c.execute("SELECT * FROM lecture_codes WHERE expires_at > ? ORDER BY created_at DESC LIMIT 1", (now,))
        return c.fetchone()

    def get_attendance_records_by_code(self, code):
        c = self.conn.cursor()
        c.execute("SELECT a.*, u.username FROM attendance a JOIN users u ON a.user_id = u.user_id WHERE lecture_code = ?", (code,))
        return c.fetchall()

# Create a global database instance to be imported by other modules
db = AttendanceDatabase()
