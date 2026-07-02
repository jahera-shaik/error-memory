import os
from mcp.server.fastmcp import FastMCP

BASE = os.path.dirname(os.path.abspath(__file__))

mcp = FastMCP("error-memory")

def _configure():
    import cognee
    cognee.config.system_root_directory(os.path.join(BASE, ".cognee_system"))
    cognee.config.data_root_directory(os.path.join(BASE, ".data_storage"))
    return cognee

@mcp.tool()
async def remember_error(trace: str) -> str:
    """Store a solved bug. Pass a trace with Error / Root cause / Fix so it
    becomes error->cause->fix nodes in the memory graph."""
    cognee = _configure()
    await cognee.add(trace, node_set=["error_memory"])
    await cognee.cognify()
    return "Stored. The fix is now in Error Memory."

@mcp.tool()
async def recall_fix(error: str) -> str:
    """Given a new error (any wording), traverse the graph and return the
    most relevant past fix and the reasoning behind it."""
    cognee = _configure()
    from cognee import SearchType
    question = (
        f"I hit this error:\n{error}\n\n"
        "Based on past errors, what is the most likely root cause and fix? "
        "Name the past error it resembles."
    )
    results = await cognee.search(
        query_text=question,
        query_type=SearchType.GRAPH_COMPLETION,
    )
    if not results:
        return "No matching past fix found yet."
    return " ".join(str(r.get("search_result")) for r in results)

if __name__ == "__main__":
    mcp.run(transport="stdio")
