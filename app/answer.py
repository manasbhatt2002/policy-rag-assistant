import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.vectorstore import hybrid_search

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM = """You are a policy assistant. Answer ONLY using the provided context excerpts.
Rules:
- After each fact, cite its page like (p. 25).
- If excerpts conflict, prefer the amended / later version and say so.
- If the context does not contain the answer, reply exactly:
  "I could not find this in the document."
  Do not guess and do not use outside knowledge.
- Be concise."""


def answer(question, k=8):
    chunks = hybrid_search(question, k=k)
    context = "\n\n".join(
        f"[Source: {c['source']}, page {c['page']}]\n{c['text']}" for c in chunks
    )
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=MODEL,
        contents=f"Context:\n{context}\n\nQuestion: {question}",
        config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0),
    )
    pages = sorted({c["page"] for c in chunks})
    return {"answer": resp.text, "pages_retrieved": pages, "sources": chunks}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    result = answer(" ".join(sys.argv[1:]))
    print("\n" + result["answer"])
    print("\nPages retrieved:", result["pages_retrieved"])
