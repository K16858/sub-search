"""LLM"""
import os

from langchain_ollama import ChatOllama


def get_llm(
    *,
    base_url: str | None = None,
    model: str | None = None,
    timeout: float | None = None,
) -> ChatOllama:
    base_url = base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    base_url = base_url.rstrip("/").removesuffix("/v1")
    if not base_url.startswith("http"):
        base_url = f"http://{base_url}"
    model = model or os.environ.get("OLLAMA_MODEL", "qwen3:4b")
    kwargs = {"model": model, "base_url": f"{base_url}/api"}
    if timeout is not None:
        kwargs["request_timeout"] = timeout
    return ChatOllama(**kwargs)
