# Implementation Plan — Binance Agentic Trading

- **Date:** 2026-09-21
- **Spec:** `docs/superpowers/specs/2026-09-21-binance-agentic-trading-design.md` (commit `948fef7`)
- **Target repo:** `C:/Users/Ahmad/Desktop/binance-agent/` — its own git repo
- **Status:** awaiting approval to begin Phase 0

> **Note:** the `superpowers:writing-plans` skill is **not installed** in this profile
> (only `brainstorming` and `systematic-debugging` are present). This plan was written
> directly, following that skill's stated conventions: ordered phases, each with explicit
> deliverables, a verification step, and a stop-gate. Nothing proceeds past a gate without
> Ahmad's approval.

---

## Ordering principle

Phases are ordered by **blast radius, ascending**. Every component that can lose money is
built and proven *after* the component that prevents it from losing money. Specifically:
the risk kernel is fully tested before the executor exists, and the executor is proven on
Testnet before a live key is ever issued.

The LLM is added **last**, because it is the only non-deterministic element and every
deterministic failure must be eliminated before a non-deterministic one is introduced.

---

## Phase 0 — Scaffold and isolation

**Goal:** a standalone repo that cannot leak into the profile repo.

1. `mkdir Desktop/binance-agent` and `git init` — **separate repo**, deliberately
   (spec §6: the profile repo is deny-all-whitelist with a public remote; a live-trade
   `.env` must not live near it).
2. Write `.gitignore` **first, before any other file**: `.env`, `*.db`, `HALTED`, `__pycache__/`, `.venv/`.
3. `config.yaml` with every rail and threshold from spec §3–§4 as named constants.
   No magic numbers anywhere else in the codebase.
4. `.env.example` with key *names* only, never values.
5. `pyproject.toml` / `uv` venv; deps: `httpx`, `pydantic`, `pyyaml`, `pytest`, `hypothesis`.

**Verify:** `git status` in the new repo shows no `.env`; `git check-ignore -v .env` confirms.
**Gate:** none — no capability exists yet.

---

## Phase 1 — Journal

**Goal:** nothing can happen that is not recorded.

Built first because every later phase writes to it, and because the crash-recovery
guarantee in spec §5.1 (journal intent *before* ordering) is meaningless if the journal is
added afterwards.

1. `journal.py` — SQLite schema: `cycles`, `proposals`, `orders`, `positions`, `symbol_stats`.
2. States: `QUIET`, `ESCALATED`, `REJECTED`, `PENDING_ENTRY`, `OPEN`, `PENDING_EXIT`, `CLOSED`, `HALTED`.
3. `symbol_stats` accumulates the 7d rolling medians the scanner's self-relative ranking needs.
4. Append-only for decisions; no row that records a decision is ever mutated.

**Verify:** unit tests for schema + state transitions; illegal transitions raise.
**Gate:** none.

---

## Phase 2 — Risk kernel (the critical phase)

**Goal:** a component that cannot be talked past, proven so before anything can trade.

1. `risk_kernel.py` — pure functions. **No imports of `httpx`, no file I/O, no clock.**
   Current time and balances are passed *in* as arguments, so every rail is deterministically testable.
2. Implement the eight rails of spec §4.1 in order, short-circuiting on first failure,
   each returning a named rejection reason.
3. Implement the four breakers of spec §4.2, including the `HALTED` flag file the agent cannot clear.
4. `Decision` is a frozen dataclass: `APPROVE | REJECT(reason)`. There is no third outcome
   and no field carrying LLM-authored text into execution.

**Verify — this is the phase's real deliverable:**
- Property-based tests (`hypothesis`): across randomised proposals and account states,
  assert **no input combination yields `APPROVE` while any rail is violated**.
- Fixture tests replaying hostile LLM outputs: prompt-injected headlines, `sl_pct: 40`,
  extra fields, `null`s, nested objects, non-JSON prose, unicode homoglyph symbol names.
- Boundary tests at exactly 5.2 / 5.5 / 6.9 USDT and at `sl_pct` 0.8 / 2.5.
- Explicit regression test for the equity-vs-free-cash defect found in spec review:
  an open position leaving ~0 free USDT must **not** trip `FLOOR`.

**GATE 1 — Ahmad reviews the kernel test suite.** Nothing that can place an order gets
written until the thing that stops bad orders is proven. This is the single most important
gate in the plan.

---

## Phase 3 — Market data + scanner (read-only)

**Goal:** prove the zero-token funnel produces sane candidates, using no keys at all.

1. `binance_client.py` — read-only endpoints first: `/exchangeInfo` (cached daily),
   `/ticker/24hr`, `/klines`, `/depth`. Public endpoints need **no API key**, so this
   entire phase runs with zero credentials.
2. `scanner.py` — Pass 1 eligibility, Pass 2 self-relative ranking, Pass 3 gate (spec §3).
3. Bootstrap problem: self-relative ranking needs 7d baselines that don't exist on day one.
   Backfill `symbol_stats` from daily klines at first run; until 7 days of data exist,
   the scanner runs in **observe-only mode and never escalates**.

