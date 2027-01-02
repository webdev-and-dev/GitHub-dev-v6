# GPA v4.0 — Autonomous fictional police department

GPA is a local, file-based fictional police-department simulator. It can create and organize
announcements, reports, fictional events, departments, officer rankings and activity records
inside its configured workspace.

## Safety boundary

- The only writable root is `Sandbox/bot/root/app/GPA/` (relative to the repository/workspace root).
- The boundary is enforced by `core/guardrails.py`; paths are resolved before use, including
  symlink checks. Never run this program with a workspace root you do not intend to modify.
- AI-generated source code is treated as text. GPA validates and stores it, but **does not execute it**.
  Python cannot safely sandbox arbitrary hostile code merely by running it in a child process.
- This package does not edit GitHub Actions workflows, repository settings, permissions or secrets.
- It never pushes commits. Git operations are not implemented.
- API credentials are read from `OPENROUTER_API_KEY` in the environment. Do not put keys in files.
- The 46-call daily limit is enforced with a persistent local state file and a file lock.
  For concurrent runners, use a single scheduled runner or replace the state backend with a
  transactional shared store; a repository JSON file is not a distributed lock.

## Install

```bash
python -m pip install -r requirements.txt
```

Set `OPENROUTER_API_KEY` in the environment, then run:

```bash
python main.py --workspace /path/to/repository --once
```

The authorized GPA root will be:
`/path/to/repository/Sandbox/bot/root/app/GPA/`

For a no-network smoke test:

```bash
python main.py --workspace . --once --offline
python -m unittest discover -s tests -v
```

## Scheduling

Invoke `main.py --once` from an already-approved scheduler/workflow. This package deliberately
does not install or modify a GitHub Actions workflow. A single invocation performs one cycle.
Use an external schedule that you have reviewed and authorized.

## Configuration

Edit `config/settings.json`. Keep `workspace_relative_root` at
`Sandbox/bot/root/app/GPA`; changing it is rejected unless the source-level safety boundary is
also deliberately reviewed. The default model is configurable through `OPENROUTER_MODEL`.

## File limits

Per run, GPA creates at most 100 files and 100 directories. Existing files are not counted as
new files. Daily AI requests are capped at 46 (UTC day). The limits are also configurable only
downward through settings.
