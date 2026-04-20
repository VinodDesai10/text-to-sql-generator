import os

import uvicorn


def prompt_if_missing(env_name: str, prompt_text: str) -> None:
    if os.getenv(env_name):
        return

    value = input(prompt_text).strip()

    if value:
        os.environ[env_name] = value


def main() -> None:
    prompt_if_missing("LLM_BACKEND", "Enter backend [openai]: ")
    if not os.getenv("LLM_BACKEND"):
        os.environ["LLM_BACKEND"] = "openai"

    backend = os.getenv("LLM_BACKEND", "openai").lower().strip()

    if backend in {"xai", "grok"}:
        prompt_if_missing("LLM_MODEL", "Enter model [grok-4.20-reasoning]: ")
        if not os.getenv("LLM_MODEL"):
            os.environ["LLM_MODEL"] = "grok-4.20-reasoning"

        prompt_if_missing("LLM_BASE_URL", "Enter base URL [https://api.x.ai/v1]: ")
        if not os.getenv("LLM_BASE_URL"):
            os.environ["LLM_BASE_URL"] = "https://api.x.ai/v1"

    if backend == "openai":
        prompt_if_missing("LLM_MODEL", "Enter model [qwen/qwen3-1.7b]: ")
        if not os.getenv("LLM_MODEL"):
            os.environ["LLM_MODEL"] = "qwen/qwen3-1.7b"

        prompt_if_missing("LLM_BASE_URL", "Enter base URL [http://10.219.112.139:1234/v1]: ")
        if not os.getenv("LLM_BASE_URL"):
            os.environ["LLM_BASE_URL"] = "http://10.219.112.139:1234/v1"

    prompt_if_missing("DATABASE_PATH", "Enter database path [data/university.db]: ")
    if not os.getenv("DATABASE_PATH"):
        os.environ["DATABASE_PATH"] = "data/university.db"

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
