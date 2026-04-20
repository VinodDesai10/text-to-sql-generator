from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.db import database_exists, initialize_database, run_query
from app.llm import LLMError, generate_sql
from app.models import GenerateRequest, GenerateResponse
from app.prompts import SYSTEM_PROMPT, build_user_prompt
from app.rag import retrieve_relevant_context
from app.schema import extract_schema_snapshot
from app.sql_safety import clean_sql, validate_read_only_sql


app = FastAPI(title="Text-to-SQL Query Generator", version="1.0.0")
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup_event() -> None:
    if not database_exists():
        initialize_database()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest) -> GenerateResponse:
    try:
        schema_snapshot = extract_schema_snapshot()
        retrieved_context = retrieve_relevant_context(request.question)
        prompt = build_user_prompt(
            request.question,
            schema_snapshot,
            retrieved_context,
        )
        raw_sql = generate_sql(SYSTEM_PROMPT, prompt)
        sql = clean_sql(raw_sql)
        validate_read_only_sql(sql)
        rows = run_query(sql)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return GenerateResponse(
        question=request.question,
        generated_sql=sql,
        rows=rows,
        row_count=len(rows),
        schema_snapshot=schema_snapshot,
        retrieved_context=retrieved_context,
    )
