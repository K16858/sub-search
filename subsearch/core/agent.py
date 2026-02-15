"""LangGraph: Planner → Researcher → Analyst ループ"""
import os
from typing import Literal

from langgraph.graph import END, START, StateGraph

from .state import SubSearchState
from .llm_factory import get_llm
from .tools import search_searxng


def _max_iterations() -> int:
    return int(os.environ.get("SUBSEARCH_MAX_ITERATIONS", "5"))


def _planner(state: SubSearchState) -> dict:
    llm = get_llm()
    info = state.get("target_info") or ""
    facts = state.get("gathered_facts") or []
    history = state.get("search_history") or []
    prompt = (
        f"調べたいテーマ: {info}\n"
        f"すでに集めた事実（{len(facts)}件）: {facts[-5:] if len(facts) > 5 else facts}\n"
        f"すでに実行した検索: {history}\n"
        "次に検索すべきクエリを1つだけ、他に何も書かずに出力せよ。"
    )
    msg = llm.invoke(prompt)
    query = (msg.content or "").strip() or "general search"
    return {"next_query": query}


def _researcher(state: SubSearchState) -> dict:
    query = state.get("next_query") or "general search"
    history = list(state.get("search_history") or [])
    history.append(query)
    results = search_searxng(query)
    iteration = (state.get("iteration") or 0) + 1
    return {"search_history": history, "last_search_results": results, "iteration": iteration}


def _analyst(state: SubSearchState) -> dict:
    llm = get_llm()
    results = state.get("last_search_results") or []
    facts = list(state.get("gathered_facts") or [])
    text = "\n".join(
        f"- {r.get('title', '')}: {r.get('content', '')}" for r in results[:10]
    )
    prompt = (
        f"以下の検索結果から、調べているテーマに関わる事実を箇条書きで抽出せよ。重複は除く。\n\n{text}\n\n"
        "抽出した事実だけを1行1件で出力せよ。"
    )
    msg = llm.invoke(prompt)
    new_facts = [line.strip() for line in (msg.content or "").splitlines() if line.strip()]
    facts.extend(new_facts)
    check_prompt = (
        f"これまでに集めた事実は{len(facts)}件。"
        "これで十分か？ 十分なら「Sufficient」、まだ足りないなら「Continue」とだけ答えよ。"
    )
    check_msg = llm.invoke(check_prompt)
    cont = "Sufficient" not in (check_msg.content or "")
    return {"gathered_facts": facts, "continue_search": cont}


def _reporter(state: SubSearchState) -> dict:
    llm = get_llm()
    target = state.get("target_info") or ""
    facts = state.get("gathered_facts") or []
    queries = state.get("search_history") or []
    iteration = state.get("iteration") or 0
    facts_text = "\n".join(f"- {f}" for f in facts[:50])
    prompt = (
        f"以下の事実をもとに、質問『{target}』への回答を簡潔な文章で書け。"
        f"事実に基づくのみとし、推測は書くな。\n\n{facts_text}\n\n回答:"
    )
    msg = llm.invoke(prompt)
    report = (msg.content or "").strip()
    return {
        "final_report": {
            "target": target,
            "report": report,
            "facts": facts,
            "search_queries": queries,
            "iterations": iteration,
        }
    }


def _route_after_analyst(state: SubSearchState) -> Literal["planner", "reporter"]:
    max_it = _max_iterations()
    if not state.get("continue_search", True):
        return "reporter"
    if (state.get("iteration") or 0) >= max_it:
        return "reporter"
    return "planner"


def build_graph():
    graph = StateGraph(SubSearchState)
    graph.add_node("planner", _planner)
    graph.add_node("researcher", _researcher)
    graph.add_node("analyst", _analyst)
    graph.add_node("reporter", _reporter)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_conditional_edges("analyst", _route_after_analyst, {"planner": "planner", "reporter": "reporter"})
    graph.add_edge("reporter", END)
    return graph.compile()
