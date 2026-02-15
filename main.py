"""SubSearchエントリポイント"""
import json
import sys
from dotenv import load_dotenv
load_dotenv()

from subsearch.core.agent import build_graph


def main() -> None:
    target = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Transformerモデルの可視化方法を教えて"
    print(f"[Main] ターゲット: {target}")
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
    final = state
    report_obj = final.get("final_report")
    if report_obj:
        print("--- report ---")
        print(report_obj.get("report", ""))
        print("--- final_report (JSON) ---")
        print(json.dumps(report_obj, ensure_ascii=False, indent=2))
    else:
        print("--- gathered_facts ---")
        for i, f in enumerate(final.get("gathered_facts") or [], 1):
            print(f"{i}. {f}")
        print("--- search_history ---")
        print(final.get("search_history") or [])


if __name__ == "__main__":
    main()
