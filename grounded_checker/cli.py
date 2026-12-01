import argparse
import json
import sys

from pathlib import Path
from checker import check_answer

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    
    parser = argparse.ArgumentParser(
        description="Check whether an AI answer is supported by a reference document."
    )
    
    parser.add_argument("--reference", required=True, help="Path to reference file")
    parser.add_argument("--answer", required=True, help="AI-generated answer")
    parser.add_argument("--json", action="store_true", help="Display JSON output")
    
    args = parser.parse_args()
    
    reference_path = Path(args.reference)
    
    if not reference_path.is_file():
        parser.error(f"Reference file not found: {reference_path}")
    
    reference = reference_path.read_text(encoding="utf-8")
    results = check_answer(reference, args.answer)
    
    if args.json:
        print(json.dumps(results, indent=4, ensure_ascii=False))
        return
    
    for result in results:
        print(f"\nClaim: {result['claim']}")
        print(f"Verdict: {result['verdict'].upper()}")
        print(f"Score: {result['score']}")
        print(f"Evidence: {result['matched_sentence']}")
        print(f"Explanation: {result['explanation']}")


if __name__ == "__main__":
    main()
