# CLAUDE.md — `retrieval-bench`

Rules for any AI-assisted session in this repository. Committed deliberately: this file documents frozen scope, hard rules, and known traps. It is a credibility asset in an interview, not a confession.

---

## 0. The one rule that outranks the others

**I must be able to explain every line and defend every design decision in an interview.**

AI is a force-multiplier on a skill I am actively building — never a substitute for understanding it. If a session produces code I cannot explain, the session failed regardless of whether the tests pass.

**Practice:** plan before code · make the AI explain every non-obvious choice · run an explain-back pass at the end of **every phase**, not at the end of the project. End-of-project explain-back is how comprehension debt accumulates.

---

## 1. Scope is frozen

Read `SCOPE.md`. It is authoritative.

- **Scope creep** = anything that changes what this system *does* → **refused**, goes to the parking lot in `SCOPE.md §5`.
- **Operational work** = bug fixes, tests, pins, security, CI → allowed.
- A refactor is not a scope reset.
- "Since I'm already in here…" is the most legitimate-feeling way to avoid the uncomfortable next thing. Parking lot, not keyboard.

**Enter-with-a-list rule:** open the repo only with a written task list for that session. Anything else noticed goes to the parking lot, not into the diff.

---

## 2. Build discipline

- **One failure surface at a time.** Add one unknown per step. Isolation-test each component before integrating.
- **Thin vertical slice first.** Get 200 chunks working end-to-end before scaling to 5,000. A pipeline that works on 200 and fails on 5,000 is a scaling bug; a pipeline that has never run end-to-end is an unknown number of bugs.
- **Plan before code** on anything non-trivial. A bad plan is cheaper to fix than a bad build.
- **Report exact output.** Not "it didn't work" — the actual error, the actual command.

---

## 3. Hard technical rules

| Rule | Why |
|---|---|
| Python **3.12**, pinned via `.python-version` | Hosts change their default. This is the psycopg-wheel class of failure. |
| Bind `0.0.0.0:$PORT` | Loopback is unreachable from outside a container. Project #1's first deploy failed on exactly this. |
| **Separate Neon project** from `deadline-bot` | One DB in two environments means "test" and "break prod" are the same action. |
| Neon pooled endpoint → `prepare_threshold=None` | PgBouncer transaction mode does not support prepared statements. |
| Connection-per-call | Correct against a scale-to-zero database. |
| `UNIQUE(source, content_hash)` + `ON CONFLICT DO NOTHING` | Atomic dedupe. Never check-then-insert in application code — that is a TOCTOU race. |
| Uniqueness scoped to **ownership**, not global | A global `UNIQUE(content_hash)` became a silent data-loss bug in Project #1 the moment rows got per-user scoping. |
| Build the HNSW index **after** loading data | Index-then-load is dramatically slower. |
| Raw REST for model APIs | The SDK regex-validated an old key prefix and rejected a key its own server accepted. **Validating a credential's shape is the bug.** Raw REST was the correct architecture, not a workaround. |
| **Read the error body, not the docs** | Project #1: the 429 response carried the real quota. The documentation was 4× wrong. |
| Never silently retry | Parse the error, honour the server's `retryDelay`, fail fast on per-day quotas, **log every retry.** A silent retry turned a hard quota wall into "the bot seems slow" for days. |
| Quotas are **per model**, not per project | Switching models can unlock an entirely separate bucket. Read the `quotaId`. |
| Match the model to the task | A reasoning-tuned model on a zero-reasoning task costs both quota and latency. |
| Rotate any credential that appears in chat, a screenshot, a log, or a commit | `.gitignore` protects the *file*, not the *contents*. A leaked credential is burned. Do not rationalise. |
| Ingestion must be **idempotent and resumable** | Free-tier quota walls are expected. A wall should cost a night, not the whole run. |

---

## 4. Evaluation rules — the core of this project

1. **Metric functions are unit-tested against hand-computed toy examples.** If `nDCG` is wrong, every number in the project is wrong. Test before trusting.
2. **Never change two variables in one run.** One config difference per comparison, or the result is uninterpretable.
3. **Version everything that affects a number:** corpus manifest, chunking parameters, embedding model, gold-set version, retrieval config. Every result file records all of them.
4. **The gold set is committed.** A result without a reproducible test set is an anecdote.
5. **No metric is trusted until its failure mode is known.** Where do the automated numbers disagree with my own judgement, and why?
6. **An LLM judge is a model, so it gets evaluated too.** Hand-label a sample, measure agreement, report the gap.
7. **Small differences are noise.** With ~120 questions, under ~3 points is not a result.

---

## 5. Testing

- `pytest` from commit 1. Tests alongside code, never retrofitted.
- Minimum coverage targets: chunker boundary behaviour · ingest idempotency · every metric function · the retrieval interface contract.
- CI (GitHub Actions) runs the suite on every push, from Phase 0.

---

## 6. Repo hygiene

- `.gitignore` covers `.env` before the first commit.
- Granular, meaningful commits. The commit trail is a credibility signal — never squash it away.
- README states: what · why · how to run · results · **named biases** · known limitations.
- Secrets via environment variables. `.env` local only; prod vars injected by the host.

---

## 7. End of every session

Three lines in the progress log: **did / blocked on / next.**

**Facts only, never intent.** A plan that records work it did not do cannot tell you that you are behind. This is the most dangerous error in the system, and it has already happened once on the DSA track.

---

## 8. This project's budget

Updated Dec 2026 (replaces the July 2026 schedule).

**Build slots:** Saturday 3-4 hrs + Sunday 2-3 hrs.

If academics go red in a week, this project gets zero that week. That is the correct behaviour, not a failure.

**Who writes what:** core logic is written by hand. AI tools handle boilerplate and tests.

---

## 9. Status

- **Phase 0 done** - 31 Dec 2026. Next: Phase 1 (thin vertical slice). Phase content in the build plan is valid; its July calendar dates are not.
