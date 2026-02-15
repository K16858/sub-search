"""SubSearchエントリポイント"""
import sys
from dotenv import load_dotenv
load_dotenv()

from subsearch.core.agent import build_graph


def main() -> None:
    target = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "調べたいこと"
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
        for _node, update in chunk.items():
            state = {**state, **update}
    final = state
    print("--- gathered_facts ---")
    for i, f in enumerate(final.get("gathered_facts") or [], 1):
        print(f"{i}. {f}")
    print("--- search_history ---")
    print(final.get("search_history") or [])


if __name__ == "__main__":
    main()
