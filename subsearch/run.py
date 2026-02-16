"""API"""
from dotenv import load_dotenv

from .core.agent import build_graph


def run(target: str, *, verbose: bool = True) -> dict | None:
    """
    テーマを渡して SubSearch を実行し、final_report を返す

    Args:
        target: 調べたいテーマ
        verbose: True なら Planner/Researcher/Analyst/Reporterの進捗を出力

    Returns:
        final_reportの辞書（target, report, facts, search_queries, iterations）
        未生成時はNone
    """
    load_dotenv()
    graph = build_graph()
    initial: dict = {
        "target_info": target,
        "search_history": [],
        "gathered_facts": [],
        "iteration": 0,
        "continue_search": True,
    }
    state = dict(initial)
    for chunk in graph.stream(initial):
        for node, update in chunk.items():
            state = {**state, **update}
            if verbose:
                if node == "planner" and "next_query" in update:
                    q = update["next_query"]
                    print(f"[Planner] 検索クエリ: {q[:60] + '...' if len(q) > 60 else q}")
                elif node == "researcher":
                    n = len(update.get("last_search_results") or [])
                    print(f"[Researcher] 取得 {n} 件 (iteration {state.get('iteration', 0)})")
                elif node == "analyst":
                    n = len(state.get("gathered_facts") or [])
                    cont = update.get("continue_search", True)
                    print(f"[Analyst] 収集 {n} 件, 続行={cont}")
                elif node == "reporter":
                    print("[Reporter] final_report を生成しました")
    return state.get("final_report")
