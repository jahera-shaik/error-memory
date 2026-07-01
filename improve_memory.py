import asyncio
import cognee
from cognee import SearchType

TRACES = [
    """Error: ModuleNotFoundError: No module named 'dotenv'
Language: Python
File: app.py
Root cause: The python-dotenv package was not installed in the active environment.
Fix: Activate the correct environment, then run: pip install python-dotenv
Reasoning: The import name 'dotenv' differs from the package name 'python-dotenv', so people install the wrong name or install outside the environment they run.""",

    """Error: 'claude' is not recognized as the name of a cmdlet
Language: PowerShell
File: terminal
Root cause: The binary was installed but its folder was not on the system PATH.
Fix: Add %USERPROFILE%\\.local\\bin to the user PATH, then open a fresh terminal.
Reasoning: Windows only reads PATH when a shell starts, so a new path stays invisible until you reopen the terminal.""",
]

SESSION = "error_memory_session"

async def remember(traces):
    for trace in traces:
        await cognee.add(trace, node_set=["error_memory"])
    await cognee.cognify()

async def recall(new_error):
    question = (
        f"I hit this error:\n{new_error}\n\n"
        "Based on past errors, what is the most likely root cause and fix? "
        "Name the past error it resembles."
    )
    return await cognee.search(
        query_text=question,
        query_type=SearchType.GRAPH_COMPLETION,
        session_id=SESSION,
    )

async def mark_worked():
    entries = await cognee.session.get_session(session_id=SESSION, last_n=5)
    latest = entries[-1]
    ok = await cognee.session.add_feedback(
        session_id=SESSION,
        qa_id=latest.qa_id,
        feedback_text="This fix worked and fully resolved my error.",
        feedback_score=5,
    )
    return ok, latest.qa_id

async def main():
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)
    await remember(TRACES)

    new_error = "ImportError: cannot import name load_dotenv; my script can't find dotenv"

    answer = await recall(new_error)
    print("\n--- RECALL (session-tracked) ---")
    for a in answer:
        print(a)

    ok, qa_id = await mark_worked()
    print("\n--- FEEDBACK APPLIED ---")
    print(f"feedback recorded: {ok}  (qa_id={qa_id})")

    entries = await cognee.session.get_session(session_id=SESSION, last_n=5)
    latest = entries[-1]
    print("\n--- SESSION ENTRY AFTER FEEDBACK ---")
    print(f"question: {latest.question[:60]}...")
    print(f"feedback_text: {latest.feedback_text}")
    print(f"feedback_score: {latest.feedback_score}")

if __name__ == "__main__":
    asyncio.run(main())
