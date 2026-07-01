import asyncio
import cognee
from cognee import SearchType

async def main():
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)
    await cognee.add("Cognee gives AI agents persistent memory across sessions.")
    await cognee.cognify()
    results = await cognee.search(
        query_text="What does Cognee do?",
        query_type=SearchType.GRAPH_COMPLETION,
    )
    print("\n--- RESULT ---")
    for r in results:
        print(r)

if __name__ == "__main__":
    asyncio.run(main())
