---
name: jfz-process
description: >-
  Orchestrate the standalone Process start/start process commands for an open Japanese From Zero Safari lesson, navigate its instructional sections, coordinate the vocabulary, kanji and grammar skills, validate outputs and report results. Also use its navigation guidance for scoped requests without triggering a full run.
---

# Lesson processing

## Full-lesson workflow

For the operative commands defined in root `AGENTS.md`, run the full workflow for the lesson currently open in Safari:

1. Confirm the course/lesson from the overview or visible URL. Inspect relevant instructional sections, including word tables under Hiragana and Katakana. Follow the website navigation playbook below.
2. Apply `jfz-vocabulary` to select, annotate, prioritize, deconstruct and validate vocabulary. Apply `jfz-grammar` to the Grammar and Q&A sections.
3. Vocabulary and grammar extraction may run concurrently or share a single source-reading pass, as available. Inspect independent data and plan kanji updates in parallel when practical; do not make competing navigation actions against the same Safari tab. Save the validated vocabulary TSV before invoking the kanji generator; use the lesson grammar summary for grammar-kanji priority.
4. Apply `jfz-kanji` to evaluate each selected word against the existing contextual meanings for every constituent kanji, even when its reading is already represented. Update `kanji/context/meanings.tsv` before generation, respecting the five-entry cap and replacement rule. Create missing cards and update earlier ones in their original lessons, preserving stable identifiers and applying grammar-kanji priority. Verify the resulting examples and include changed earlier notes in the import. This happens at lesson processing time regardless of Anki progress.
5. Verify the vocabulary and kanji TSVs and the grammar Markdown file. Prepare and deliver two temporary combined TSVs in the repository root for the user's manual import, one for vocabulary and one for kanji. Include new cards and any earlier-card updates in the corresponding TSV. Keep individual lesson files. Copy the lesson's new or updated kanji SVGs from `kanji/assets/` into the user's Anki `collection.media` folder. Report exclusions. Delete temporary imports, commit and push only when asked.

For a direct single-task request, follow only the relevant extraction/generation workflow(s), and use this skill's navigation and reporting guidance as needed. Do not treat reading this skill as authorization to run all three tasks. Skip Lesson Quiz and kana-only drills during a full lesson run; only inspect them if explicitly requested for a separate authorized task.

## JFZ website navigation playbook

Start with a fresh full accessibility state for the user's already-open, authenticated Safari session and confirm the current course/lesson URL before acting. Use Computer Use.

Observed URL structure:

- Lesson overview: `https://www.fromzero.com/courses/jfz1/A`
- Instructional section 1: `https://www.fromzero.com/courses/jfz1/A/1`
- Instructional section 2: `https://www.fromzero.com/courses/jfz1/A/2`
- Quiz section: `https://www.fromzero.com/courses/jfz1/A/3`

Generalize the course and lesson identifiers when moving to later material. Prefer visible overview buttons and previous/next lesson links. If direct navigation is necessary, use only a URL derived from the confirmed current JFZ structure; do not guess unrelated routes.

The lesson overview exposes numbered section buttons in the accessibility tree. For vocabulary extraction, expand `Hiragana` and `Katakana` and inspect their subsections for words, rather than skipping the whole group. Include vocabulary pages such as `Everyday Katakana`; skip character-only charts, writing drills, and `Lesson Quiz`. Inspect the other relevant instructional sections as usual. For grammar-only requests, follow the narrower Grammar/Q&A scope in `jfz-grammar`. On an instructional page, a single full accessibility read may include headings, explanatory prose, example tables, Japanese text, translations, and bottom navigation even when not all content is visible onscreen. Extract from that tree before scrolling.

For long pages, Safari may report a partial accessibility range such as `showing 0-118 of 323 items`, and scrolling may change the scrollbar without changing the returned text range. When this occurs:

- Scroll Safari's outer page `scroll area`, not an embedded YouTube/video scroll area or the HTML-content node.
- Fetch fresh state after scrolling; never reuse old indices.
- Use `End` or a screenshot only to establish whether content remains below; do not repeatedly scroll when the tree is static.
- Follow the page's bottom navigation link to the next instructional section when it is exposed.
- Do not play embedded videos or audio merely to search for vocabulary; prefer the lesson's written examples and translations unless the user explicitly requests audiovisual extraction.

Do not change the JFZ Version Selector for extraction. Normalize the user's Progressive display when exporting, as required by `AGENTS.md` and `jfz-vocabulary`.

When reading JFZ examples, keep the exact lesson form and translation in extraction notes. Do not treat standalone sounds, pronunciation-table syllables, YouTube titles, company names, footer text, or navigation labels as vocabulary merely because they appear in the accessibility tree. Apply `jfz-vocabulary` to decide which entries and spellings belong in the export.

## Reporting

After each run, tell the user:

- Which lesson and sections were inspected.
- How many vocabulary notes were selected.
- Which file was created or updated.
- That the TSV is ready for the user's import. If Anki work was explicitly requested, state whether Anki was changed and how many notes were added, updated, or skipped.
- On the first handoff after the workflow is resumed, or when requested, include the concise manual Anki import steps and the exact TSV path.
- Any questionable exclusions or priority judgments worth reviewing.
- Any limitation encountered, especially incomplete page access, hidden quiz content, ambiguous spellings, import mapping issues, or missing audio.
