"""LangGraph用State定義"""
from typing import TypedDict


class SubSearchState(TypedDict, total=False):
    target_info: str
    search_history: list[str]
    gathered_facts: list[str]
    final_report: dict | None
    last_search_results: list[dict]
    next_query: str
    continue_search: bool
    iteration: int
