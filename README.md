# Policy RAG Assistant

Ask questions about a policy PDF and get answers **with page citations**. If the document does not contain the answer, the assistant says so instead of guessing.

Sample data: the public **RBI Master Direction on KYC** (2016, updated up to 2018 amendments), 63 pages.

## Features

- Page-level citations for every answer
- Refuses to answer when the document does not cover the question
- Hybrid retrieval (BM25 + embeddings) that handles wording differences between question and document
- Streamlit UI that shows the exact source passages
- Evaluation script that measures retrieval quality and refusal behaviour

## How it works

## Evaluation

Run with `python -m app.evaluate --llm`.

Retrieval: 21 questions, each with a keyword that must appear in a retrieved chunk.

| Metric | Vector only | Hybrid (BM25 + vector) |
|---|---|---|
| Hit@3 | 18/21 | 17/21 |
| Hit@8 | 18/21 (86%) | **21/21 (100%)** |

Refusal: 4 questions that the document does not cover (for example video KYC, which was added to the RBI rules after this version). The assistant correctly said it could not find an answer in 4/4 cases.

What the numbers show:

- Hybrid retrieval helps most when the question uses different words than the document. The document says "updation" and "Form 60", while questions say "refreshed" and "no PAN". Vector-only missed these in the top 8.
- Hybrid is slightly worse in the top 3 (17 vs 18), which is why the LLM receives 8 chunks, not 3.
- Caveats: the set is small (21 questions), I wrote the keywords myself, and the metric checks that the right passage was retrieved, not the quality of the final answer.

Chunk size also mattered: with 800-character chunks, unrelated topics were mixed in one chunk and the periodic-updation rule was diluted. Smaller chunks (500) fixed part of this.

## Setup

```powershell
git clone https://github.com/manasbhatt2002/policy-rag-assistant.git
cd policy-rag-assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Download the RBI KYC Master Direction PDF from the RBI website and save it as `data/kyc.pdf` (not included in this repo).
2. Create a `.env` file in the project root with a free Gemini API key from Google AI Studio:
3. Build the index and run the app:
   ```powershell
   python -m app.search --build
   streamlit run streamlit_app.py
   ```

Other commands:

```powershell
python -m app.answer "How often should KYC be updated for high risk customers?"
python -m app.compare "your question"      # vector-only vs hybrid ranking
python -m app.evaluate --llm               # evaluation
```

## Project structure

## Limitations

- The source PDF is the 2018 version, so newer rules (for example video KYC) are not covered. The assistant says so.
- When a rule appears in both the original text and an amendment note, it may cite both pages.
- Answer quality is not scored automatically yet. Only retrieval and refusal are measured.
- Built for one document. Multi-document support would need source filtering.

## Roadmap

- [x] PDF loading and chunking
- [x] Embeddings and ChromaDB retrieval
- [x] Hybrid retrieval
- [x] Cited answers with refusal handling
- [x] Streamlit UI
- [x] Evaluation
- [ ] FastAPI endpoint
- [ ] Cross-encoder reranker
- [ ] Public deployment

## Demo

Answer with page citations:

![Answer with citations](docs/demo-answer.png)

Question the document does not cover:

![Refusal](docs/demo-refusal.png)
