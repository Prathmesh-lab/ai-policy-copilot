from app.retrieval.hybrid_search import reciprocal_rank_fusion

vector_results = [
    {"chunk_id": "A", "content": "Chunk A"},
    {"chunk_id": "B", "content": "Chunk B"},
    {"chunk_id": "C", "content": "Chunk C"},
]

keyword_results = [
    {"chunk_id": "B", "content": "Chunk B"},
    {"chunk_id": "D", "content": "Chunk D"},
    {"chunk_id": "A", "content": "Chunk A"},
]

results = reciprocal_rank_fusion(
    vector_results=vector_results,
    keyword_results=keyword_results,
    top_k=4,
)

for rank, result in enumerate(results, start=1):
    print(
        f"Rank: {rank}",
        f"Chunk: {result['chunk_id']}",
        f"RRF Score: {result['rrf_score']:.6f}",
        f"Vector Rank: {result['vector_rank']}",
        f"Keyword Rank: {result['keyword_rank']}",
    )
