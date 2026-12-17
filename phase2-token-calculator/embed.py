from itertools import combinations

import ollama

from similarity import cosine_similarity

MODEL = "nomic-embed-text"

SENTENCES = [
    "payments is not responding",
    "payments is responding normally",
    "requests to the payments service time out",
    "connection pool timed out",
    "no free database connections left",
    "401 unauthorized from payments",
    "the API key for payments has expired",
    "p95 latency is over 2 seconds",
    "the checkout page is very slow",
    "disk is 98% full on the database server",
]


def embed_documents(texts):
    # nomic-embed-text needs to know the task: stored text gets this prefix
    response = ollama.embed(
        model=MODEL,
        input=[f"search_document: {text}" for text in texts],
    )
    return response.embeddings


def rank_pairs(texts, vectors):
    pairs = [
        (cosine_similarity(vectors[i], vectors[j]), texts[i], texts[j])
        for i, j in combinations(range(len(texts)), 2)
    ]
    return sorted(pairs, reverse=True)


def main():
    vectors = embed_documents(SENTENCES)
    print(f"{len(vectors)} sentences, {len(vectors[0])} numbers each")

    pairs = rank_pairs(SENTENCES, vectors)
    print("\nmost similar")
    for score, first, second in pairs[:5]:
        print(f"{score:.3f}  {first}  |  {second}")

    print("\nleast similar")
    for score, first, second in pairs[-3:]:
        print(f"{score:.3f}  {first}  |  {second}")


if __name__ == "__main__":
    main()
