import os
import asyncio
import cognee
from cognee import SearchType

BASE = os.path.dirname(os.path.abspath(__file__))
cognee.config.system_root_directory(os.path.join(BASE, ".cognee_system"))
cognee.config.data_root_directory(os.path.join(BASE, ".data_storage"))

TRACES = [
    """Error: ModuleNotFoundError: No module named 'dotenv'
Language: Python
Root cause: python-dotenv was not installed in the active environment.
Fix: Activate the environment, then run pip install python-dotenv.""",

    """Error: UnicodeDecodeError while reading a data file
Language: Python
Root cause: The file was read with the wrong text encoding.
Fix: Open the file with encoding='utf-8' instead of the platform default.""",

    """Error: RateLimitError 429 Too Many Requests from the LLM API
Language: Python
Root cause: Requests exceeded the provider's tokens-per-minute limit.
Fix: Add exponential backoff and retry, and respect the provider's rate limit.""",
]

async def main():
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)
    for t in TRACES:
        await cognee.add(t, node_set=["error_memory"])
    await cognee.cognify()

    out = os.path.join(BASE, "graph.html")
    await cognee.visualize_graph(out)
    print(f"\nGraph written to: {out}")

if __name__ == "__main__":
    asyncio.run(main())
