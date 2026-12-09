# Agent Installation Guide (`AGENT_INSTALL.md`)

> Instructions for AI coding agents (Antigravity, Claude Code, Codex, Cursor, Windsurf, etc.) to install and verify the `ssot-project` skill automatically on behalf of the user.

## Step 1: Locate Your Agent's Skills Directory

Detect the active agent environment and pick the matching skills root (ask the user only if ambiguous):

| Agent / Tool | Typical Global Skills Directory |
| :--- | :--- |
| Antigravity | `~/.gemini/config/skills/` |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| Project-local (any agent) | `<project>/.agents/skills/` or `<project>/.claude/skills/` |

Target directory for this skill: `<SKILLS_DIR>/ssot-project`.

## Step 2: Fetch & Copy the `ssot-project/` Folder

Clone this repository into a temporary folder and copy `ssot-project/` into `<SKILLS_DIR>/ssot-project`:

```bash
git clone --depth 1 https://github.com/26kyo/start-your-project.git /tmp/ssot-project-install
mkdir -p "<SKILLS_DIR>"
cp -r /tmp/ssot-project-install/ssot-project "<SKILLS_DIR>/ssot-project"
chmod +x "<SKILLS_DIR>/ssot-project/scripts/init_ssot_project.py"
rm -rf /tmp/ssot-project-install
```

*(On Windows PowerShell, use `Copy-Item -Recurse` into the user's home skills path; `chmod` is not needed.)*

If `<SKILLS_DIR>/ssot-project` already exists, confirm with the user before overwriting.

## Step 3: Run Environment Self-Check

`ssot-project` requires **Python 3.9+ standard library only** (zero third-party packages). Verify the CLI works:

```bash
python3 "<SKILLS_DIR>/ssot-project/scripts/init_ssot_project.py" --help
```

## Step 4: Report Completion

Confirm to the user:
1. Where the skill was installed (`<SKILLS_DIR>/ssot-project`).
2. That `init_ssot_project.py --help` succeeded with zero extra dependencies.
