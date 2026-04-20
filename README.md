# Text-to-SQL Query Generator Using LLMs

This project converts natural language questions into SQL queries using a Large Language Model (LLM). It uses retrieval-augmented generation (RAG) over database metadata, schema-aware prompt engineering, SQL safety validation, and a sample university database so the system can be demonstrated end-to-end.

## Problem Statement

Users often know what information they need, but they do not know SQL. This project accepts a natural language question such as:

`Show the names of students enrolled in Database Systems`

and generates an executable SQL query such as:

```sql
SELECT s.name
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c ON c.id = e.course_id
WHERE c.title = 'Database Systems';
```

## Features

- Natural language to SQL generation using an LLM
- Automatic database schema extraction
- RAG over table descriptions, columns, and foreign keys
- Prompt engineering with retrieved schema context and examples
- SQL safety guardrails to allow only read-only queries
- Query execution on a demo SQLite database
- Simple web UI for testing
- Modular architecture that supports OpenAI-compatible APIs and Ollama

## Architecture

1. User enters a question in the UI.
2. Backend reads the database schema dynamically.
3. RAG module creates table-level context chunks from schema and metadata.
4. Retriever selects the most relevant chunks for the question.
5. Prompt builder combines instructions, retrieved context, full schema, and examples.
6. LLM generates SQL.
7. SQL validator checks that the query is safe.
8. Approved SQL is executed on SQLite.
9. Results are returned to the UI.

## Project Structure

```text
app/
  config.py
  db.py
  llm.py
  main.py
  rag.py
  prompts.py
  schema.py
  sql_safety.py
  sample_data.py
  models.py
static/
  index.html
data/
  university.db
requirements.txt
README.md
```

## Setup

1. Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env`:

```bash
nano .env
```

Use this for your current local model server:

```env
LLM_BACKEND=openai
LLM_MODEL=qwen/qwen3-1.7b
LLM_API_KEY=
LLM_BASE_URL=http://10.219.112.139:1234/v1
DATABASE_PATH=data/university.db
```

4. Start the app:

```bash
uvicorn app.main:app --reload
```

5. Open:

`http://127.0.0.1:8000`

## Run Without Saving API Key In .env

You can launch the app with terminal prompts for non-secret settings:

```bash
python3 run_app.py
```

This launcher prompts for backend, model, base URL, and database path only when they are missing from the environment. The API key must come from `.env` or environment variables.

## Supported LLM Backends

### Local OpenAI-compatible server

- `LLM_BACKEND=openai`
- `LLM_BASE_URL=http://10.219.112.139:1234/v1`
- `LLM_MODEL=qwen/qwen3-1.7b`
- `LLM_API_KEY=` can be left empty if the server does not require authentication

This matches the current local setup using the Qwen 3 1.7B model.

### xAI Grok

- `LLM_BACKEND=xai`
- `LLM_BASE_URL=https://api.x.ai/v1`
- `LLM_API_KEY=...` or `XAI_API_KEY=...`
- `LLM_MODEL=grok-4.20-reasoning`

This project now defaults to Grok via xAI's API. Based on xAI's documentation pages published in February-April 2026, the global base URL is `https://api.x.ai/v1`, and the legacy chat completions endpoint remains available at `/chat/completions`.

### OpenAI-compatible endpoint

- `LLM_BACKEND=openai`
- `LLM_BASE_URL=https://api.openai.com/v1`
- `LLM_API_KEY=...`
- `LLM_MODEL=gpt-4o-mini`

This also works with other OpenAI-compatible providers by changing `LLM_BASE_URL`.

## Sample Questions

- List all students in the Computer Science department.
- Show all courses taught by Dr. Mehta.
- Find students who scored more than 85 in any course.
- Count how many students are enrolled in each course.
- Show the average marks for each department.

## Research Extensions

This project can be extended into a comparative or publishable study:

- Compare multiple LLMs on the same schema and question set.
- Measure exact-match SQL accuracy and execution accuracy.
- Compare zero-shot, few-shot, and chain-of-thought style prompts.
- Compare plain prompting vs RAG-based prompting.
- Compare Grok with a local model such as Llama or Qwen on the same schema and benchmark set.
- Replace lexical retrieval with embeddings-based retrieval.
- Fine-tune or distill a smaller model for a domain-specific database.
- Add self-correction where the LLM revises SQL after execution errors.

## Evaluation Ideas

- Exact SQL match
- Execution result match
- Syntax correctness
- Latency
- Token cost
- Robustness to ambiguous questions

## Important Limitation

LLMs can hallucinate tables or columns. This project reduces that risk by retrieving relevant database context, injecting the true schema into the prompt, and blocking unsafe SQL, but model errors are still possible.

## Suggested Title Variants

- RAG-Enhanced Text-to-SQL Generation Using Large Language Models
- Natural Language Interface for Databases Using Prompt-Engineered LLMs
- Comparative Study of LLMs for Text-to-SQL Query Generation

## Future Work

- Support PostgreSQL and MySQL
- Add user authentication
- Store query history
- Add visualization of results
- Build benchmark datasets for local evaluation
