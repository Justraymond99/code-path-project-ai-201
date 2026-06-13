from retrieve import retrieve

QUESTIONS = [
    "Are Professor Smith's CS101 finals curved?",
    "How does Professor Garcia curve CS301?",
    "Which professor gives the most useful feedback on coding assignments?",
    "How should students prepare for Professor Nguyen's CS240 exams?",
    "What is on Professor Garcia's CS301 midterm?",
]

for q in QUESTIONS:
    hits = retrieve(q, top_k=3)
    print("Q:", q)
    for h in hits:
        print(f"  [{h['source']}] d={h['distance']:.3f}")
        print(f"    {h['text'][:120]}...")
    print()
