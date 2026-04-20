# RAG-Enhanced Text-to-SQL Query Generator Using a Local Large Language Model

## Abstract

This project presents a Text-to-SQL Query Generator that converts natural language questions into SQL queries using a Large Language Model (LLM). The system is designed to help users interact with databases without writing SQL manually. To improve accuracy and reduce hallucinations, the project integrates Retrieval-Augmented Generation (RAG) over database schema metadata, including table descriptions, columns, and foreign key relations. The generated SQL is validated through a safety layer to ensure that only read-only queries are executed. The implementation uses a local SQLite database and a locally hosted LLM accessed through an OpenAI-compatible API endpoint. This makes the system low-cost, privacy-friendly, and suitable for academic demonstration. The project demonstrates a practical natural language interface for databases and provides a foundation for future comparative evaluation across different LLMs and retrieval strategies.

## 1. Introduction

Databases store large amounts of structured information, but accessing that information usually requires knowledge of SQL. Many users, however, know what information they need without knowing how to express it as a query. This gap motivates the development of natural language interfaces to databases.

Recent advances in Large Language Models have made it possible to translate user questions into executable SQL queries. However, pure prompting approaches often suffer from hallucination, especially when the model is uncertain about the schema. To address this issue, this project combines an LLM with Retrieval-Augmented Generation. Instead of asking the model to generate SQL from the question alone, the system first retrieves relevant database context and includes it in the prompt.

The final system accepts a natural language question, retrieves relevant schema context, generates SQL using an LLM, validates that the query is safe, executes it on the database, and returns the result through a simple web interface.

## 2. Problem Statement

The main objective of the project is to design and implement a system that converts natural language questions into SQL queries for a relational database.

The problem can be stated as follows:

Users should be able to retrieve information from a database by asking questions in plain English, without needing prior knowledge of SQL syntax, table names, or join logic.

## 3. Objectives

The objectives of the project are:

- To build a natural language to SQL query generation system.
- To use an LLM for SQL synthesis.
- To use RAG to provide schema-aware context to the LLM.
- To create a local demonstration database with realistic sample data.
- To validate generated SQL and block unsafe statements.
- To provide a simple user interface for testing and demonstration.
- To support a local model deployment for low-cost and privacy-friendly use.

## 4. Scope of the Project

The current implementation focuses on a university database domain. The system supports read-only SQL generation over a local SQLite database. It is designed primarily for demonstration, experimentation, and academic reporting.

The project currently supports:

- Natural language questions in English
- SQL generation for SQLite
- Schema-aware retrieval over table metadata
- Local or API-hosted LLMs through a compatible interface
- Read-only query execution

The project does not currently support:

- Insert, update, or delete operations
- Multi-database federation
- Fine-tuned database-specific models
- Advanced query repair after execution failure
- Embeddings-based semantic retrieval

## 5. Proposed Methodology

The proposed methodology follows a multi-stage pipeline:

1. A user submits a natural language question.
2. The system reads the schema of the connected database.
3. The RAG module builds or retrieves context chunks for the relevant tables.
4. The retriever ranks the most relevant chunks based on the user question.
5. The prompt builder combines instructions, retrieved context, schema snapshot, and examples.
6. The LLM generates an SQL query.
7. The SQL safety module validates that the query is read-only.
8. The validated query is executed on the SQLite database.
9. The results are shown in the web interface.

This design improves reliability by ensuring that the LLM sees the actual database structure before generating SQL.

## 6. System Architecture

The architecture consists of the following main modules:

### 6.1 Frontend

The frontend is a lightweight web interface built using HTML, CSS, and JavaScript. It allows the user to:

- enter a natural language question
- view the retrieved RAG context
- inspect the generated SQL query
- view the query results

### 6.2 Backend API

The backend is implemented using FastAPI. It exposes endpoints for:

- loading the main page
- checking system health
- generating and executing SQL from a user question

### 6.3 Database Module

The project uses a local SQLite database named `university.db`. The database is automatically created and populated with sample records. The schema contains the following tables:

- `students`
- `instructors`
- `courses`
- `enrollments`

### 6.4 RAG Module

The RAG module is responsible for retrieval of database-aware context. It:

- reads table names from the schema
- extracts columns for each table
- extracts foreign key relations
- adds short human-readable descriptions for each table
- creates table-level context chunks
- ranks chunks according to overlap with the user question

The highest-ranked chunks are then injected into the prompt for the LLM.

### 6.5 Prompt Engineering Module

The prompt builder includes:

- a system instruction defining the task
- retrieved schema context from the RAG module
- the complete schema snapshot
- few-shot examples of natural language questions and corresponding SQL
- the current user question

This helps the model stay grounded in the available schema.

### 6.6 LLM Module

The project uses a local model server with an OpenAI-compatible API format. In the current setup, the model used is:

- `qwen/qwen3-1.7b`

The server endpoint is configured as:

- `http://10.219.112.139:1234/v1`

This local deployment avoids cloud dependency and supports private inference.

### 6.7 SQL Safety Module

