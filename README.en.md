<p align="center">
  <a href="README.md">简体中文</a> | <strong>English</strong>
</p>

# start-your-project (`ssot-project`)

**A Single-Source-of-Truth (SSOT) project scaffold and zero-dependency documentation audit gate skill for AI coding agents.**

Cross-platform (**Linux / WSL / macOS / Windows**), powered solely by the **Python 3.9+ standard library**. One command initializes a clean 7-file SSOT documentation layout, machine-readable `ledgers/*.tsv` tables, and an automated `scripts/doc_audit.py` gate—preventing doc bloat, metric drift, and multi-session collisions from day one.

---

## One-Line Install (Let Your Agent Do It)

Copy and paste this sentence to your AI agent (Antigravity, Claude Code, Codex, Cursor, etc.):

> Read https://raw.githubusercontent.com/26kyo/start-your-project/main/AGENT_INSTALL.md and install the `ssot-project` skill for me, then run its self-check and report the result.

---

## Why This Skill Exists

When running multi-turn or parallel AI agent sessions on a real project, four failure modes show up fast:
1. **Unbounded doc bloat** — `PROGRESS.md` and `RESULTS.md` turn into 500-line chronological dumps that burn context tokens.
2. **Metric drift & hallucination** — literature counts and benchmark numbers diverge across prose files instead of living in one structured table.
3. **Multi-session collisions** — concurrent agent sessions overwrite each other's files and leave stale "done" locks in the board.
4. **Accidental privacy leaks** — private LAN IPs, personal home paths, cluster paths, or tokens slip into committed Markdown/TSV files.

---

## Dual-Mode Scaffold Overview

| Mode | Best For | Data Index Doc | Machine-Readable Ledgers (`ledgers/*.tsv`) |
| :--- | :--- | :--- | :--- |
| `research` (default) | Literature review, feasibility studies, AI4S / methodology exploration | `DATASETS.md` | `literature_ledger.tsv`, `dataset_ledger.tsv`, `feasibility_ledger.tsv` |
| `engineering` | Toolkits, research/systems engineering, multi-module parallel builds | `TestDataset.md` | `benchmark_ledger.tsv` |

### 7 Single-Responsibility Docs + 5 Built-in Audit Gates

- **Docs**: `AGENTS.md` (collaboration contract), `BULLETIN.md` (`<= 50` lines: active locks + last 3 handoffs), `PROGRESS.md` (`<= 110` lines: architecture topology, module index, roadmap), `RESULTS.md` (`<= 150` lines: flagship summary table only), `PROBLEMS.md` (verified bottlenecks/defects), `INNOVATIONS.md` (`A*`/`E*`/`S*` innovations), and `DATASETS.md` or `TestDataset.md`.
- **Audit Gate (`scripts/doc_audit.py`)**:
  1. `line_budgets`: verifies all 7 required Markdown files exist and stay within line limits.
  2. `tsv_ledgers`: enforces exact column counts and non-empty cells across every TSV ledger.
  3. `bulletin_locks`: catches zombie completed rows left inside the active claim table of `BULLETIN.md`.
  4. `markdown_links`: verifies all relative Markdown links resolve to existing files.
  5. `privacy_guard`: flags RFC 1918 private IPs, personal home-directory paths, and common leaked tokens/private keys (extensible with custom institution/cluster patterns).

---

## Manual Install & Usage

1. Copy `ssot-project/` into your agent's skills directory (e.g., `~/.gemini/config/skills/ssot-project`, `~/.claude/skills/ssot-project`, `~/.codex/skills/ssot-project`, or `~/.cursor/skills/ssot-project`).
2. Initialize a new workspace (zero third-party dependencies; runs `doc_audit.py` automatically at the end):

```bash
python3 ssot-project/scripts/init_ssot_project.py \
  --dir /path/to/new-project \
  --name "MyProject" \
  --mode research \
  --goal "One-sentence project goal"
```

- Existing files are skipped by default; pass `--force` to overwrite.
- Re-run the audit gate after any doc or ledger edit:

```bash
python3 /path/to/new-project/scripts/doc_audit.py
```

---

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

---

## License

Licensed under the [MIT License](LICENSE).
