from sqlalchemy import text
from .db import engine

def init_db():
    ddl = """
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        grade TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS courses(
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS enrollments(
        id INTEGER PRIMARY KEY,
        student_id INTEGER NOT NULL,
        course_id INTEGER NOT NULL,
        enrolled_at TEXT NOT NULL,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(course_id) REFERENCES courses(id)
    );
    """
    with engine.begin() as conn:
        for stmt in ddl.strip().split(";"):
            s = stmt.strip()
            if s:
                conn.execute(text(s))

def seed_data():
    # Only seed if empty
    with engine.begin() as conn:
        s_count = conn.execute(text("SELECT COUNT(*) as c FROM students")).mappings().one()["c"]
        if s_count > 0:
            return

        students = [
            (1, "Aarav", "A", "2024-01-10"),
            (2, "Diya", "B", "2024-02-11"),
            (3, "Kabir", "A", "2024-03-21"),
            (4, "Isha", "C", "2023-11-05"),
            (5, "Vivaan", "B", "2024-04-09"),
            (6, "Meera", "A", "2023-12-25"),
            (7, "Arjun", "B", "2024-06-01"),
            (8, "Sana", "A", "2024-07-19"),
            (9, "Rohan", "C", "2024-08-02"),
            (10, "Anaya", "B", "2024-09-14"),
        ]
        conn.execute(
            text("INSERT INTO students(id, name, grade, created_at) VALUES (:id,:name,:grade,:created_at)"),
            [{"id": i, "name": n, "grade": g, "created_at": c} for (i, n, g, c) in students],
        )

        courses = [
            (1, "Python Basics", "Programming"),
            (2, "Advanced Python", "Programming"),
            (3, "Data Science 101", "Data"),
            (4, "Machine Learning", "AI"),
            (5, "SQL for Beginners", "Data"),
        ]
        conn.execute(
            text("INSERT INTO courses(id, name, category) VALUES (:id,:name,:category)"),
            [{"id": i, "name": n, "category": c} for (i, n, c) in courses],
        )

        enrollments = [
            (1, 1, 1, "2024-01-15"),
            (2, 2, 1, "2024-02-20"),
            (3, 3, 2, "2024-03-25"),
            (4, 4, 5, "2023-11-15"),
            (5, 5, 3, "2024-04-10"),
            (6, 6, 4, "2023-12-30"),
            (7, 7, 1, "2024-06-05"),
            (8, 8, 4, "2024-07-21"),
            (9, 9, 5, "2024-08-10"),
            (10, 10, 2, "2024-09-20"),
            (11, 1, 5, "2024-02-01"),
            (12, 2, 3, "2024-03-01"),
            (13, 3, 4, "2024-04-01"),
            (14, 5, 1, "2024-05-01"),
            (15, 7, 2, "2024-06-15"),
            (16, 8, 1, "2024-07-25"),
            (17, 9, 3, "2024-08-25"),
            (18, 10, 4, "2024-09-25"),
            (19, 6, 5, "2024-01-05"),
            (20, 4, 1, "2024-01-22"),
        ]
        conn.execute(
            text("INSERT INTO enrollments(id, student_id, course_id, enrolled_at) VALUES (:id,:student_id,:course_id,:enrolled_at)"),
            [{"id": i, "student_id": sid, "course_id": cid, "enrolled_at": ea} for (i, sid, cid, ea) in enrollments],
        )
