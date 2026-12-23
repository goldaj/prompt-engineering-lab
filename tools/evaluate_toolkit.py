"""Run the optional offline scorer against the lab's own PE02 or PE03 files."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

REVISION = "523e0e49f1f8b31658f267d4bbf9733318e4a02c"
CAPABILITY = "paired-exact-match-evaluation"
CORPUS = Path(__file__).resolve().parents[1] / "corpus"


def read_blob(toolkit, path):
    # Read committed bytes even when another branch is checked out. No remote fetch.
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(toolkit), "cat-file", "blob",
         f"{REVISION}:{path}"],
        env=dict(os.environ, GIT_ALLOW_PROTOCOL="", GIT_NO_LAZY_FETCH="1"),
        check=True, capture_output=True,
    ).stdout


def scorer(toolkit):
    catalog = json.loads(read_blob(toolkit, "catalog/capabilities.json"))
    entry, = (item for item in catalog["capabilities"] if item["id"] == CAPABILITY)
    if entry["status"] != "available":
        raise ValueError("unavailable capability")
    path, = entry["entrypoints"]
    return read_blob(toolkit, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Local JSONL records")
    parser.add_argument("--protocol", choices=["PE02", "PE03"], default="PE02")
    parser.add_argument("--toolkit", type=Path, required=True, help="Authorized local Git clone")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("The optional scorer requires Python 3.11+.")
    try:
        source = scorer(args.toolkit)
    except (OSError, subprocess.CalledProcessError, KeyError, TypeError, ValueError):
        parser.error(f"Cannot load {CAPABILITY} at {REVISION}. Check Git and the local clone. "
                     "The standalone tools/evaluate.py remains available.")

    # The pinned CLI is self-contained. Keep code in memory and inputs in this project.
    command = [
        sys.executable, "-I", "-B", "-", str(args.run.resolve()),
        "--cases", str(CORPUS / f"{args.protocol}.prompts.json"),
        "--answers", str(CORPUS / f"{args.protocol}.answers.json"),
    ]
    return subprocess.run(command, input=source).returncode


if __name__ == "__main__":
    raise SystemExit(main())
