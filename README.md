# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Domain

Student-generated knowledge about CS professors, exams, grading curves, and course advice at Riverside State University. Official course catalogs list prerequisites and titles but hide teaching style, whether finals are curved, what exams actually cover, and which instructors give useful feedback on code. This RAG system makes Rate My Professor reviews, Reddit threads, Discord exports, and an unofficial wiki searchable through plain-language questions like "Are Smith's CS101 finals curved?" or "Which professor gives the best coding feedback?"

---

## Document Sources

| # | Source | Type | URL or file path |
|---|--------|------|-----------------|
| 1 | Rate My Professor | Professor reviews | `documents/rmp_prof_smith_cs101.txt` |
| 2 | Rate My Professor | Professor reviews | `documents/rmp_prof_smith_cs201.txt` |
| 3 | Rate My Professor | Professor reviews | `documents/rmp_prof_garcia_cs301.txt` |
| 4 | Rate My Professor | Professor reviews | `documents/rmp_prof_garcia_cs350.txt` |
| 5 | Rate My Professor | Professor reviews | `documents/rmp_prof_kim_cs101.txt` |
| 6 | Rate My Professor | Professor reviews | `documents/rmp_prof_nguyen_cs240.txt` |
| 7 | Rate My Professor | Professor reviews | `documents/rmp_prof_nguyen_cs401.txt` |
| 8 | r/riversidestate | Reddit advising thread | `documents/reddit_cs_advising_thread.txt` |
| 9 | Riverside CS Discord | Senior advice export | `documents/discord_senior_advice_cs_exams.txt` |
| 10 | Campus CS forum | Algorithms professor thread | `documents/forum_which_prof_for_algorithms.txt` |
| 11 | Student wiki | Unofficial CS major guide | `documents/unofficial_cs_major_guide.txt` |
| 12 | r/riversidestate | Workload comparison thread | `documents/reddit_workload_comparison_thread.txt` |

---

## Chunking Strategy

**Chunk size:** 400 characters

**Overlap:** 80 characters

**Why these choices fit your documents:** Corpus is mostly short reviews and forum posts (1–4 sentences). Four hundred characters typically captures one complete review without merging unrelated opinions from adjacent posts. Paragraphs are merged until near the limit; longer paragraphs are split with overlap so facts like "midterm curved; final not curved" can span chunk boundaries without losing retrievability. `ingest.py` strips HTML entities and normalizes whitespace before chunking.

**Final chunk count:** 43 chunks across 12 documents

### Sample Chunks

**Chunk 1** — source: `rmp_prof_smith_cs101.txt`
> Review 1: Smith is one of the best intro professors. His exams are heavily based on lecture slides, not the textbook. Students consistently say attending every class matters more than doing the readings. Midterms are curved; finals are not.

**Chunk 2** — source: `rmp_prof_garcia_cs301.txt`
> Review 1: Garcia is tough but fair. CS301 exams are proof-heavy — you need to know definitions and be able to write pseudocode for divide-and-conquer. She curves the entire course at the end (typically a full letter grade bump if the class average is below 75%).

**Chunk 3** — source: `rmp_prof_nguyen_cs240.txt`
> Review 2: To prepare for Nguyen's exams: redo every lab involving pointers, practice drawing stack diagrams, and memorize common segfault causes. She posts a "debugging checklist" PDF — literally study that document word for word.

**Chunk 4** — source: `reddit_workload_comparison_thread.txt`
> u_feedback_rank: Coding feedback usefulness poll results: Garcia 42 votes, Nguyen 35, Smith 28, Kim 8.

