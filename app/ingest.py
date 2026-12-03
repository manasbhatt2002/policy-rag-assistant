"""Step 1: PDFs ko load karke chhote chunks mein todna."""
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_pages(data_dir: Path = DATA_DIR) -> list[dict]:
    """Har page ka text, file name aur page number ke saath (citation ke liye)."""
    pages = []
    for pdf_path in sorted(data_dir.glob("*.pdf")):
        for number, page in enumerate(PdfReader(pdf_path).pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:  # khali ya scanned pages skip
                pages.append({"source": pdf_path.name, "page": number, "text": text})
    return pages


def chunk_pages(pages: list[dict], size: int = 500, overlap: int = 100) -> list[dict]:
    """Overlap rakhte hain taaki boundary pe context na kate."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return [
        {**page, "text": piece, "chunk_id": f"{page['source']}-p{page['page']}-c{i}"}
        for page in pages
        for i, piece in enumerate(splitter.split_text(page["text"]))
    ]


if __name__ == "__main__":
    pages = load_pages()
    if not pages:
        raise SystemExit("data/ folder mein text wali PDF daalo.")
    chunks = chunk_pages(pages)
    print(f"Pages: {len(pages)} | Chunks: {len(chunks)}")
    print(chunks[0]["chunk_id"])
    print(chunks[0]["text"][:300])
