"""Run evaluation questions and print retrieval + generation results."""
from build_index import build_index
from query import ask

EVAL_QUESTIONS = [
    {
        "question": "Are Professor Smith's CS101 finals curved?",
        "expected": "No — students report midterms are curved but finals are not curved in CS101.",
    },
    {
        "question": "How does Professor Garcia curve CS301?",
        "expected": "End-of-semester course curve (often a full letter grade bump if class average below ~75%), not per-exam midterm curve.",
    },
    {
        "question": "Which professor gives the most useful feedback on coding assignments?",
        "expected": "Garcia for homework proofs; Nguyen for major projects; Smith for labs; Kim gives minimal rubric-only feedback.",
    },
    {
        "question": "How should students prepare for Professor Nguyen's CS240 exams?",
        "expected": "Study debugging checklist PDF, practice pointers/malloc, gdb/valgrind from lecture, stack diagrams.",
    },
    {
        "question": "What is on Professor Garcia's CS301 midterm?",
        "expected": "Sorting algorithms and recurrence relations only.",
    },
]


def main():
    build_index()
    for i, item in enumerate(EVAL_QUESTIONS, 1):
        print("=" * 70)
        print(f"Q{i}: {item['question']}")
        print(f"Expected: {item['expected']}")
        result = ask(item["question"])
        print(f"Answer: {result['answer']}")
        print(f"Sources: {result['sources']}")
        for j, c in enumerate(result["chunks"][:3], 1):
            print(f"  Chunk {j} [{c['source']}] dist={c['distance']:.3f}: {c['text'][:120]}...")
        print()


if __name__ == "__main__":
    main()
