import argparse
import json
from pathlib import Path
from collections import defaultdict

def evaluate(rows, cases, answers):
    groups = defaultdict(dict)
    for row in rows:
        case = cases[row["case_id"]]
        if type(row["synthetic"]) is not bool or not isinstance(row["output"], str):
            raise ValueError("Invalid row")
        group = (row["run_id"], row["model"], row["synthetic"])
        key = (case["task_id"], case["variant"])
        if key in groups[group]:
            raise ValueError("Duplicate case")
        groups[group][key] = row["output"].strip() == answers[case["task_id"]]
    variants = sorted({c["variant"] for c in cases.values()})
    tasks = sorted({c["task_id"] for c in cases.values()})
    results = []
    for group, scores in sorted(groups.items()):
        complete = [t for t in tasks if all((t,v) in scores for v in variants)]
        n = len(complete)
        accuracy = {v: sum(scores[t,v] for t in complete)/n if n else None for v in variants}
        pairs = {}
        for i,a in enumerate(variants):
            for b in variants[i+1:]:
                pairs[a+" vs "+b] = {"a_only":sum(scores[t,a] and not scores[t,b] for t in complete),"b_only":sum(scores[t,b] and not scores[t,a] for t in complete)}
        results.append(dict(run_id=group[0],model=group[1],synthetic=group[2],complete=n,missing=len(tasks)-n,accuracy=accuracy,spread=max(accuracy.values())-min(accuracy.values()) if n else None,discordance=sum(len({scores[t,v] for v in variants})>1 for t in complete)/n if n else None,all_correct=sum(all(scores[t,v] for v in variants) for t in complete)/n if n else None,pairs=pairs))
    return results

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("run")
    p.add_argument("--protocol",choices=["PE02","PE03"],default="PE02")
    args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    cases={c["id"]:c for c in json.loads((root/"corpus"/(args.protocol+".prompts.json")).read_text())}
    answers=json.loads((root/"corpus"/(args.protocol+".answers.json")).read_text())
    rows=[json.loads(line) for line in Path(args.run).read_text().splitlines() if line.strip()]
    print(json.dumps(evaluate(rows,cases,answers),indent=2))
