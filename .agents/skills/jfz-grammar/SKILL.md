---
name: jfz-grammar
description: >-
  Create or update concise JFZ per-lesson grammar references and exercise patterns from Grammar and Q&A sections. Use for full lesson runs or grammar-only requests; never derive patterns from Lesson Quiz.
---

## Grammar-summary workflow

Apply this workflow for full lessons and direct grammar-summary requests. For site access, follow the navigation guidance in `jfz-process` without expanding the scope of a grammar-only request.

For each requested lettered or numbered lesson:

1. Confirm the course and lesson from the overview or current URL.
2. Inspect `Grammar` and `Q&A` when present. Use these sections for grammar explanations, examples, and exercise patterns.
3. For a grammar-only request, use the lesson overview to locate those sections and skip the other sections. In a full lesson run, the vocabulary workflow can still inspect its own instructional sources. Never use the Lesson Quiz to derive grammar notes or exercise patterns.
4. If the overview lists neither `Grammar` nor `Q&A`, create a short grammar file recording that the lesson has no material in scope and no grammar exercise patterns.
5. Within Grammar and Q&A, capture the taught rules, structures, distinctions, examples, and recurring exercise formats. Observe interactive exercises without answering, submitting, or changing lesson progress.
6. Create or update one Markdown file per lesson at `grammars/jfz<course-number>-lesson-<lesson-id>.md`.

Keep each file brief but complete. For every grammar unit, include its use, structure, essential nuance, and one or two concrete examples from the lesson. End with `Exercise patterns`: describe each recurring prompt format and include one concrete example drawn only from Grammar or Q&A. Do not generate a full exercise set or invent additional questions. If those sections contain no exercises, say so instead of borrowing material from the Lesson Quiz.

Follow the global complete-kana rule in `AGENTS.md`. Preserve the lesson's meaning and avoid introducing uncertain kanji.
