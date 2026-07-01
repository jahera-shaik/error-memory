# Error Memory 🧠

**A coding agent that never re-solves the same bug.**

Every developer fixes the same error twice. You hit `ModuleNotFoundError`, dig through Stack Overflow, fix it — then hit a slightly-differently-worded version three weeks later and start from scratch. Your tools have amnesia.

Error Memory gives that workflow a permanent, self-improving memory. It ingests your real error → root-cause → fix traces into a [Cognee](https://github.com/topoteretes/cognee) hybrid graph-vector store. When a *new* error appears — even worded completely differently — it traverses the graph to surface the closest past fix and the reasoning behind it. Fixes that work get reinforced. Fixes that go stale get pruned. **The more you code, the fewer bugs you solve twice.**

Built for **The Hangover Part AI: Where's My Context?** (WeMakeDevs × Cognee, Jun 29 – Jul 5 2026).

---

## Why this matters

Stateless LLMs re-derive the same diagnosis on every call. Standard RAG retrieves similar *text* but has no structural memory and never learns which answers actually worked. Error Memory closes that loop: it remembers bugs as a connected graph of errors, causes, and fixes, and it gets measurably better with use.

The result is a learning curve, not a lookup table:

Recall hit-rate across sessions (held-out errors, worded differently from what was stored)

S1 |  33% | ######
S2 |  67% | #############
S3 | 100% | ####################

Each session ingests more solved bugs; each correct recall is reinforced via feedback. Hit-rate climbs monotonically — proof the memory is learning, not just storing. (Raw numbers in [`metric_history.csv`](metric_history.csv).)

---

## The full Cognee lifecycle

Most projects use `add → cognify → search` and stop. Error Memory exercises **all four** of Cognee's memory-lifecycle operations:

| Operation | In Error Memory |
|-----------|-----------------|
| **`remember`** (add + cognify) | Ingest an error → cause → fix trace; build error/cause/fix/language nodes and edges |
| **`recall`** (graph-aware search) | On a new error, traverse the graph to the most relevant past fix — matched by meaning, not string |
| **`improve`** (feedback / memify) | When a fix is confirmed to work, reinforce it so it ranks higher next time |
| **`forget`** | Surgically prune fixes invalidated by a later change — good fixes survive, stale advice is dropped |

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
pip install "cognee[groq,fastembed]"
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

**3. Run**

```bash
python error_memory.py     # remember an error, recall the fix for a new one
python improve_memory.py   # recall, then reinforce the fix via feedback
python forget_memory.py    # prune a stale fix, keep the good ones
python metric.py           # the learning curve — hit-rate across sessions
python visualize.py        # render the error→cause→fix graph to graph.html
```

Each script is self-contained and heavily commented.

---

## Repository

| File | What it demonstrates |
|------|----------------------|
| `error_memory.py` | `remember` + `recall` — semantic recall of past fixes |
| `improve_memory.py` | `improve` — feedback reinforces fixes that worked |
| `forget_memory.py` | `forget` — selective pruning of stale fixes |
| `metric.py` | the rising hit-rate metric across sessions |
| `visualize.py` | interactive graph rendering |
| `metric_history.csv` | the raw learning-curve data |
| `graph.html` | the rendered knowledge graph |

---

## How it maps to the judging criteria

- **Potential Impact** — targets a universal, daily developer pain: re-solving bugs you've already fixed.
- **Creativity** — errors modelled as a connected cause→fix graph that self-curates, not a flat log.
- **Technical Excellence** — clean, minimal, self-contained scripts; version-controlled from the first commit.
- **Best Use of Cognee** — uses the full lifecycle (`remember` / `recall` / `improve` / `forget`), not just add-and-search.
- **User Experience** — a rising number and an interactive graph make "it's learning" something you can see.
- **Presentation** — this README, the metric, and the graph tell the problem → solution → impact story end to end.

---

## Roadmap

- MCP server so any IDE agent can read/write Error Memory
- Cognee Cloud dual-track deployment
- Neo4j backend for richer interactive graph exploration

---

*Built with Cognee — the open-source memory layer for AI agents.*
