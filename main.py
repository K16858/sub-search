"""SubSearch エントリポイント（CLI）"""
import json
import sys
from dotenv import load_dotenv
load_dotenv()

from subsearch import run


def main() -> None:
    target = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Transformerモデルの可視化方法を教えて"
    print(f"[Main] ターゲット: {target}")
    report_obj = run(target, verbose=True)
    if report_obj:
        print("--- report ---")
        print(report_obj.get("report", ""))
        print("--- final_report (JSON) ---")
        print(json.dumps(report_obj, ensure_ascii=False, indent=2))
    else:
        print("final_report が生成されませんでした")


if __name__ == "__main__":
    main()
