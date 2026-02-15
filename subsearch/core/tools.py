"""SearXNG検索ラッパー"""
import os

import requests


def _searxng_auth() -> tuple[tuple[str, str] | None, dict]:
    token = os.environ.get("SEARXNG_TOKEN", "")
    user = os.environ.get("SEARXNG_USER", "")
    password = os.environ.get("SEARXNG_PASSWORD", "")
    if token:
        return None, {"Authorization": f"Bearer {token}"}
    if user and password:
        return (user, password), {}
    return None, {}


def search_searxng(query: str, timeout: int = 10) -> list[dict]:
    base = os.environ.get("SEARXNG_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
    url = f"{base}/search"
    auth, headers = _searxng_auth()
    r = requests.get(
        url,
        params={"q": query, "format": "json"},
        auth=auth,
        headers=headers,
        timeout=timeout,
    )
    r.raise_for_status()
    raw = r.json().get("results") or []
    return [
        {"title": x.get("title", ""), "url": x.get("url", ""), "content": x.get("content", "")}
        for x in raw
    ]
