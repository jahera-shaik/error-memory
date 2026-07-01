import asyncio
import cognee
from cognee import SearchType

GOOD_TRACES = [
    """Error: ModuleNotFoundError: No module named 'dotenv'
Language: Python
Root cause: The python-dotenv package was not installed in the active environment.
Fix: Activate the correct environment, then run: pip install python-dotenv
Reasoning: The import name 'dotenv' differs from the package name 'python-dotenv'.""",

    """Error: 'claude' is not recognized as the name of a cmdlet
Language: PowerShell
Root cause: The binary was installed but its folder was not on the system PATH.
Fix: Add %USERPROFILE%\\.local\\bin to the user PATH, then open a fresh terminal.
Reasoning: Windows only reads PATH when a shell starts.""",
]

STALE_TRACE = """Error: UnicodeDecodeError while reading a data file
Language: Python
Root cause: (outdated fix) forcing latin-1 encoding to silence the crash.
Fix: Open the file with encoding='latin-1' so the error goes away.
Reasoning: Stale advice — it masks the real encoding problem instead of using utf-8. No longer recommended."""

async def add_good(traces):
    for t in traces:
        await cognee.add(t, node_set=["error_memory"])

async def add_stale(trace):
    await cognee.add(trace, dataset_name="deprecated_fixes", node_set=["error_memory"])

async def recall(new_error, datasets):
    q = (
        f"I hit this error:\n{new_error}\n\n"
        "Based on past errors, what is the most likely root cause and fix?"
    )
    return await cognee.search(
        query_text=q,
        query_type=SearchType.GRAPH_COMPLETION,
        datasets=datasets,
    )

async def main():
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)

    await add_good(GOOD_TRACES)
    await add_stale(STALE_TRACE)
    await cognee.cognify(["main_dataset", "deprecated_fixes"])

    stale_error = "UnicodeDecodeError when my script reads a file"

    print("\n--- BEFORE FORGET (search both datasets) ---")
    for a in await recall(stale_error, ["main_dataset", "deprecated_fixes"]):
        print(a)

    await cognee.forget(dataset="deprecated_fixes")
    print("\n--- forget(dataset='deprecated_fixes') done ---")

    print("\n--- AFTER FORGET (stale error, main_dataset only) ---")
    for a in await recall(stale_error, ["main_dataset"]):
        print(a)

    print("\n--- GOOD FIX STILL WORKS (dotenv error) ---")
    for a in await recall("cannot import name load_dotenv", ["main_dataset"]):
        print(a)

if __name__ == "__main__":
    asyncio.run(main())
