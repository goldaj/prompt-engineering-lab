import json
import sys
from pathlib import Path
from collections import defaultdict

def evaluate(rows, cases, answers):
    groups = defaultdict(lambda: [0, 0])
    seen = set()
    for row in rows:
        key = (row["run_id"], row["model"], row["case_id"])
        if key in seen:
            raise ValueError("Duplicate run/model/case")
        seen.add(key)
        case = cases[row["case_id"]]
        if not isinstance(row["synthetic"], bool) or not isinstance(row["output"], str):
            raise ValueError("Invalid row")
        group = (row["model"], row["synthetic"], case["variant"])
        groups[group][1] += 1
        groups[group][0] += row["output"].strip() == answers[case["task_id"]]
    return dict(groups)

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    cases = {c["id"]: c for c in json.loads((root / "corpus/PE02.prompts.json").read_text())}
    answers = json.loads((root / "corpus/PE02.answers.json").read_text())
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
    for group, (correct, total) in sorted(evaluate(rows, cases, answers).items()):
        print(group, correct, "/", total)
