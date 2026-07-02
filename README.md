# Error Memory 🧠

**A persistent memory layer for coding agents — so the same bug never gets solved twice.**

Every developer fixes the same error twice. You hit `ModuleNotFoundError`, dig through Stack Overflow, fix it — then hit a slightly-differently-worded version three weeks later and start from scratch. Your tools have amnesia.

Error Memory gives that workflow a permanent, self-improving memory. It ingests error → root-cause → fix traces into a [Cognee](https://github.com/topoteretes/cognee) hybrid graph-vector store. When a *new* error appears — even worded completely differently — it traverses the graph to surface the closest past fix and the reasoning behind it. Fixes that work get reinforced; fixes that go stale get pruned. **The more you code, the fewer bugs you solve twice.**

Built for **The Hangover Part AI: Where's My Context?** (WeMakeDevs × Cognee, Jun 29 – Jul 5 2026).

---

## Why this matters

Stateless LLMs re-derive the same diagnosis on every call. Standard RAG retrieves similar *text* but has no structural memory and never learns which answers actually worked. Error Memory closes that loop: it stores bugs as a connected graph of errors, causes, and fixes, and retrieves them through Cognee's hybrid **graph-traversal + vector search** (`GRAPH_COMPLETION`) — not vector similarity alone — so a new error is matched by meaning and by its structural links to past causes and fixes.

The result is a learning curve, not a lookup table:

```
Recall hit-rate across sessions (held-out errors, worded differently from what was stored)

S1 |  33% | ######
S2 |  67% | #############
S3 | 100% | ####################
```

Each session ingests more solved bugs; each correct recall is reinforced via feedback. Hit-rate climbs as memory grows and reinforces. (Raw numbers in [`metric_history.csv`](metric_history.csv). A larger automated benchmark lives in [`benchmark/`](benchmark).)

---

## The full Cognee lifecycle

Most projects use `add → cognify → search` and stop. Error Memory exercises **all four** of Cognee's memory-lifecycle operations, using the real Cognee APIs:

| Operation | In Error Memory |
|-----------|-----------------|
| **`remember`** (add + cognify) | Ingest an error → cause → fix trace; build error/cause/fix/language nodes and edges |
| **`recall`** (graph-aware search) | On a new error, traverse the graph to the most relevant past fix — matched by meaning, not string |
| **`improve`** (feedback) | Confirmed-working fixes are reinforced via Cognee's Sessions feedback API (`add_feedback`), whose score persists on the answer's graph elements |
| **`forget`** | Dataset-scoped pruning: drop a bucket of stale fixes while good fixes in other datasets survive |

---

## What it looks like

The `error → root cause → fix` knowledge graph, rendered live from the persisted store. Open [`graph.html`](graph.html) in any browser — interactive force-directed graph (drag nodes, zoom, hover edges).

![Error Memory knowledge graph](docs/graph.png)

---

## Stack

- **Language:** Python 3.11
- **Memory layer:** Cognee 1.2.2 (self-hosted, hybrid graph + vector)
- **LLM:** Groq — Llama 3.3 70B (via LiteLLM)
- **Embeddings:** fastembed / `all-MiniLM-L6-v2` — local, CPU-only, no OpenAI key
- **Stores (zero-setup, local):** Kuzu (graph) · LanceDB (vectors) · SQLite (metadata)

No cloud databases, no OpenAI key. Runs entirely on your machine with one free Groq key.

---

## Quickstart

**1. Install**

```bash
pip install "cognee[groq,fastembed]" mcp
```

**2. Configure** — create a `.env` file in the project root:

```dotenv
LLM_PROVIDER="custom"
LLM_MODEL="groq/llama-3.3-70b-versatile"
LLM_API_KEY="gsk_your_groq_key_here"

EMBEDDING_PROVIDER="fastembed"
EMBEDDING_MODEL="sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSIONS="384"
EMBEDDING_MAX_TOKENS="256"
```

Get a free Groq key at [console.groq.com/keys](https://console.groq.com/keys). `.env` is gitignored — your key never leaves your machine.

**3. Run the lifecycle scripts**

```bash
python error_memory.py     # remember an error, recall the fix for a new one
python improve_memory.py   # recall, then reinforce the fix via feedback
python forget_memory.py    # prune a stale-fix dataset, keep the good ones
python metric.py           # the learning curve — hit-rate across sessions
python visualize.py        # render the error→cause→fix graph to graph.html
```

**4. Use it from your IDE (MCP)**

Error Memory ships a Model Context Protocol server so any MCP client (Claude Code, Cursor, Cline) can call it. The repo includes a project-scoped `.mcp.json`, so opening the folder in Claude Code registers it automatically. To register manually:

```bash
claude mcp add-json "error-memory" '{"type":"stdio","command":"python","args":["mcp_server.py"]}'
```

Then ask your agent in plain English — e.g. *"recall a fix for a UnicodeDecodeError"* — and it calls the `recall_fix` tool, which queries your error graph and returns the past fix. `remember_error` stores a new solved bug the same way.

---

## Repository

| File | What it demonstrates |
|------|----------------------|
| `error_memory.py` | `remember` + `recall` — semantic recall of past fixes |
| `improve_memory.py` | `improve` — feedback reinforces fixes that worked |
| `forget_memory.py` | `forget` — dataset-scoped pruning of stale fixes |
| `metric.py` | the rising hit-rate metric across sessions |
| `visualize.py` | interactive graph rendering |
| `mcp_server.py` | MCP server exposing `remember_error` / `recall_fix` |
| `benchmark/` | larger automated recall benchmark (Top-1 / Top-3) |
| `metric_history.csv` | the raw learning-curve data |
| `graph.html` | the rendered knowledge graph |

---

## How it maps to the judging criteria

- **Potential Impact** — targets a universal, daily developer pain: re-solving bugs you've already fixed.
- **Creativity** — errors modelled as a connected cause→fix graph that self-curates, not a flat log.
- **Technical Excellence** — clean, self-contained scripts; version-controlled from the first commit; an automated recall benchmark.
- **Best Use of Cognee** — the full lifecycle (`remember` / `recall` / `improve` / `forget`) via the real Cognee APIs, not just add-and-search.
- **User Experience** — a rising number, an interactive graph, and plain-English MCP tools make "it's learning" something you can see and use.
- **Presentation** — this README, the metric, the benchmark, and the graph tell the problem → solution → impact story end to end.

---

## Known limitations & roadmap

- **Pruning is dataset-scoped** (Cognee `forget` operates on datasets/sessions), so single-node deletion within a dataset isn't exposed yet.
- **Feedback is user-supplied** — the demo scripts apply a positive score to show the mechanism; wiring a real pass/fail signal from an IDE is next.
- **Sessions** currently use a fixed ID for the demo; per-user/per-request isolation is a production follow-up.
- Planned: Cognee Cloud dual-track deployment; Neo4j backend for richer interactive graph exploration; an ingestion step that parses raw, messy terminal output into the error→cause→fix schema.
