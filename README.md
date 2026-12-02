# Policy RAG Assistant

Policy PDFs se sawaalon ke jawab, page citation ke saath. (Work in progress)

## Setup
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# PDFs ko data/ mein rakho
python -m app.ingest
```

## Progress
- [x] PDF load + chunking
- [ ] Embeddings + retrieval
- [ ] LLM answer + citations
- [ ] API + UI
- [ ] Evaluation
