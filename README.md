# Prompt Engineering Lab
Public research on prompt design, using GOLD-R&D principles. No empirical model performance claimed yet.

[Protocol PE02](protocols/PE02.md) · [Research roadmap](docs/ROADMAP.md) · [Contribution guide](CONTRIBUTING.md)

Run the offline evaluator with `python tools/evaluate.py runs/example.synthetic.jsonl`. Synthetic fixtures are not model outputs. Python 3.10+, standard library only.

[Optional offline comparison](PROJECT_TOOLKIT.md) with a pinned local scorer for authorized contributors. Run the public tests with `python -B -m unittest discover -s tests -v`.
