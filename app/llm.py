from __future__ import annotations

import requests

from app.config import settings


class LLMError(RuntimeError):
    pass


def generate_sql(system_prompt: str, user_prompt: str) -> str:
    backend = settings.llm_backend.lower().strip()
    if backend in {"openai", "xai", "grok"}:
        return _generate_openai_compatible(system_prompt, user_prompt)
    if backend == "ollama":
        return _generate_ollama(system_prompt, user_prompt)
    raise LLMError(f"Unsupported LLM_BACKEND: {settings.llm_backend}")


def _generate_openai_compatible(system_prompt: str, user_prompt: str) -> str:
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if settings.llm_api_key:
        headers["Authorization"] = f"Bearer {settings.llm_api_key}"
    payload = {
        "model": settings.llm_model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    if response.status_code >= 400:
        raise LLMError(f"LLM request failed: {response.status_code} {response.text}")

    data = response.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMError(f"Unexpected LLM response: {data}") from exc


def _generate_ollama(system_prompt: str, user_prompt: str) -> str:
    url = settings.llm_base_url.rstrip("/") + "/api/generate"
    payload = {
        "model": settings.llm_model,
        "prompt": f"{system_prompt}\n\n{user_prompt}",
        "stream": False,
        "options": {"temperature": 0},
    }

    response = requests.post(url, json=payload, timeout=120)
    if response.status_code >= 400:
        raise LLMError(f"Ollama request failed: {response.status_code} {response.text}")

    data = response.json()
    try:
        return data["response"].strip()
    except (KeyError, TypeError) as exc:
        raise LLMError(f"Unexpected Ollama response: {data}") from exc
