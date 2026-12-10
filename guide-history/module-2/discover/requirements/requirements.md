# Requirements: Module 2 - RAG over the handbook

## Goal
FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's training memory. The desk searches a vector index to find the handbook rules closest to the question by meaning, gives them to Gemini as context, and shows as sources only the rule IDs that the search actually found. A rule ID Gemini makes up (such as FIN-099) never appears as a source.

## Functional Requirements

### FR1: Split the handbook into indexed passages
**What:** Parse the Finance handbook into 12 rules, one passage per rule, each with its rule_id, title, text and full_content.

**How:** `split_into_rules(text)` in `build_index.py` uses the given `RULE_ID_PATTERN` regex to find headings like `### FIN-001 Meals`. Each rule's text runs from the end of its heading to the start of the next rule heading (or to the end of the handbook). Sections without a valid rule ID (like "How to claim") are skipped, not indexed. Leading and trailing whitespace is stripped from the text. The `full_content` field combines `rule_id`, `title` and `text` as `f"{rule_id} {title}\n\n{text}"` - this is what gets embedded.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, finding exactly 12 rules with valid IDs. `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` passes, confirming FIN-001 has title "Meals", its text contains "2,500", and doesn't contain "FIN-003" (proving it stops at the next rule).

---

### FR2: Search the handbook by meaning
**What:** Given a question, return the TOP_K (5) handbook passages closest to it by meaning, best match first, each with a score from 0 to 1.

**How:** `search(question)` in `handbook_search.py` uses the given `embed_question()` to turn the question into a vector, then queries the Chroma collection (opened by the given `open_collection()`) for the TOP_K nearest passages by cosine distance. Each passage dict includes `rule_id`, `title`, `text`, `source` (from metadata) and `score`, which is `max(0.0, min(1.0, 1 - cosine_distance))`. If the search finds nothing, return an empty list. Passages come back in the order Chroma returns them (best first).

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` passes with a fake embedder and index, confirming FIN-003 scores over 0.99 when it's the closest. `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` passes, confirming scores are descending, in [0, 1], and each passage has all required fields. The live test `test_live_the_meal_question_finds_fin_001` (run with `RUN_LIVE=1`) confirms "What is my meal limit?" finds FIN-001 in the top 3 results with the real index.

---

### FR3: Show only real rule IDs as sources
**What:** From the rule IDs Gemini names in its reply, keep only those the search actually found, in the order the reply first names them.

**How:** `found_rule_ids(reply, passages)` in `handbook_search.py` scans the reply with the given `RULE_ID` regex pattern (`[A-Z]+-\d{3}`), finds all matches, deduplicates them (each ID once, first occurrence wins), then filters to only IDs present in the `passages` list. This is plain Python with no AI call. A made-up ID like FIN-099 is never returned.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` passes, confirming "FIN-099 and FIN-001" with passages [FIN-001, FIN-003] returns only ["FIN-001"]. `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` passes, confirming that when Gemini's reply mentions FIN-099 (not in the search results), the handler's citations list excludes it.

---

## Guardrails

### G1: No invented sources
**Risk:** Gemini might cite a plausible-sounding rule ID that doesn't exist (such as FIN-099), misleading the finance team.

**Enforcement:** `found_rule_ids()` filters the reply's cited IDs to only those in the `passages` list from the search. The handler uses this filtered list to build `response["citations"]`, so only real rules appear as sources. Code enforces this; Gemini's prompt alone is not enough.

**Test:** `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` mocks a reply with "FIN-099" and confirms it's excluded from citations. Manual check: `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

---

### G2: Rules don't overlap
**Risk:** If a rule's text includes the next rule's heading and content, the index contains duplicated or wrong information.

**Enforcement:** `split_into_rules()` stops each rule's text at the next rule heading (found by `RULE_ID_PATTERN`), so no rule swallows another. Non-rule sections are skipped entirely.

**Test:** `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` confirms FIN-001's text doesn't contain "FIN-003", proving boundaries are correct.

---

### G3: Index built before search
**Risk:** Searching before building the index causes a confusing error.

**Enforcement:** The given `open_collection()` raises `FileNotFoundError` with a clear message ("The handbook index is missing. Please run: uv run build_index.py") if the index doesn't exist. `search()` doesn't catch this error, so the user sees it immediately.

**Test:** Manual check: running `uv run ask.py` before building the index shows the clear error. After `uv run build_index.py`, searches work.

---

## How Requirements Will Be Tested

**Unit tests (no key needed):** `uv run pytest tests/test_module2.py` runs 7 tests with a saved handbook, fake embedder and throwaway Chroma collection. All must pass except the live test (which is skipped).

**Build verification:** `uv run build_index.py` must end with "Rules indexed: 12", confirming the handbook splits correctly.

**Integration test 1 (real citation):** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in the reply, and the citations list shows only FIN-001 (or other rules the reply actually names).

**Integration test 2 (no fake citation):** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099, proving guardrail G1.

**Code quality:** `uv run check.py` passes every line (style, imports, type hints).

**Key safety:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing (no keys in staged files).
