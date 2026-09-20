# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

This is Ahmad's Windows user profile directory (`C:\Users\Ahmad`), initialized as a git repo — it is **not** a buildable software project. There is no package manager manifest, build system, lint config, or test suite, and the `master` branch has no commits yet (everything is currently untracked). Don't assume standard project conventions (`npm run build`, `pytest`, etc.) apply here; there is nothing to build, lint, or test at the repo root.

The directory is a mix of:

- **Application config/cache directories** (`.aws`, `.docker`, `.cursor`, `.vscode`, `.claude`, `.conda`, `.gemini`, `.ollama`, etc.) — these belong to installed tools, not to a project. Treat them as opaque unless a task specifically concerns that tool's configuration.
- **Loose, standalone scripts at the top level** — one-off `.py`/`.ps1` files with no shared structure, no shared imports between them, and often several numbered/renamed variants of the same script (e.g. `volume_surge_check.py` through `volume_surge_check_v4.py`, `resolve_seq.ps1`/`resolve_seq2.ps1`, `sweep.ps1`/`sweep2.ps1`/`sweep3.ps1`). When asked to work on one of these, check for the latest/`_final` variant rather than assuming the base name is current, and confirm with the user which variant is live before editing.
- **Agent persona/memory files** (`AGENTS.md`, `IDENTITY.md`, `USER.md`, `SOUL.md`, `BOOTSTRAP.md`, `HEARTBEAT.md`, `TOOLS.md`) — these belong to a different agent framework's persona/continuity system (not Claude Code conventions). Don't confuse these with Claude Code's own memory system.

## Working in this directory

- There's no root `.gitignore` — be careful with any broad `git add`; this repo currently has ~200+ untracked paths including symlinked AppData folders (`Cookies`, `Local Settings`, `NetHood`, etc.). Never stage those symlinks or app-data directories.
- When a task names a specific script, work on that file directly rather than trying to infer a larger "project" around it.
- If a task turns out to concern a real, self-contained project living under a subdirectory (e.g. something under `Desktop/`, `Documents/`, or a dedicated folder), treat that subdirectory as its own project and look for its own CLAUDE.md, README, or manifest files rather than relying on this one.