**Verify:** run hourly for 48h logging candidates to the journal, escalating nothing.
Inspect: are the escalations plausible? What is the escalation *rate*? Rate directly
determines LLM cost — if it escalates every cycle, the threshold is wrong and the economics
break (spec §1).

**GATE 2 — Ahmad reviews 48h of scanner output and the measured escalation rate.**
Tune the composite threshold before any token is spent.

---

## Phase 4 — Executor on Testnet

**Goal:** prove order plumbing without risking the 7 USDT.

1. `executor.py` — signed requests (HMAC-SHA256), `newClientOrderId` generation,
   market buy, fill polling.
2. **Quantity arithmetic (spec §2.2)** — the most error-prone code in the project:
   `executedQty` → subtract base-asset commission → round **down** to `stepSize`.
3. OCO placement via `POST /api/v3/orderList/oco` (legacy `/api/v3/order/oco` is deprecated).
4. Failure paths, tested explicitly, not just written:
   - OCO placement fails → immediate market sell + halt (spec §5.1 step 5)
   - crash between buy and OCO → next cycle's reconciler finds `PENDING_ENTRY` and resolves
     against Binance rather than guessing
   - ambiguous fill → halt, **never auto-retry**
5. `reconcile.py` — startup routine resolving any `PENDING_*` row against exchange truth.

**Verify:** full entry→OCO→exit cycles on **Binance Spot Testnet**, including deliberate
kill -9 between buy and OCO to prove the reconciler. Verify `stepSize` rounding against a
real fill, not a mocked one — this is exactly where mocks lie.

**GATE 3 — Ahmad reviews Testnet transcripts, including the crash-recovery run.**

---

## Phase 5 — The analyst (LLM enters here, last)

1. `analyst.py` — brief rendering with **arithmetic precomputed** (spec §3.1); the model
   receives derived figures, never raw arrays.
2. Strict closed-schema parse (spec §3.2); unparseable → `skip`; unknown fields → reject.
3. Headlines via `web_search`, explicitly fenced and labeled untrusted.
4. Position-brief variant for open positions: `hold` / `tighten` / `exit` only.
   `hold` is the default and is what any unparseable response becomes.
5. Cost instrumentation: tokens and USD per escalation written to the journal every time.

**Verify:** run against Phase 3's recorded escalations in **dry-run** — real LLM calls,
real kernel validation, **no orders**. Measure: actual cost per escalation, kernel rejection
rate, and whether the theses are coherent or hallucinated.

**GATE 4 — Ahmad reviews dry-run decisions and measured cost/day against the 7 USDT book.**
If projected inference cost exceeds plausible returns, the honest outcome is to fall back to
approach C from brainstorming (rules-only, LLM as post-trade reviewer). **That is a valid
result of this phase, not a failure.**

---

## Phase 6 — Live, supervised

1. `run_cycle.py` — breakers → reconcile → (position brief | scanner) → kernel → executor → journal.
2. Lock file preventing overlapping cycles.
3. Hermes cron, hourly. Notifications 08:00–18:00 per Ahmad's standing bound;
   **halts and breaker trips notify immediately at any hour.**
4. **Live key required here and nowhere earlier:** trade-enabled, withdrawals **disabled**,
   IP-whitelisted. Secret goes to `.env` or the Hermes vault directly — **never into chat.**

**Verify:** first 72h supervised, daily journal review.

**GATE 5 — Ahmad explicitly authorises the first live cycle.**

---

## Phase 7 — Evaluation

After ~2 weeks, query the journal (spec §6) to answer:
- Were escalations worth their tokens? (net PnL vs. cumulative inference cost)
- Which rail rejects most often — is the kernel too tight, or the model too reckless?
- Does model `confidence` correlate with outcome at all?

**This is the actual deliverable of the project.** The 7 USDT is instrumentation; the
dataset is the product. A well-supported "do not scale this up" is a successful outcome.

---

## Dependency graph

```
Phase 0 scaffold
   └─ Phase 1 journal
        └─ Phase 2 risk kernel ──────── GATE 1
             ├─ Phase 3 scanner (no keys) ─ GATE 2
             └─ Phase 4 executor (testnet) ─ GATE 3
                  └─ Phase 5 analyst (dry-run) ─ GATE 4
                       └─ Phase 6 live ─ GATE 5
                            └─ Phase 7 evaluation
```

Phases 3 and 4 are independent and may run in parallel; both require Phase 2.

## Estimated effort

| Phase | Effort |
|---|---|
| 0–1 scaffold + journal | ~2h |
| 2 risk kernel + tests | ~4h — the bulk of real engineering |
| 3 scanner | ~3h + 48h observation |
| 4 executor + testnet | ~4h |
| 5 analyst + dry-run | ~3h |
| 6 live wiring | ~2h |

~18h of build, plus ~4 days of observation windows that cannot be compressed.

## Blocking prerequisites from Ahmad

1. Binance **Testnet** key (Phase 4) — free, zero risk.
2. Binance **live** key, trade-enabled / withdrawals-disabled / IP-whitelisted (Phase 6 only).
3. Confirmation the 7 USDT is fully loseable.
4. Review of `config.yaml` before the first live cycle.
