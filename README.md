# Policy RAG Assistant

A Retrieval-Augmented Generation (RAG) assistant that answers questions about policy documents and cites the source page for every answer.

> Status: work in progress.

## Current Scope
- Loads PDF policy documents and extracts text page by page
- Splits text into overlapping chunks, keeping source file and page number for citations

## Planned Features
- Semantic search over chunks using embeddings and a vector database
- LLM-generated answers grounded in retrieved text, with page citations
- A clear "I don't know" response when the answer is not in the documents
- REST API and a simple web UI
- Evaluation on a test set of questions

## Tech Stack
Python, pypdf, LangChain text splitters (more to be added as the project grows)

## Setup
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Place text-based PDF files in the `data/` folder, then run:
```bash
python -m app.ingest
```

## Sample Data
The project was tested with the RBI Master Direction on Know Your Customer (KYC), 2016 (updated 2018). PDFs are not included in the repository; download them from the RBI website and place them in `data/`.

## Progress
- [x] PDF loading and chunking
- [ ] Embeddings and retrieval
- [ ] LLM answers with citations
- [ ] API and UI
- [ ] Evaluation
