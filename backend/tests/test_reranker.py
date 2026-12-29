from app.retrieval.reranker import rerank_chunks

query = "What is the annual leave carry-forward limit?"

chunks = [
    {
        "content": "Employees are entitled to medical leave when they are unwell.",
        "filename": "HR_Handbook.pdf",
        "page_number": 40,
    },
    {
        "content": "Earned Leave may be carried over to subsequent Leave Years up to a maximum of sixty (60) days.",
        "filename": "HR_Handbook.pdf",
        "page_number": 41,
    },
    {
        "content": "Employees must submit leave applications to their reporting manager.",
        "filename": "HR_policy.pdf",
        "page_number": 12,
    },
]

results = rerank_chunks(
    query=query,
    chunks=chunks,
    top_k=3,
)

for index, result in enumerate(results, start=1):
    print(f"\nRank: {index}")
    print("File:", result["filename"])
    print("Page:", result["page_number"])
    print("Score:", result["rerank_score"])
    print("Content:", result["content"])
