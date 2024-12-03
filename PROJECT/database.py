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
        print("5. Exit")
        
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
            db.close()
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")
