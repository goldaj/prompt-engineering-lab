# Offline scoring with Agent Toolkit

The standalone evaluator remains the default. The optional command runs a second implementation locally against the same PE02 or PE03 files. It requires Python 3.11+, Git and a trusted local clone of the private toolkit containing the pinned objects. The standalone command still supports Python 3.10+ and needs only the standard library.

| Item | Value |
|---|---|
| Consumer baseline | `main` at `b200b1a994ec183aea024cd6df666e7045a67377` |
| Capability | `paired-exact-match-evaluation`, available locally to authorized users |
| Toolkit | 0.11.1 at `523e0e49f1f8b31658f267d4bbf9733318e4a02c` |
| Pin verified | 2026-12-23 |
| Scope | Offline scoring of stored outputs. No prompt execution or experiments. |
| Local ownership | Protocol selection, prompts, answer keys, records and historical scorer stay in this project. |

## Run from the repository root

```sh
python tools/evaluate.py runs/example.synthetic.jsonl
python tools/evaluate_toolkit.py runs/example.synthetic.jsonl --toolkit /path/to/agent-toolkit
```

Both commands default to PE02. For PE03, supply matching JSONL records and add `--protocol PE03`. The adapter reads the catalog and its single entry point from the pinned Git commit in memory. It never follows the checked-out branch, fetches a revision or installs code. It reads the local files directly and writes JSON to standard output. Missing access, missing objects or invalid input produce an explicit error. Use the first command independently when the toolkit is unavailable.

Each protocol must define the same variants for every task. A run can still lack responses. Scores use only complete tasks in each run, model and synthetic group. No complete tasks means null proportions. The optional scorer checks malformed inputs more strictly, including duplicate JSON keys, inconsistent grids and invalid IDs. Error messages and failure codes can differ from the original.

## Reproduce the comparison

Run `python -B -m unittest discover -s tests -v`. For the full comparison set `AGENT_TOOLKIT_DIR` to the authorized local clone in the current shell first, for example `$env:AGENT_TOOLKIT_DIR = 'D:\path\to\agent-toolkit'` in PowerShell. This variable enables the tests only. No private CI token is required.

On 2026-12-23 with Windows, Python 3.11.1 and Git 2.33.0, both original tests passed before integration. The public suite passed four tests and explicitly skipped three private comparisons. With the clone, all seven tests passed.

- Equality criterion was the entire parsed report with no numeric tolerance. All nine comparisons matched. These covered the stored PE02 example and four synthetic fixtures per protocol (full, partial, empty and multiple groups). PE02 has six tasks and two variants, PE03 has 24 tasks and three variants.
- A separate code review reproduced byte-identical output on the stored PE02 example, with one complete task and five missing. Both commands rejected duplicate records, unknown cases, a nonboolean synthetic flag and malformed JSON.
- These checks measure scorer compatibility only. No independent model evaluation, statistical inference or empirical performance claim follows. There was no existing CI workflow in this project.

## Maintenance and rollback

Review future generic changes upstream before changing the pinned revision in a separate PR. The toolkit's grid and parity fixes predate this adapter. No generic code is contributed by this change. Keep private source, local paths and run data out of public patches.

For immediate rollback use `tools/evaluate.py` with the same input. To undo the integration, revert the adapter PR against the baseline above. No stored records, answer keys, protocols or original tests were changed.
