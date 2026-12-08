# Mini RAG — Retrieval-Augmented Generation Learning Project

A hands-on Python project exploring document ingestion, embeddings, vector search, retrieval evaluation and LLM-based question answering.

The repository contains two separate RAG implementations developed as learning milestones.

## 1. Curated Notes RAG

The original Mini RAG application:

- Uses a small manually curated collection of computer science notes.
- Generates embeddings using `all-MiniLM-L6-v2`.
- Stores vectors in ChromaDB using cosine distance.
- Retrieves the top three chunks and applies an experimental distance threshold of `0.50`.
- Abstains when no retrieved chunk passes the threshold.
- Uses Groq for answer generation.

Main files: `main.py`, `llm_client.py`.

## 2. PDF Ingestion and Dense Retrieval

The Day 13 implementation explores a document-based ingestion pipeline:

- Extracts text from PDF pages using PyMuPDF.
- Splits documents using `RecursiveCharacterTextSplitter`.
- Uses chunk size 800 and overlap 120.
- Generates deterministic chunk IDs.
- Embeds chunks using Sentence Transformers.
- Stores embeddings in persistent ChromaDB with cosine distance.
- Supports dense retrieval with a top-5 search.

Main files:
- `day13/ingest.py`
- `day13/dense_retrieval.py`
- `day13/chunk_inspection.md`

This is a separate retrieval workflow, not yet integrated with the original LLM question-answering application.

## Tech Stack

- Python
- Sentence Transformers
- ChromaDB
- PyMuPDF
- LangChain Text Splitters
- Groq API
- python-dotenv

## Setup

```bash
git clone https://github.com/Naresh5124/ai-p.git
cd ai-p

python -m venv .venv
```

Activate the environment and install dependencies:

```bash
pip install -r requirements.txt
```

For the original Mini RAG application, create a `.env` file containing:

```env
GROQ_API_KEY=your_api_key
```

## Running the workflows

Original curated-notes RAG:

```bash
python main.py
```

PDF ingestion:

```bash
python day13/ingest.py
```

Dense retrieval:

```bash
python day13/dense_retrieval.py
```

The PDF source document must be supplied locally. Generated ChromaDB files and source documents are intentionally excluded from version control.

## Project Structure

```text
ai-p/
├── main.py
├── llm_client.py
├── day13/
│   ├── ingest.py
│   ├── dense_retrieval.py
│   └── chunk_inspection.md
├── docs/
│   ├── llm-client-refactoring.md
│   ├── prompt_experiment.md
│   └── rag-failures.md
├── requirements.txt
└── README.md
```

## Project Status

The repository documents incremental RAG learning and experimentation. The two implementations are separate, and the PDF pipeline currently focuses on ingestion and retrieval rather than end-to-end answer generation.

The project is being developed with an emphasis on understanding system components, retrieval behaviour, failure analysis and maintainable implementation.