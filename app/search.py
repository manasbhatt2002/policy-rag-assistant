"""Command line: index banao ya sawaal poocho.

    python -m app.search --build
    python -m app.search "When is video KYC allowed?"
"""
import argparse
import sys

from app.vectorstore import build_index, search


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console ke liye
    parser = argparse.ArgumentParser(description="Policy RAG: index + search")
    parser.add_argument("query", nargs="?", help="aapka sawaal")
    parser.add_argument("--build", action="store_true", help="data/ ki PDFs se index banao")
    parser.add_argument("-k", type=int, default=4, help="kitne chunks chahiye")
    args = parser.parse_args()

    if args.build:
        print(f"Indexed {build_index()} chunks.")
    if args.query:
        for rank, hit in enumerate(search(args.query, k=args.k), start=1):
            print(f"\n#{rank}  {hit['source']}  page {hit['page']}  score {hit['score']}")
            print(hit["text"][:400].replace("\n", " "))
    if not args.build and not args.query:
        parser.print_help()


if __name__ == "__main__":
    main()

