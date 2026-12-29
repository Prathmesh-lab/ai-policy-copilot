
from app.retrieval.relevance_filter import filter_relevant_chunks

test_chunks = [
    {"content": "Earned leave maximum 60 days.", "rerank_score": 4.3321},
    {"content": "Casual leave maximum 8 days.", "rerank_score": 7.3161},
    {"content": "Restricted holidays: two days.", "rerank_score": 4.9681},
    {"content": "Restricted holiday passage.", "rerank_score": -2.4819},
    {"content": "University overview.", "rerank_score": -11.1502},
]

results = filter_relevant_chunks(test_chunks)

print("Relevant chunks:")

for chunk in results:
    print(chunk["rerank_score"], chunk["content"])

print("\nFiltered out:")
print(len(test_chunks) - len(results))
