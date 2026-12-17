# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## Environment Facts

### Hermes context engine
- **hermes-lcm** active fleet-wide (all 16 profiles): lossless SQLite+DAG context management. Source: `github.com/stephenschoettler/hermes-lcm` v1.0.0-rc.1. `lcm_*` recall tools live in session.

### Installed skills (2026-11-18)
- `windows-wsl-file-navigation` + `windows-python-runtime` (CorsenAI/hermes-windows-runtime-skills) — Windows/Git-Bash/MSYS/WSL path routing + deterministic Python interpreter selection.
- `skill-factory` (meta) — SKILL.md only. Plugin (`skill_factory.py`) targets "v2026.3.x" plugin API, incompatible with v0.23.2 — do not install the plugin.
- `eagle-eye` deferred — jieba + ~403MB embeddings + ~11s cold start + Chinese default model + `pre_llm_call` hook stacking on LCM.

### CLI quirks
- `hermes skills install <id> --yes` for non-interactive install.
- `hermes config set` hangs on node-deps/source-update sync → patch config.yaml directly (Python/YAML script) instead.

---

Add whatever helps you do your job. This is your cheat sheet.
