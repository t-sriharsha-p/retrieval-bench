# SCOPE — Project #2 (`retrieval-bench`)

**Frozen: 28 July 2026.** Rename the repo before anything points at it; after that the name is fixed.

---

## 1. What this is, in one sentence

A search-and-answer system over AWS documentation, where **both halves — the search and the answer — are measured with real numbers on a hand-verified test set**, not judged by eye.

## 2. Why it exists

| Purpose | How this serves it |
|---|---|
| Roadmap Phase-2 deliverable | "Genuine applied-AI with a measured evaluation story, not a wrapper" |
| Profile inventory | Second substantial shipped project; the interview story most students cannot tell |
| Named second act (MLOps / AI-infra) | Evaluation, CI, and observability of an AI system — the on-ramp |
| Cert workstream | The corpus is the SAA-C03 study material. The project feeds its own study. |
| Skill continuity | `bench_model.py` from Project #1 was rep one. This is rep two, at scale. |

## 3. The thesis to defend in an interview

> Most RAG projects build the generation half and never test the retrieval half. If retrieval returns the wrong chunks, the model writes a confident, well-formed, wrong answer — and nobody can tell. This project builds and measures retrieval first, then adds generation, then measures whether the generated answer is actually grounded in what was retrieved. Every claim has a number behind it, and I can show you the test set the numbers came from.

Survive three consecutive "why?"s on every component. Tap out at the second and go re-derive it.

---

## 4. In scope — the frozen build

### 4.1 Corpus
- A **fixed, versioned manifest** of public AWS whitepapers and service documentation covering the SAA-C03 exam domains.
- Committed as `corpus/manifest.json` — URL, fetch date, and SHA for every source.
- **The corpus text itself is NOT committed.** `fetch_corpus.py` reproduces it. Respect robots.txt; use official downloads, never aggressive scraping.
- Target size: **3,000–8,000 chunks.** Neon free-plan storage is the ceiling — verify current limits at point of use.

### 4.2 Ingestion
- `fetch → extract text → normalise → chunk → embed → store`
- **One** chunking strategy, parameterised (size, overlap). Chunk-size comparison is a measured ablation later, not a design fork now.
- PostgreSQL on a **separate Neon project** from `deadline-bot`. Never the same database.
- `UNIQUE(source, content_hash)` + `INSERT ... ON CONFLICT DO NOTHING`.
- **Idempotent and resumable.** Re-running inserts zero rows. A quota wall costs a night, not a run.
- Embeddings generated **offline in checkpointed batches**; only the query embedding happens at request time.

### 4.3 Retrieval — four modes behind one interface

| Mode | Implementation |
|---|---|
| `vector` | pgvector, cosine, HNSW index built **after** data load |
| `lexical` | PostgreSQL full-text search (`tsvector`, `ts_rank_cd`) — no new infrastructure |
| `hybrid` | Reciprocal Rank Fusion over the two ranked lists |
| `hybrid+rerank` | LLM reranks the top ~20 from hybrid. No new vendor; uses the existing model API. |

### 4.4 The test set (the part everyone skips)
- ~120 questions generated from known chunks, each answerable from exactly one chunk.
- **≥50 hand-verified by me**, flagged as such in the data. Report both full-set and verified-subset numbers.
- **≥20 no-answer questions** the corpus genuinely cannot answer — these test abstention.
- `eval/gold_v1.json`, committed and versioned. Every result file records which gold-set version produced it.

### 4.5 Metrics — implemented from scratch, not imported
- `Recall@5`, `Recall@10`, `MRR@10`, `nDCG@10`
- Latency p50 / p95, and cost per query
- **Every metric function gets a pytest unit test against a hand-computed toy example.** If the metric code is wrong, every number in the project is wrong. This is the cheapest credibility in the build.

### 4.6 Generation (built third, not first)
- Answers generated from retrieved chunks with **forced inline citations** to source chunks.
- **Groundedness eval:** an LLM judge scores whether each claim is supported by the retrieved context.
- **The judge is itself validated:** 40 answers hand-labelled by me; judge-vs-human agreement measured and reported. An unvalidated judge is just a second unmeasured system.

### 4.7 Serving
- FastAPI: one query endpoint + one minimal HTML results page with source links.
- Render + Neon. Cold start documented.
- `.python-version` pinned to 3.12. Bind `0.0.0.0:$PORT`.

### 4.8 Engineering discipline (non-negotiable)
- **pytest from commit 1.** Not retrofitted.
- **GitHub Actions CI from Phase 0:** tests run on every push.
- Granular, meaningful commits. Never squash the history away.
- README carries the results table, the method, **the named biases**, and known limitations.
- `CLAUDE.md` committed before any code.

---

## 5. Out of scope — the parking lot

Ordered. Nothing leaves this list until §6 is met.

1. AWS migration (Sem 6 week 1 — doubles as an SAA mini-deploy and a written migration case study)
2. Calibrating the eval harness against a public benchmark with human labels (BEIR / SciFact)
3. Query rewriting / HyDE with a measured delta
4. Second corpus adapter — `deadline-bot` announcements + university circulars → real users
5. Chunk-size and embedding-model ablations beyond the single measured pair
6. Streaming responses
7. Auth, multi-tenancy, user accounts
8. Anything that is only a nicer UI

**The rule:** new ideas go here, not into the build.

---

## 6. Done-bar — "Project #2 is shipped" means all of

- [ ] Live at a URL, cold start documented
- [ ] Corpus reproducible from `fetch_corpus.py` + committed manifest
- [ ] Ingest proven idempotent (run twice → second run inserts 0 rows)
- [ ] Gold set ≥100 usable questions, ≥50 hand-verified, ≥20 no-answer cases, committed and versioned
- [ ] **≥3 retrieval configurations measured**, results table in the README
- [ ] **A written interpretation of that table** — which queries each method fixed, and the mechanism
- [ ] Generation with citations, plus a groundedness score
- [ ] **Judge validated against ≥40 human labels, agreement reported**
- [ ] Every number reproducible with **one command**
- [ ] pytest green in CI; metric functions unit-tested against hand-computed cases
- [ ] README with method, results, named biases, known limitations

Nothing beyond this list is required to call it shipped.

---

## 7. Limitations to write in the README — before anyone asks

Naming your own weaknesses is the maturity signal.

- Synthetic question generation biases the test set toward questions phrased like the source text. The hand-verified subset partially corrects this; it does not eliminate it.
- One human labeller (me) means there is no inter-annotator agreement measure.
- ~120 questions is a small sample. Differences under ~3 points are noise, not results.
- The corpus is one domain. Results do not generalise elsewhere without re-measuring.
- LLM-as-judge agreement is measured, not perfect. The gap is reported, not hidden.

---

## 8. Cut order — if a week slips

Cut **up** the list, never down into the load-bearing row.

| Tier | Items | Rule |
|---|---|---|
| **Never cut** | Ingest · gold set · metrics · the hybrid ablation + its written interpretation | This IS the project |
| Cut second | Generation + judge validation | Ship retrieval-only and say so honestly |
| **Cut first** | Reranking · README polish · UI | Reduce, don't zero |

---

## 9. Freeze rule

Scope is frozen as of 28 Jul 2026. It reopens on **measured evidence**, never on preference or ambient feeling.

> Precedent on record: the `deadline-bot` rate cap was deferred on measurement and stood; an earlier attempt to reorder it on preference was reversed. **Evidence reopens decisions. Preference does not.**
