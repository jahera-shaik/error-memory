import asyncio
import csv
import os
import cognee
from cognee import SearchType

# Persist stores inside the project so memory survives and Phase 4 can read it.
BASE = os.path.dirname(os.path.abspath(__file__))
cognee.config.system_root_directory(os.path.join(BASE, ".cognee_system"))
cognee.config.data_root_directory(os.path.join(BASE, ".data_storage"))

SESSION = "metric_session"

DOTENV = """Error: ModuleNotFoundError: No module named 'dotenv'
Language: Python
Root cause: python-dotenv was not installed in the active environment.
Fix: Activate the environment, then run pip install python-dotenv.
Reasoning: The import name 'dotenv' differs from the package name 'python-dotenv'."""

PATHERR = """Error: 'claude' is not recognized as the name of a cmdlet
Language: PowerShell
Root cause: The binary's folder was not on the system PATH.
Fix: Add the install folder to PATH, then open a fresh terminal.
Reasoning: Windows only reads PATH when a shell starts."""

ENCODING = """Error: UnicodeDecodeError while reading a data file
Language: Python
Root cause: The file was read with the wrong text encoding.
Fix: Open the file with encoding='utf-8' instead of the platform default.
Reasoning: Forcing latin-1 hides the problem; utf-8 decodes the bytes correctly."""

RATELIMIT = """Error: RateLimitError 429 Too Many Requests from the LLM API
Language: Python
Root cause: Requests exceeded the provider's tokens-per-minute limit.
Fix: Add exponential backoff and retry, and respect the provider's rate limit.
Reasoning: Bursting past the per-minute ceiling triggers 429s until you slow down."""

# Solved bugs revealed one batch per session — memory grows over time.
BATCHES = [
    [DOTENV, PATHERR],   # session 1
    [ENCODING],          # session 2
    [RATELIMIT],         # session 3
]

# Held-out errors (worded differently) + a keyword proving the right fix surfaced.
TEST_SET = [
    ("ImportError: cannot import name load_dotenv", "dotenv"),
    ("UnicodeDecodeError when reading my data file", "utf-8"),
    ("RateLimitError 429 Too Many Requests from the API", "backoff"),
]

async def learn(batch):
    for trace in batch:
        await cognee.add(trace, node_set=["error_memory"])
    await cognee.cognify()

async def eval_hit_rate():
    hits = 0
    for error, keyword in TEST_SET:
        res = await cognee.search(query_text=error, query_type=SearchType.CHUNKS)
        text = " ".join(str(r) for r in res).lower()
        if keyword.lower() in text:
            hits += 1
    return hits, len(TEST_SET)

async def reinforce():
    known = "ImportError: cannot import name load_dotenv"
    q = f"I hit this error:\n{known}\n\nWhat is the fix?"
    await cognee.search(query_text=q, query_type=SearchType.GRAPH_COMPLETION, session_id=SESSION)
    entries = await cognee.session.get_session(session_id=SESSION, last_n=1)
    if entries:
        await cognee.session.add_feedback(
            session_id=SESSION,
            qa_id=entries[-1].qa_id,
            feedback_text="This fix worked.",
            feedback_score=5,
        )
        return 1
    return 0

async def main():
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)

    history = []
    reinforcements = 0
    for i, batch in enumerate(BATCHES, start=1):
        await learn(batch)
        hits, total = await eval_hit_rate()
        reinforcements += await reinforce()
        rate = round(100 * hits / total)
        history.append((i, hits, total, rate, reinforcements))
        print(f"Session {i}: hit-rate {rate}% ({hits}/{total})  reinforcements={reinforcements}")

    with open("metric_history.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["session", "hits", "total", "hit_rate_pct", "reinforcements"])
        w.writerows(history)

    print("\n--- HIT-RATE ACROSS SESSIONS ---")
    for s, h, t, r, rf in history:
        bar = "#" * (r // 5)
        print(f"S{s} | {r:3d}% | {bar}")

if __name__ == "__main__":
    asyncio.run(main())