The SQL safety module ensures that only safe read-only queries are executed. It:

- strips formatting such as code fences
- allows only queries beginning with `SELECT` or `WITH`
- blocks forbidden keywords such as `INSERT`, `UPDATE`, `DELETE`, `DROP`, and `ALTER`
- prevents execution of multiple SQL statements

## 7. Technology Stack

The project uses the following technologies:

- Python
- FastAPI
- SQLite
- HTML, CSS, JavaScript
- Requests library
- Local LLM server with OpenAI-compatible API
- Qwen3 1.7B model

## 8. Database Design

The demo database is designed around a university use case.

### 8.1 Students Table

Stores student information:

- `id`
- `name`
- `department`
- `year`

### 8.2 Instructors Table

Stores instructor information:

- `id`
- `name`
- `department`

### 8.3 Courses Table

Stores course information:

- `id`
- `title`
- `department`
- `instructor_id`
- `credits`

### 8.4 Enrollments Table

Stores student registrations and marks:

- `id`
- `student_id`
- `course_id`
- `semester`
- `marks`

This design supports common join operations required for Text-to-SQL tasks.

## 9. Implementation Details

Important project files include:

- [app/main.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/main.py:1) for the main FastAPI application
- [app/rag.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/rag.py:1) for retrieval logic
- [app/llm.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/llm.py:1) for local LLM API communication
- [app/prompts.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/prompts.py:1) for prompt construction
- [app/sql_safety.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/sql_safety.py:1) for SQL validation
- [app/sample_data.py](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/app/sample_data.py:1) for schema and seed data
- [static/index.html](/Users/vinoddesai/iCloud%20Drive%20%28Archive%29/Desktop/TEXT%20to%20SQL/static/index.html:1) for the user interface

## 10. Working of the System

Consider the user query:

`Show the names of students enrolled in Database Systems`

The system performs the following steps:

1. The user enters the question through the UI.
2. The backend receives the question.
3. The schema is read from the database.
4. The RAG module retrieves relevant context related to `students`, `courses`, and `enrollments`.
5. The prompt is built using instructions, retrieved context, schema, and examples.
6. The LLM generates an SQL query.
7. The safety module validates the query.
8. The SQL query is executed against SQLite.
9. The results are displayed in the browser.

An example generated SQL query is:

```sql
SELECT s.name
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c ON c.id = e.course_id
WHERE c.title = 'Database Systems'
```

## 11. Results and Observations

The system successfully demonstrates end-to-end natural language to SQL generation over the demo database. It shows how RAG can improve grounding by providing the model with context derived from the actual database structure.

Observed strengths:

- easy-to-use interface
- end-to-end working pipeline
- reduced hallucination compared to question-only prompting
- safe execution through query validation
- low deployment cost using a local model

Observed limitations:

- smaller local models may struggle with complex joins or aggregations
- retrieval is lexical and may miss semantically related terms
- generated SQL quality depends on model capability
- only SQLite is currently supported in the demo

## 12. Advantages of the Project

- Makes databases accessible to non-SQL users
- Demonstrates practical use of LLMs in database applications
- Uses RAG to improve context awareness
- Supports local deployment and private inference
- Safe by design due to read-only query filtering
- Easy to extend for future research

## 13. Limitations

- Accuracy may decrease on ambiguous or highly complex questions
- Current retriever uses keyword overlap instead of embeddings
- The system uses a small local model, which may limit reasoning depth
- The database schema is small and domain-specific
- Error correction after failed SQL execution is not yet implemented

## 14. Future Enhancements

Possible future improvements include:

- use embeddings-based retrieval for more semantic RAG
- compare multiple LLMs on the same benchmark
- add automatic SQL correction after execution errors
- support PostgreSQL and MySQL
- increase dataset size and complexity
- use a larger local model for better SQL generation
- add accuracy metrics such as exact match and execution match

## 15. Applications

This type of system can be applied in:

- educational institutions
- business intelligence dashboards
- hospital information systems
- e-commerce analytics
- human resources databases
- customer support analytics

## 16. Conclusion

This project demonstrates a practical RAG-enhanced Text-to-SQL system using a local Large Language Model. By combining schema retrieval, prompt engineering, SQL validation, and local inference, the system provides a complete natural language interface for querying structured data. The project is useful as an academic implementation of applied LLMs and also serves as a strong base for future research, comparative evaluation, and production-oriented improvements.

## 17. References

1. FastAPI Documentation
2. SQLite Documentation
3. Research literature on Text-to-SQL systems
4. Research literature on Retrieval-Augmented Generation
5. Documentation for Qwen models and OpenAI-compatible inference servers

## 18. Appendix: How to Run the Project

Run the following commands from the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 create_demo_db.py
python3 run_app.py
```

Current `.env` configuration:

```env
LLM_BACKEND=openai
LLM_MODEL=qwen/qwen3-1.7b
LLM_API_KEY=
LLM_BASE_URL=http://10.219.112.139:1234/v1
DATABASE_PATH=data/university.db
```
