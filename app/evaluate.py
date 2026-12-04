import sys
import time

from app.vectorstore import get_collection, search, hybrid_search

K = 8

# (question, keyword that must appear in a retrieved chunk). keyword=None -> not in document.
QUESTIONS = [
    ("How often should KYC be updated for high risk customers?", "once in every two years"),
    ("Who is a Politically Exposed Person?", "prominent public functions"),
    ("What is a small account?", "small account"),
    ("Who is the Principal Officer?", "principal officer"),
    ("What is the role of the Designated Director?", "designated director"),
    ("What counts as an officially valid document?", "officially valid document"),
    ("Who is a beneficial owner?", "beneficial owner"),
    ("Should UCIC be issued to walk-in customers?", "occasional customers"),
    ("When is a cash transaction report required?", "cash transaction"),
    ("What is Customer Due Diligence?", "customer due diligence"),
    ("How often should KYC be refreshed for medium risk customers?", "once in every eight years"),
    ("What is the maximum balance allowed in a small account?", "fifty thousand"),
    ("For how long can a small account stay operational?", "twelve months"),
    ("What if a customer does not have a PAN?", "form 60"),
    ("Which customers need enhanced due diligence?", "enhanced due diligence"),
    ("What documents are needed to open an account for a trust?", "trust deed"),
    ("What is a shell bank?", "shell bank"),
    ("What rules apply to correspondent banking?", "correspondent banking"),

    ("What is the yearly credit limit in a small account?", "rupees one lakh"),
    ("How fast must a freezing request be verified?", "5 working days"),
    ("Within how many days must funds be unfrozen after a representation?", "15 working days"),
    ("Does the bank allow video KYC?", None),
    ("Can a customer be onboarded through V-CIP?", None),
    ("What is the minimum interest rate on savings accounts?", None),
    ("What is the late fee on credit cards?", None),
]


def norm(t):
    return " ".join(t.lower().split())


def best_rank(fn, q, kw):
    for i, r in enumerate(fn(q, k=K), 1):
        if kw in norm(r["text"]):
            return i
    return None


def main():
    use_llm = "--llm" in sys.argv
    docs = [norm(d) for d in get_collection().get(include=["documents"])["documents"]]
    scored = [(q, kw) for q, kw in QUESTIONS if kw]
    vec_hits = hyb_hits = vec3 = hyb3 = valid = 0

    print(f"{'question':58} {'vector':>7} {'hybrid':>7}")
    for q, kw in scored:
        if not any(kw in d for d in docs):
            print(f"{q[:56]:58} KEYWORD NOT IN DOC -> change '{kw}'")
            continue
        valid += 1
        v = best_rank(search, q, kw)
        h = best_rank(hybrid_search, q, kw)
        vec_hits += v is not None
        hyb_hits += h is not None
        vec3 += v is not None and v <= 3
        hyb3 += h is not None and h <= 3
        print(f"{q[:56]:58} {str(v or '-'):>7} {str(h or '-'):>7}")

    print(f"\nValid questions: {valid}")
    print(f"Hit@3: vector {vec3}/{valid} | hybrid {hyb3}/{valid}")
    print(f"Hit@{K}: vector {vec_hits}/{valid} | hybrid {hyb_hits}/{valid}")

    if use_llm:
        from app.answer import answer
        negs = [q for q, kw in QUESTIONS if kw is None]
        ok = 0
        for q in negs:
            a = None
            for attempt in range(4):
                try:
                    a = answer(q)["answer"]
                    break
                except Exception as e:
                    print("  retry", attempt + 1, "-", str(e)[:60])
                    time.sleep(10 * (attempt + 1))
            if a is None:
                a = "ERROR (API unavailable)"
            refused = "could not find" in a.lower()
            ok += refused
            print(("OK   " if refused else "WRONG"), q, "->", a[:70].replace("\n", " "))
        print(f"\nUnanswerable handled correctly: {ok}/{len(negs)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()