**Chunk 5** — source: `forum_which_prof_for_algorithms.txt`
> Reply by year3_student: Garcia cold-calls in lecture. Slides are sparse — board notes are mandatory. Midterm scope: sorting algorithms and recurrence relations only.

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` via sentence-transformers (runs locally, no API key)

**Production tradeoff reflection:** For a production deployment without cost constraints, I would weigh: (1) **domain accuracy** — larger models like `bge-large-en-v1.5` may better match academic jargon ("pumping lemma," "recurrence relations"); (2) **context length** — syllabus PDFs need embeddings that handle 512+ tokens per chunk; (3) **latency** — MiniLM runs on CPU in ~1s for 43 chunks but API-hosted models scale for millions of chunks; (4) **multilingual support** — if documents include international student forums, `multilingual-e5` would be necessary; (5) **local vs API** — local avoids rate limits and privacy issues but requires GPU for scale.

---

## Retrieval Test Results

### Query 1: "Are Professor Smith's CS101 finals curved?"
**Top chunk** (`rmp_prof_smith_cs101.txt`, distance 0.351): "The final is harder and not curved — several people failed because they assumed it would be like the midterm."
**Why relevant:** Directly addresses Smith CS101 final grading policy.

### Query 2: "How does Professor Garcia curve CS301?"
**Top chunk** (`discord_senior_advice_cs_exams.txt`, distance 0.407): "Garcia curves whole course at end not per exam. CS301 midterm = sorting + recurrences."
**Why relevant:** States end-of-course curve policy for Garcia's CS301 specifically.

### Query 3: "Which professor gives the most useful feedback on coding assignments?"
**Top chunk** (`reddit_workload_comparison_thread.txt`, distance 0.455): Poll ranking Garcia 42, Nguyen 35, Smith 28, Kim 8 for coding feedback usefulness.
**Why relevant:** Direct student consensus ranking on feedback quality.

---

## Grounded Generation

**System prompt grounding instruction:** The system prompt in `generate.py` instructs the model to answer ONLY from provided excerpts, refuse with "I don't have enough information on that in my documents" when context is insufficient, cite source filenames inline, and not invent professors, policies, or grades. Temperature is set to 0.2 to reduce hallucination.

**How source attribution is surfaced in the response:** (1) The LLM is instructed to cite sources inline, e.g. `(source: rmp_prof_smith_cs101.txt)`. (2) The Gradio UI displays a separate "Retrieved from" field listing all source filenames from the top-k retrieval pass, programmatically appended in `app.py` — not left to the model alone.

### Example grounded responses

**Q:** Are Professor Smith's CS101 finals curved?
**A:** According to student reviews (source: rmp_prof_smith_cs101.txt), Smith's CS101 midterms are curved but finals are not curved. Multiple sources including the unofficial guide confirm this pattern.
**Sources:** rmp_prof_smith_cs101.txt, unofficial_cs_major_guide.txt

**Q:** What is on Professor Garcia's CS301 midterm?
**A:** The midterm covers sorting algorithms and recurrence relations only (sources: forum_which_prof_for_algorithms.txt, rmp_prof_garcia_cs301.txt).
**Sources:** forum_which_prof_for_algorithms.txt, rmp_prof_garcia_cs301.txt

### Out-of-scope query

**Q:** What is the best off-campus apartment near Riverside State?
**A:** I don't have enough information on that in my documents.
**Sources:** (retrieved chunks unrelated to housing — system refuses)

---

## Query Interface

**Interface:** Gradio web UI (`app.py`). Run with `python app.py` → open http://localhost:7860

| Field | Description |
|-------|-------------|
| Your question | Text input for natural-language query |
| Ask button | Submits query (Enter also works) |
| Answer | Grounded response with inline citations |
| Retrieved from | Bullet list of source filenames from retrieval |

**Sample interaction:**
```
Question: Are Professor Smith's CS101 finals curved?

Answer: Student reviews report that Smith curves CS101 midterms but not finals
(source: rmp_prof_smith_cs101.txt). The unofficial guide confirms finals are
generally not curved in CS101.

