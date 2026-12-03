"""Step 2: chunks ko embeddings mein badalna, ChromaDB mein save karna aur search karna."""
from pathlib import Path

import chromadb

from app.ingest import chunk_pages, load_pages

DB_DIR = Path(__file__).resolve().parent.parent / "chroma_db"
COLLECTION = "policy_chunks"
MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


def embed(texts: list[str]) -> list[list[float]]:
    """Text ko vectors mein badalta hai. Model pehli baar hi load/download hota hai."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(MODEL_NAME)
    # normalize karne se cosine similarity seedhi aur stable rehti hai
    return _model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()


def get_collection(reset: bool = False):
    client = chromadb.PersistentClient(path=str(DB_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION)
        except Exception:
            pass  # pehli baar collection hota hi nahi
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def build_index(embed_fn=embed, batch_size: int = 64) -> int:
    """data/ ki PDFs padho -> chunks banao -> embeddings -> ChromaDB mein save."""
    chunks = chunk_pages(load_pages())
    if not chunks:
        raise SystemExit("data/ folder mein text wali PDF daalo.")
    collection = get_collection(reset=True)
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        collection.add(
            ids=[c["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            embeddings=embed_fn([c["text"] for c in batch]),
            metadatas=[{"source": c["source"], "page": c["page"]} for c in batch],
        )
    return len(chunks)


def search(query: str, k: int = 4, embed_fn=embed) -> list[dict]:
    """Sawaal ke sabse paas wale k chunks, source aur page ke saath."""
    collection = get_collection()
    if collection.count() == 0:
        raise SystemExit("Index khali hai. Pehle chalao: python -m app.search --build")
    result = collection.query(query_embeddings=embed_fn([query]), n_results=k)
    return [
        {
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "score": round(1 - dist, 3),  # 1 = bilkul same, 0 = koi relation nahi
        }
        for text, meta, dist in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]
import re
from rank_bm25 import BM25Okapi


import snowballstemmer

_stemmer = snowballstemmer.stemmer("english")
_STOP = {"how", "often", "should", "be", "for", "the", "a", "an", "of", "to",
         "is", "are", "does", "do", "and", "or", "in", "on", "by", "with", "what"}


def _tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return _stemmer.stemWords([w for w in words if w not in _STOP])


def hybrid_search(query, k=4, pool=20, rrf_k=60, embed_fn=embed):
    """BM25 + vector search, merged with Reciprocal Rank Fusion."""
    col = get_collection()
    data = col.get(include=["documents", "metadatas"])
    ids, docs, metas = data["ids"], data["documents"], data["metadatas"]

    # keyword ranking
    bm25 = BM25Okapi([_tokenize(d) for d in docs])
    kw_scores = bm25.get_scores(_tokenize(query))
    kw_rank = sorted(range(len(ids)), key=lambda i: kw_scores[i], reverse=True)[:pool]

    # vector ranking
    q = embed_fn([query])
    q = q.tolist() if hasattr(q, "tolist") else q
    vec = col.query(query_embeddings=q, n_results=min(pool, len(ids)))
    vec_ids = vec["ids"][0]

    # fusion: har list mein jitna upar, utna zyada score
    fused = {}
    for r, i in enumerate(kw_rank):
        fused[ids[i]] = fused.get(ids[i], 0) + 1 / (rrf_k + r + 1)
    for r, cid in enumerate(vec_ids):
        fused[cid] = fused.get(cid, 0) + 1 / (rrf_k + r + 1)

    by_id = {cid: (d, m) for cid, d, m in zip(ids, docs, metas)}
    top = sorted(fused, key=fused.get, reverse=True)[:k]
    return [
        {"text": by_id[c][0], "source": by_id[c][1]["source"],
         "page": by_id[c][1]["page"], "score": round(fused[c], 4)}
        for c in top
    ]