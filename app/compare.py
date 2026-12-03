import sys
from app.vectorstore import search, hybrid_search

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
q = sys.argv[1]
needle = sys.argv[2].lower() if len(sys.argv) > 2 else "periodic updation shall"
K = 10

for name, fn in [("VECTOR ONLY", search), ("HYBRID", hybrid_search)]:
    print(f"\n=== {name} (top {K}) ===")
    found = None
    for rank, r in enumerate(fn(q, k=K), start=1):
        text = " ".join(r["text"].lower().split())
        hit = needle in text
        if hit and found is None:
            found = rank
        print(f"{'✔' if hit else ' '} #{rank} p.{r['page']}  {r['text'][:70]!r}")
    print("-> sahi chunk rank:", found if found else f"top {K} mein nahi")