from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Find our existing ChromaDB database
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "campusiq_docs"
MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 5


# Load the same model used during ingestion
embedding_model = SentenceTransformer(MODEL_NAME)

# Open the existing database; don't create a new one
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)


def search_chunks(question: str) -> None:
    if not question.strip():
        print("Please enter a question.")
        return

    total_chunks = collection.count()

    if total_chunks == 0:
        print("The collection contains no chunks.")
        return

    # Convert the question into an embedding
    query_embedding = embedding_model.encode(
        [question]
    ).tolist()

    # Find the closest matching stored chunks
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(TOP_K, total_chunks),
        include=["documents", "metadatas", "distances"]
    )

    # Display the matching evidence
    for rank, (text, metadata, distance) in enumerate(
        zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ),
        start=1
    ):
        print(f"\n--- Result {rank} ---")
        print(f"Source: {metadata['source']}")
        print(f"Page: {metadata['page']}")
        print(f"Distance: {distance:.4f}")
        print(f"Text: {text}")


if __name__ == "__main__":
    print("CampusIQ document search is ready!")

    while True:
        question = input("\nAsk a question (or type 'exit'): ").strip()

        if question.lower() in {"exit", "quit"}:
            break

        search_chunks(question)