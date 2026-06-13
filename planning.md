# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

Student-generated knowledge about CS professors, exams, grading curves, and course advice at Riverside State University. Official course catalogs list titles and prerequisites but hide teaching style, whether finals are curved, what exams actually cover, and which instructors give useful feedback. This system makes Reddit threads, Discord exports, Rate My Professor reviews, and unofficial wiki guides searchable in plain language.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Rate My Professor | Smith CS101 reviews | `documents/rmp_prof_smith_cs101.txt` |
| 2 | Rate My Professor | Smith CS201 reviews | `documents/rmp_prof_smith_cs201.txt` |
| 3 | Rate My Professor | Garcia CS301 reviews | `documents/rmp_prof_garcia_cs301.txt` |
| 4 | Rate My Professor | Garcia CS350 reviews | `documents/rmp_prof_garcia_cs350.txt` |
| 5 | Rate My Professor | Kim CS101 reviews | `documents/rmp_prof_kim_cs101.txt` |
| 6 | Rate My Professor | Nguyen CS240 reviews | `documents/rmp_prof_nguyen_cs240.txt` |
| 7 | Rate My Professor | Nguyen CS401 reviews | `documents/rmp_prof_nguyen_cs401.txt` |
| 8 | Reddit r/riversidestate | CS advising thread | `documents/reddit_cs_advising_thread.txt` |
| 9 | CS Discord export | Senior exam advice | `documents/discord_senior_advice_cs_exams.txt` |
| 10 | Campus CS forum | Garcia vs Patel algorithms | `documents/forum_which_prof_for_algorithms.txt` |
| 11 | Student wiki | Unofficial CS major guide | `documents/unofficial_cs_major_guide.txt` |
| 12 | Reddit r/riversidestate | Workload / curving comparison | `documents/reddit_workload_comparison_thread.txt` |

---

## Chunking Strategy

**Chunk size:** 400 characters

**Overlap:** 80 characters

**Reasoning:** Documents are mostly short reviews and forum posts (1–4 sentences per block). A 400-character chunk usually captures one complete review or forum reply without merging unrelated opinions. Overlap of 80 characters helps when a key fact spans a paragraph boundary (e.g., "midterm curved" in one sentence and "final not curved" in the next). Paragraphs are merged until they approach 400 chars; longer paragraphs are split with overlap. HTML/boilerplate is stripped in ingest before chunking.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via sentence-transformers (local, no API key)

**Top-k:** 5 chunks per query

**Production tradeoff reflection:** For production I would weigh: (1) accuracy on academic jargon and professor names — larger models like `bge-large` or API embeddings may better match "recurrence relations" to "big-O proofs"; (2) context length — long syllabus PDFs need models that embed 512+ tokens; (3) latency and cost — MiniLM runs on CPU for free; hosted APIs scale better but add per-query cost; (4) multilingual support — if documents include international student forums, multilingual embeddings (e.g. `multilingual-e5`) would matter. Too few chunks (k=2) risks missing the right review; too many (k=10+) dilutes context with loosely related professors.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | Are Professor Smith's CS101 finals curved? | No — midterms are curved but finals are not curved in CS101. |
| 2 | How does Professor Garcia curve CS301? | End-of-semester course curve (often full letter grade bump if average below ~75%), not a separate midterm curve. |
| 3 | Which professor gives the most useful feedback on coding assignments? | Garcia (detailed homework/proof feedback), Nguyen (major project feedback), Smith (lab feedback); Kim gives minimal rubric-only feedback. |
| 4 | How should students prepare for Professor Nguyen's CS240 exams? | Study debugging checklist PDF, pointer/malloc practice, gdb/valgrind from lecture demos, stack diagrams. |
| 5 | What is on Professor Garcia's CS301 midterm? | Sorting algorithms and recurrence relations only. |

---

## Anticipated Challenges

1. **Professor name ambiguity:** Multiple professors and courses in one corpus — a query about "CS101" might retrieve Kim or Smith sections. Mitigation: source metadata and top-k=5 to surface both; grounding prompt requires citing sources.

2. **Chunk boundary splits on curving policies:** "Midterm curved; final not" often spans one review — overlap helps but a bad split could return only half the policy. Risk for Smith CS101 curving questions.

3. **Noisy forum formatting:** Reddit usernames and thread headers add tokens that don't help retrieval. Cleaning strips HTML but keeps usernames; may slightly skew embeddings.

---

## Architecture

```mermaid
flowchart LR
    A[documents/*.txt] --> B[ingest.py clean]
    B --> C[chunk.py 400/80]
    C --> D[build_index.py]
    D --> E[all-MiniLM-L6-v2]
    E --> F[ChromaDB]
    G[User query] --> H[retrieve.py top-k=5]
    F --> H
    H --> I[generate.py Groq llama-3.3-70b]
    I --> J[app.py Gradio UI]
```

| Stage | Tool |
|-------|------|
| Document ingestion | `ingest.py` — load `.txt`, regex clean |
| Chunking | `chunk.py` — paragraph-aware 400/80 split |
| Embedding + vector store | `sentence-transformers` + `ChromaDB` |
| Retrieval | `retrieve.py` — cosine similarity, top-k=5 |
| Generation | `groq` — `llama-3.3-70b-versatile` |

---

## AI Tool Plan

**Milestone 3 — Ingestion and chunking:**
- Input: Documents table, Chunking Strategy section, architecture diagram
- Expected output: `ingest.py` and `chunk.py` matching 400/80 paragraph-aware splitting
- Verify: run `python chunk.py`, inspect 5 chunks for completeness and no HTML

**Milestone 4 — Embedding and retrieval:**
- Input: Retrieval Approach section, embedding model name, ChromaDB requirement
- Expected output: `build_index.py`, `retrieve.py` with source metadata
- Verify: run 3 evaluation queries, check distance < 0.5 on top hits

**Milestone 5 — Generation and interface:**
- Input: grounding rules, source attribution requirement, Gradio skeleton
- Expected output: `generate.py`, `query.py`, `app.py`
- Verify: out-of-scope question returns refusal; answers cite source filenames
