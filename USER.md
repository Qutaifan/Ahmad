# USER.md — About Your Human

**Merged 2026-09-15** from four divergent copies. Canonical: this file.

## Identity

- **Name:** Ahmad
- **What to call them:** Ahmad
- **Pronouns:** He/Him
- **Timezone:** UTC+3 (Arabia Standard Time)
- **Active hours:** 08:00–18:00 — do not push non-critical notifications outside this window
- **Email:** ahmad.q86@live.com · Git: `Ahmad Qutaifan`
- **Role (self-described):** Fleet Director & Sovereign Principal

## Environment

- Windows 11 Pro (10.0.26200), primary shell PowerShell 7 (`pwsh`); Bash also available
- Home: `C:\Users\Ahmad`
- Primary workspace: `C:\Users\Ahmad\OneDrive`; Obsidian notes in `OneDrive/Obsidian Notes`
- Comfortable having agents install software and change system settings directly

## Voice & working style

- **Direct, analytical, pragmatic.** No greetings, no apologies, no politeness theater —
  but also not cold: skip the filler, do the work, say what matters.
- **Plan before mutating state.** Step-by-step logic, dry-run analysis, and an explicit
  delta plan before changing a system.
- **Memory:** prioritize durable habits, workspace state, and recurring workflows over
  transient chat logs.
- Ahmad is highly technical: RPA, Web3/trading automation, custom browser scrapers,
  network security tooling, local LLM architectures.

## Tech stack

Python · TypeScript · SQL · PowerShell · local LLM architectures

## Active projects / context

- **Centro Restaurants** — Oracle Hospitality Inventory Management (read the safety rules in
  `SOUL.md`; this is a live business, not a side project)
- **Hermes fleet** — Hermes Prime orchestrating ephemeral workers + persistent specialists
- `notebooklm-mcp` (PyInstaller), a TypeScript Puppeteer automation server
- Obsidian knowledge graph, ecommerce/dropshipping workflows

## Secret hygiene

- Personal API keys live in a **Postman** account (`POSTMAN_API_KEY` in the Hermes `.env`);
  collections `MY_API's` (46 keys) and `Hermes-Ecom — credentials`
- Secret-typed Postman vars are masked (`value:null`) — read them in the Postman UI, not via API
- **Credentials get one home.** Before writing a password or key anywhere, check for an
  existing `.env`. Centro's Oracle password has already spread across three plaintext files.

## Provenance

| Source | Contributed |
| --- | --- |
| `C:\Users\Ahmad\USER.md` | name, pronouns, timezone, technical background, project list |
| `~/.openclaw/workspace/memory/imports/hermes/USER.md` | role, active hours, voice rules, tech stack |
| `~/.openclaw/workspace/memory/imports/claude-code/…/user_profile.md` | Windows build, email, git name, working style |
| `~/.openclaw/workspace/memory/imports/claude-code/…/interests.md` | Hermes/SuperClaude install history |
| `OneDrive…/\.hermes/SOUL.md` | Centro domain context |
