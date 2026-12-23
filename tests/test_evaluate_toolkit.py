"""CLI contract tests. Set AGENT_TOOLKIT_DIR to include private, local parity checks."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "runs/example.synthetic.jsonl"
TOOLKIT = os.environ.get("AGENT_TOOLKIT_DIR")


def cli(run, protocol="PE02", toolkit=None):
    script = "evaluate.py" if toolkit is None else "evaluate_toolkit.py"
    args = [sys.executable, "-B", str(ROOT / "tools" / script), str(run), "--protocol", protocol]
    if toolkit is not None:
        args.extend(["--toolkit", str(toolkit)])
    return subprocess.run(args, text=True, capture_output=True)


def fixture(protocol):
    cases = json.loads((ROOT / "corpus" / f"{protocol}.prompts.json").read_bytes())
    answers = json.loads((ROOT / "corpus" / f"{protocol}.answers.json").read_bytes())
    return [
        dict(run_id="fixture", model="synthetic", synthetic=True, case_id=case["id"],
             output="wrong" if i % 4 == 0 else f" {answers[case['task_id']]} ")
        for i, case in enumerate(cases)
    ]


class PublicContract(unittest.TestCase):
    def test_missing_toolkit_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = cli(EXAMPLE, toolkit=Path(tmp) / "absent")
        self.assertEqual(result.returncode, 2)
        self.assertIn("tools/evaluate.py", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_unknown_protocol_is_rejected(self):
        result = cli(EXAMPLE, "PE99", toolkit="unused")
        self.assertEqual(result.returncode, 2)
        self.assertIn("PE99", result.stderr)


@unittest.skipUnless(TOOLKIT, "set AGENT_TOOLKIT_DIR for offline parity")
class LocalParity(unittest.TestCase):
    def compare(self, path, protocol):
        original = cli(path, protocol)
        central = cli(path, protocol, TOOLKIT)
        self.assertEqual(original.returncode, 0, original.stderr)
        self.assertEqual(central.returncode, 0, central.stderr)
        self.assertEqual(json.loads(central.stdout), json.loads(original.stdout))

    def test_stored_example(self):
        self.compare(EXAMPLE, "PE02")

    def test_protocols(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic records.jsonl"
            for protocol in ("PE02", "PE03"):
                rows = fixture(protocol)
                groups = rows + [dict(r, run_id="second") for r in rows[:-1]]
                groups += [dict(r, model="other") for r in rows[:1]]
                for label, records in (("full", rows), ("partial", rows[:-1]),
                                       ("empty", []), ("groups", groups)):
                    with self.subTest(protocol=protocol, fixture=label):
                        path.write_text("\n".join(map(json.dumps, records)), encoding="utf-8")
                        self.compare(path, protocol)

    def test_rejected_inputs(self):
        row = fixture("PE02")[0]
        record = json.dumps(row)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.jsonl"
            for label, invalid in (
                ("duplicate", record + "\n" + record),
                ("unknown", json.dumps(dict(row, case_id="absent"))),
                ("synthetic type", json.dumps(dict(row, synthetic=1))),
                ("malformed", "{"),
            ):
                with self.subTest(error=label):
                    path.write_text(invalid, encoding="utf-8")
                    self.assertNotEqual(cli(path).returncode, 0)
                    result = cli(path, toolkit=TOOLKIT)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
