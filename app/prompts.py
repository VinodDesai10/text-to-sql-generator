SYSTEM_PROMPT = """
You are an expert text-to-SQL assistant.
Your task is to convert a user's natural language question into a valid SQLite SQL query.

Rules:
1. Return only SQL. Do not include markdown, explanations, comments, or code fences.
2. Use only tables and columns present in the provided schema and retrieved context.
3. Generate a single read-only query.
4. Prefer explicit JOIN clauses when multiple tables are needed.
5. If the question is ambiguous, choose the most reasonable interpretation based on the schema.
"""


def build_user_prompt(question: str, schema_snapshot: str, retrieved_context: str) -> str:
    examples = """
Example 1
Question: List all students in the Computer Science department.
SQL: SELECT name FROM students WHERE department = 'Computer Science';

Example 2
Question: Show the names of students enrolled in Database Systems.
SQL: SELECT s.name
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c ON c.id = e.course_id
WHERE c.title = 'Database Systems';

Example 3
Question: Count how many students are enrolled in each course.
SQL: SELECT c.title, COUNT(*) AS student_count
FROM courses c
JOIN enrollments e ON c.id = e.course_id
GROUP BY c.id, c.title;
""".strip()

    return f"""
Retrieved database context:
{retrieved_context}

Complete database schema:
{schema_snapshot}

{examples}

User question:
{question}

Return the SQL query only.
""".strip()
