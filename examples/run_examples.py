import sys
from pathlib import Path

# Keep rupee symbols and other Unicode text printable on Windows consoles.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / "grounded_checker"))

from checker import check_answer

reference_path = Path(__file__).parent / "policy.txt"
reference = reference_path.read_text(encoding="utf-8")

examples = [
    {
        "name": "Supported claim",
        "answer": "Orders above ₹500 qualify for free delivery."
    },
    {
        "name": "Unsupported claim",
        "answer": "Every customer receives a free gift."
    },
    {
        "name": "Partially supported claim",
        "answer": "Customers can return all items within 14 days."
    }
]

for example in examples:
    print(f"\n{example['name']}")
    print("-" * 40)
    
    results = check_answer(reference, example["answer"])
    
    for result in results:
        print(f"Claim: {result['claim']}")
        print(f"Verdict: {result['verdict'].upper()}")
        print(f"Explanation: {result['explanation']}")
