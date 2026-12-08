from pathlib import Path
import hashlib

import chromadb
import fitz
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

PDF_PATH = BASE_DIR / "data" / "student_handbook.pdf"
DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "campusiq_docs"
MODEL_NAME = "all-MiniLM-L6-v2"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


# --------------------------------------------------
# Step 1: Extract text from the PDF page by page
# --------------------------------------------------

def extract_pages(pdf_path: Path) -> tuple[list[dict], int]:
    pages = []

    with fitz.open(pdf_path) as pdf:
        total_pages = len(pdf)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            # Skip pages with no extractable text.
            if not text:
                continue

            pages.append({
                "page": page_number,
                "text": text
            })

    return pages, total_pages


# --------------------------------------------------
# Step 2: Split each page into smaller chunks
# --------------------------------------------------

def chunk_pages(
    pages: list[dict],
    source_name: str
) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = []

    for page in pages:
        page_chunks = splitter.split_text(page["text"])

        for chunk_index, chunk_text in enumerate(page_chunks):
            if not chunk_text.strip():
                continue

            chunks.append({
                "text": chunk_text,
                "source": source_name,
                "page": page["page"],
                "chunk_index": chunk_index
            })

    return chunks


# --------------------------------------------------
# Step 3: Generate a stable ID for each chunk
# --------------------------------------------------

def make_chunk_id(
    source: str,
    page: int,
    chunk_index: int
) -> str:

    unique_key = (
        f"{source}|page={page}|chunk={chunk_index}"
    )

    return hashlib.sha256(
        unique_key.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# Step 4: Ingest the PDF into ChromaDB
# --------------------------------------------------

def ingest_pdf() -> None:

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    # Extract text and preserve original PDF page numbers.
    pages, total_pages = extract_pages(PDF_PATH)

    print(f"Total PDF pages: {total_pages}")
    print(f"Pages with extracted text: {len(pages)}")

    if not pages:
        raise ValueError(
            "No extractable text found in the PDF."
        )

    # Split the extracted text into smaller chunks.
    source_name = PDF_PATH.name
    chunks = chunk_pages(pages, source_name)

    if not chunks:
        raise ValueError("No chunks were created.")

    print(f"Total chunks created: {len(chunks)}")

    # Generate stable IDs and prepare metadata.
    chunk_ids = [
        make_chunk_id(
            chunk["source"],
            chunk["page"],
            chunk["chunk_index"]
        )
        for chunk in chunks
    ]

    pdf_hash = hashlib.sha256(
        PDF_PATH.read_bytes()
    ).hexdigest()

    metadatas = [
        {
            "source": chunk["source"],
            "page": chunk["page"],
            "chunk_index": chunk["chunk_index"],
            "pdf_sha256": pdf_hash
        }
        for chunk in chunks
    ]

    # Create embeddings for all chunks.
    print("Loading embedding model...")

    embedding_model = SentenceTransformer(MODEL_NAME)

    texts = [chunk["text"] for chunk in chunks]

    print("Generating embeddings...")

    embeddings = embedding_model.encode(
        texts,
        show_progress_bar=True
    ).tolist()

    # Open persistent ChromaDB storage.
    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    # Find existing chunks from this same source PDF.
    existing_records = collection.get(
        where={"source": source_name}
    )

    existing_ids = set(existing_records["ids"])
    current_ids = set(chunk_ids)

    # Insert new chunks and update chunks with matching IDs.
    collection.upsert(
        ids=chunk_ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # Remove obsolete chunks left over from an older version
    # of this same PDF. Other source documents are untouched.
    obsolete_ids = existing_ids - current_ids

    if obsolete_ids:
        collection.delete(ids=list(obsolete_ids))

    print("\nIngestion successful!")
    print(f"Chunks processed: {len(chunks)}")
    print(f"Chunks removed as obsolete: {len(obsolete_ids)}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Persistent database: {DB_PATH}")

    # Display a few chunks to help inspect their quality.
    print("\nSample chunks:")

    for chunk in chunks[:3]:
        print(
            f"\n--- Page {chunk['page']} | "
            f"Chunk {chunk['chunk_index']} ---"
        )
        print(chunk["text"][:300])


if __name__ == "__main__":
    ingest_pdf()