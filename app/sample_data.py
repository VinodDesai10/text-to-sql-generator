UNIVERSITY_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    year INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS instructors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    department TEXT NOT NULL,
    instructor_id INTEGER NOT NULL,
    credits INTEGER NOT NULL,
    FOREIGN KEY (instructor_id) REFERENCES instructors(id)
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    semester TEXT NOT NULL,
    marks INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);
"""


SEED_DATA_SQL = [
    """
    INSERT OR IGNORE INTO students (id, name, department, year) VALUES
    (1, 'Aarav Shah', 'Computer Science', 2),
    (2, 'Diya Patel', 'Electronics', 3),
    (3, 'Ishaan Rao', 'Computer Science', 1),
    (4, 'Meera Nair', 'Mechanical', 4),
    (5, 'Riya Sen', 'Computer Science', 3);
    """,
    """
    INSERT OR IGNORE INTO instructors (id, name, department) VALUES
    (1, 'Dr. Mehta', 'Computer Science'),
    (2, 'Dr. Iyer', 'Electronics'),
    (3, 'Dr. Kapoor', 'Mechanical');
    """,
    """
    INSERT OR IGNORE INTO courses (id, title, department, instructor_id, credits) VALUES
    (1, 'Database Systems', 'Computer Science', 1, 4),
    (2, 'Machine Learning', 'Computer Science', 1, 4),
    (3, 'Digital Circuits', 'Electronics', 2, 3),
    (4, 'Thermodynamics', 'Mechanical', 3, 3);
    """,
    """
    INSERT OR IGNORE INTO enrollments (id, student_id, course_id, semester, marks) VALUES
    (1, 1, 1, 'Spring 2026', 91),
    (2, 1, 2, 'Spring 2026', 88),
    (3, 2, 3, 'Spring 2026', 84),
    (4, 3, 1, 'Spring 2026', 79),
    (5, 4, 4, 'Spring 2026', 86),
    (6, 5, 1, 'Spring 2026', 95),
    (7, 5, 2, 'Spring 2026', 90);
    """,
]