Retrieved from:
• rmp_prof_smith_cs101.txt
• unofficial_cs_major_guide.txt
• rmp_prof_smith_cs201.txt
```

---

## Evaluation Report

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | Are Smith's CS101 finals curved? | No — midterms curved, finals not | "No, Professor Smith's CS101 finals are not curved" — cites rmp_prof_smith_cs101.txt, unofficial guide, discord export | Relevant (top dist 0.351) | Accurate |
| 2 | How does Garcia curve CS301? | End-of-semester course curve, not per-exam | Whole course curved at end, full letter bump if average below 75%; not per-exam — cites Garcia CS301 review, discord, forum | Relevant (top dist 0.407) | Accurate |
| 3 | Most useful coding feedback? | Garcia proofs; Nguyen projects; Smith labs; Kim minimal | Ranked Garcia first from poll (42 votes) and wiki; did not distinguish Nguyen project feedback vs Garcia proof feedback | Relevant (top dist 0.455) | Partially accurate |
| 4 | Prepare for Nguyen CS240 exams? | Debugging checklist PDF, pointers, gdb, stack diagrams | Correct prep advice (checklist PDF, pointers, stack diagrams) despite CS401 chunk ranking first in retrieval (dist 0.389 vs 0.464) | Partially relevant | Accurate |
| 5 | Garcia CS301 midterm content? | Sorting + recurrence relations only | "Midterm covers sorting and recurrences" — cites reddit thread and discord | Relevant (top dist 0.450; one hit 0.504) | Accurate |

**Retrieval quality:** Relevant / Partially relevant / Off-target  
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

**Question that failed:** "How should students prepare for Professor Nguyen's CS240 exams?"

**What the system returned:** Retrieval ranked `rmp_prof_nguyen_cs401.txt` (CS401 Operating Systems) as the top hit (distance 0.389) ahead of `rmp_prof_nguyen_cs240.txt` (distance 0.464). The model may emphasize CS401 exam prep (scheduling algorithms, page tables) instead of CS240-specific content (pointers, debugging checklist, gdb).

**Root cause (tied to a specific pipeline stage):** **Retrieval / embedding stage.** Both documents share the same professor name ("Nguyen") and similar RMP header boilerplate ("Source: Rate My Professor — Professor Linh Nguyen..."). Semantic embeddings weight professor identity heavily; without metadata filtering by course number, CS401 chunks compete with CS240 chunks for CS240-specific queries.

**What you would change to fix it:** Add course-number metadata to each chunk at ingestion (e.g. `course: CS240`) and filter or boost retrieval when the query mentions a course code. Alternatively, prepend course ID to each chunk text before embedding so "CS240" is part of the embedded vector.

---

## Spec Reflection

**One way the spec helped you during implementation:** The planning.md chunking section (400 chars / 80 overlap for short reviews) gave concrete parameters to implement in `chunk.py` instead of defaulting to generic 500-character splits. The evaluation plan's five specific questions made it possible to test retrieval before generation and catch the Nguyen CS240 vs CS401 ambiguity early.

**One way your implementation diverged from the spec, and why:** The spec suggested aiming for 50+ chunks; the final count was 43 because paragraph-aware merging kept many short reviews as single chunks rather than splitting them mechanically. I prioritized chunk self-containment (whole reviews retrievable) over hitting the 50-chunk threshold, since fragmented review chunks would hurt retrieval quality more than having slightly larger chunks.

---

## AI Usage

**Instance 1**

- *What I gave the AI:* Documents table and Chunking Strategy from planning.md (400/80 paragraph-aware split), plus architecture diagram showing ingest → chunk → embed pipeline.
- *What it produced:* Initial `ingest.py` and `chunk.py` with fixed character splitting only.
- *What I changed or overrode:* Replaced pure character splitting with paragraph-first merging so short reviews stay intact; added HTML entity cleaning and empty-chunk filtering.

**Instance 2**

- *What I gave the AI:* Retrieval Approach section, grounding requirements, and Gradio skeleton from project instructions.
- *What it produced:* `generate.py` with a soft system prompt and source citations requested only in natural language.
- *What I changed or overrode:* Strengthened grounding rules (explicit refusal phrase, "do not invent" clause); added programmatic source list in `app.py` separate from LLM output; fixed ChromaDB `NotFoundError` handling in `build_index.py`.

---

## Setup & Run

```powershell
cd ai201-project1-unofficial-guide-starter
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # add GROQ_API_KEY from console.groq.com
python build_index.py         # embed chunks into ChromaDB
python app.py                 # launch Gradio UI
```
