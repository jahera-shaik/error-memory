import os
import json
import time
import asyncio
import cognee
from cognee import SearchType

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cognee.config.system_root_directory(os.path.join(BASE, ".cognee_system"))
cognee.config.data_root_directory(os.path.join(BASE, ".data_storage"))

HERE = os.path.dirname(os.path.abspath(__file__))

def load(name):
    with open(os.path.join(HERE, name), "r", encoding="utf-8") as f:
        return json.load(f)

async def ingest(cases):
    for c in cases:
        await cognee.add(c["trace"], node_set=["error_memory"])
    await cognee.cognify()

async def run():
    cases = load("memory_cases.json")
    queries = load("test_queries.json")

    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)
    await ingest(cases)

    top1 = 0
    top3 = 0
    latencies = []
    for q in queries:
        start = time.time()
        results = await cognee.search(query_text=q["query"], query_type=SearchType.CHUNKS, top_k=3)
        latencies.append(time.time() - start)
        texts = [str(r).lower() for r in results]
        expect_trace = next(c["trace"] for c in cases if c["id"] == q["expect"]).lower()
        key = expect_trace.split("\n")[0]  # the "Error: ..." line
        hit_ranks = [i for i, t in enumerate(texts) if key[:40] in t]
        if hit_ranks and hit_ranks[0] == 0:
            top1 += 1
        if hit_ranks:
            top3 += 1

    n = len(queries)
    print("\n=== ERROR MEMORY RECALL BENCHMARK ===")
    print(f"Stored errors : {len(cases)}")
    print(f"Queries tested: {n}")
    print(f"Top-1 recall  : {round(100*top1/n,1)}%  ({top1}/{n})")
    print(f"Top-3 recall  : {round(100*top3/n,1)}%  ({top3}/{n})")
    print(f"Avg latency   : {round(sum(latencies)/n,3)}s")

    with open(os.path.join(HERE, "results.txt"), "w", encoding="utf-8") as f:
        f.write(f"Stored errors: {len(cases)}\nQueries: {n}\n")
        f.write(f"Top-1 recall: {round(100*top1/n,1)}% ({top1}/{n})\n")
        f.write(f"Top-3 recall: {round(100*top3/n,1)}% ({top3}/{n})\n")
        f.write(f"Avg latency: {round(sum(latencies)/n,3)}s\n")

if __name__ == "__main__":
    asyncio.run(run())
