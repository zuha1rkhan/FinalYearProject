import sqlite3
import getpass

class AttendanceDatabase:
    def __init__(self, db_name="attendance.db"):
        self.db_name = db_name
        self.connection = None
        self.cursor = None

    def _connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()
        self._create_tables()

    def _create_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                student_name TEXT NOT NULL
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY,
                subject_name TEXT NOT NULL
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS lecturers (
                lecturer_id INTEGER PRIMARY KEY,
                lecturer_name TEXT NOT NULL
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS lecture_codes (
                code TEXT PRIMARY KEY,
                subject_id INTEGER,
                lecturer_id INTEGER,
                FOREIGN KEY (subject_id) REFERENCES subjects (subject_id),
                FOREIGN KEY (lecturer_id) REFERENCES lecturers (lecturer_id)
            )
        ''')
        self.connection.commit()

    def authenticate_user(self):
        username = input("Enter username: ")
        password = getpass.getpass("Enter password: ")
        if username == "RHUL123" and password == "RHUL2021":
            print("Login successful!")
            self._connect()
        else:
            print("Invalid username or password. Access denied.")
            exit()

    def add_student(self):
        student_id = int(input("Enter student ID: "))
        student_name = input("Enter student name: ")
        try:
            self.cursor.execute('INSERT INTO students (student_id, student_name) VALUES (?, ?)', (student_id, student_name))
            self.connection.commit()
            print(f"Student {student_name} added successfully!")
        except sqlite3.IntegrityError:
            print(f"Student with ID {student_id} already exists.")

    def record_attendance(self):
        student_id = int(input("Enter student ID for attendance: "))
        self.cursor.execute('INSERT INTO attendance (student_id) VALUES (?)', (student_id,))
        self.connection.commit()
        print(f"Attendance recorded for student ID {student_id}.")

    def view_students(self):
        self.cursor.execute('SELECT * FROM students')
        students = self.cursor.fetchall()
        if students:
            print("Student List:")
            for student in students:
                print(f"ID: {student[0]}, Name: {student[1]}")
        else:
            print("No students found.")

    def view_attendance(self):
        self.cursor.execute('''
            SELECT a.id, s.student_name, s.student_id, a.timestamp
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
        ''')
        records = self.cursor.fetchall()
        if records:
            print("Attendance Records:")
            for record in records:
                print(f"Record ID: {record[0]}, Name: {record[1]}, ID: {record[2]}, Timestamp: {record[3]}")
        else:
            print("No attendance records found.")

    def add_subject(self):
        subject_id = int(input("Enter subject ID: "))
        subject_name = input("Enter subject name: ")
        try:
            self.cursor.execute('INSERT INTO subjects (subject_id, subject_name) VALUES (?, ?)', (subject_id, subject_name))
            self.connection.commit()
            print(f"Subject {subject_name} added successfully!")
        except sqlite3.IntegrityError:
            print(f"Subject with ID {subject_id} already exists.")

    def add_lecturer(self):
        lecturer_id = int(input("Enter lecturer ID: "))
        lecturer_name = input("Enter lecturer name: ")
        try:
            self.cursor.execute('INSERT INTO lecturers (lecturer_id, lecturer_name) VALUES (?, ?)', (lecturer_id, lecturer_name))
            self.connection.commit()
            print(f"Lecturer {lecturer_name} added successfully!")
        except sqlite3.IntegrityError:
            print(f"Lecturer with ID {lecturer_id} already exists.")

    def add_lecture_code(self):
        code = input("Enter lecture code: ")
        subject_id = int(input("Enter subject ID for the lecture: "))
        lecturer_id = int(input("Enter lecturer ID for the lecture: "))
        try:
            self.cursor.execute('INSERT INTO lecture_codes (code, subject_id, lecturer_id) VALUES (?, ?, ?)', (code, subject_id, lecturer_id))
            self.connection.commit()
            print(f"Lecture code {code} added successfully!")
        except sqlite3.IntegrityError:
            print(f"Lecture code {code} already exists.")

    def close(self):
        if self.connection:
            self.connection.close()

if __name__ == "__main__":
    db = AttendanceDatabase()

    db.authenticate_user()

    while True:
        print("\nMenu:")
        print("1. Add Student")
        print("2. Record Attendance")
        print("3. View Students")
        print("4. View Attendance")
        print("5. Add Subject")
        print("6. Add Lecturer")
        print("7. Add Lecture Code")
        print("8. Exit")
        
        choice = input("Enter your choice: ")
        if choice == '1':
            db.add_student()
        elif choice == '2':
            db.record_attendance()
        elif choice == '3':
            db.view_students()
        elif choice == '4':
            db.view_attendance()
        elif choice == '5':
            db.add_subject()
        elif choice == '6':
            db.add_lecturer()
        elif choice == '7':
            db.add_lecture_code()
        elif choice == '8':
            db.close()
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")
