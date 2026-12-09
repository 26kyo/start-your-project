from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INIT_SCRIPT = REPO_ROOT / "ssot-project" / "scripts" / "init_ssot_project.py"


def run_python(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class SsotProjectTests(unittest.TestCase):
    def test_research_mode_init_and_audit_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "demo-research"
            res = run_python(
                INIT_SCRIPT,
                "--dir",
                str(target),
                "--name",
                "DemoResearch",
                "--mode",
                "research",
                "--goal",
                "Explore a reproducible benchmark methodology",
            )
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            for rel in (
                "AGENTS.md",
                "BULLETIN.md",
                "PROGRESS.md",
                "RESULTS.md",
                "PROBLEMS.md",
                "INNOVATIONS.md",
                "DATASETS.md",
                "ledgers/literature_ledger.tsv",
                "ledgers/dataset_ledger.tsv",
                "ledgers/feasibility_ledger.tsv",
                "scripts/doc_audit.py",
            ):
                self.assertTrue((target / rel).is_file(), f"missing {rel}")
            self.assertNotIn(str(target), (target / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertEqual(res.stdout.count("\tPASS\t"), 5)

    def test_engineering_mode_init_and_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "demo-eng"
            res = run_python(
                INIT_SCRIPT,
                "--dir",
                str(target),
                "--name",
                "DemoEng",
                "--mode",
                "engineering",
                "--goal",
                "Build a fast CLI pipeline",
            )
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            self.assertTrue((target / "TestDataset.md").is_file())
            self.assertTrue((target / "ledgers/benchmark_ledger.tsv").is_file())

            # Re-run without --force preserves existing edits
            marker = "\n<!-- keep-me -->\n"
            results_md = target / "RESULTS.md"
            results_md.write_text(results_md.read_text(encoding="utf-8") + marker, encoding="utf-8")
            res2 = run_python(INIT_SCRIPT, "--dir", str(target), "--name", "DemoEng", "--mode", "engineering")
            self.assertEqual(res2.returncode, 0)
            self.assertIn("<!-- keep-me -->", results_md.read_text(encoding="utf-8"))

            # Re-run with --force overwrites
            res3 = run_python(
                INIT_SCRIPT, "--dir", str(target), "--name", "DemoEng", "--mode", "engineering", "--force"
            )
            self.assertEqual(res3.returncode, 0)
            self.assertNotIn("<!-- keep-me -->", results_md.read_text(encoding="utf-8"))

    def test_doc_audit_catches_all_five_failure_types(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "audit-fail"
            init_res = run_python(INIT_SCRIPT, "--dir", str(target), "--name", "AuditFail", "--mode", "research")
            self.assertEqual(init_res.returncode, 0)
            audit = target / "scripts/doc_audit.py"

            # 1. Line budget exceeded + 3. Zombie completed row in BULLETIN.md
            bulletin = target / "BULLETIN.md"
            text = bulletin.read_text(encoding="utf-8").replace("`待启动`", "`已完成`")
            text += "\n" + "\n".join(f"- filler {i}" for i in range(60)) + "\n"
            bulletin.write_text(text, encoding="utf-8")

            # 2. Broken TSV column count
            tsv = target / "ledgers/feasibility_ledger.tsv"
            tsv.write_text(tsv.read_text(encoding="utf-8") + "R2\tbad_row\n", encoding="utf-8")

            # 4. Broken relative Markdown link
            progress = target / "PROGRESS.md"
            progress.write_text(
                progress.read_text(encoding="utf-8") + "\n[broken](./DOES_NOT_EXIST.md)\n",
                encoding="utf-8",
            )

            # 5. Privacy leaks (private IP, home path, token)
            synthetic_ip = "192.168." + "1.42"
            synthetic_path = "/home/" + "alice/private"
            synthetic_tok = "ghp_" + "a" * 24
            problems = target / "PROBLEMS.md"
            problems.write_text(
                problems.read_text(encoding="utf-8")
                + f"\n{synthetic_ip}\n{synthetic_path}\n{synthetic_tok}\n",
                encoding="utf-8",
            )

            audit_res = run_python(audit)
            self.assertNotEqual(audit_res.returncode, 0)
            for check in ("line_budgets", "tsv_ledgers", "bulletin_locks", "markdown_links", "privacy_guard"):
                self.assertIn(f"{check}\tFAIL\t", audit_res.stdout)


if __name__ == "__main__":
    unittest.main()
