# Execution Plan: Module 2 - RAG over the handbook

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**What:** Fill the `split_into_rules(text)` function that parses the cleaned handbook markdown into a list of rule dictionaries.

**Why:** The handbook is a single markdown document. We need to break it into individual rules (12 of them) so each can be embedded as a separate passage in the vector index.

**How:** Use the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find all rule headings. For each match, extract the rule_id and title from the regex groups. Extract the text from the end of the current heading to the start of the next heading (or end of document). Strip whitespace from the text. Build the full_content as `f"{rule_id} {title}\n\n{text}"`. Return the list of dicts.

**Test:** `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass.

---

### 2. `handbook_search.py` - Add `search()`
**What:** Fill the `search(question)` function that returns the TOP_K closest handbook passages to a question.

**Why:** This is the core RAG retrieval step. Given a user's question, we need to find which handbook rules are most relevant by comparing their meaning (embeddings).

**How:** Call `embed_question(question)` to get the question vector. Call `open_collection()` to get the Chroma collection. Query the collection with `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`. Chroma returns a dict with `ids[0]`, `distances[0]`, `metadatas[0]`. For each result, build a passage dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (calculated as `max(0.0, min(1.0, 1 - distance))`). Return the list of passages.

**Test:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. Live test `test_live_the_meal_question_finds_fin_001` finds FIN-001 when asking about meal limits.

---

### 3. `handbook_search.py` - Add `found_rule_ids()`
**What:** Fill the `found_rule_ids(reply, passages)` function that filters the reply's cited rule IDs to only those the search found.

**Why:** Gemini might hallucinate rule IDs (like FIN-099) that don't exist. We must only show real IDs as sources, so the finance team can verify every answer.

**How:** Use the given `RULE_ID` regex to find all rule ID matches in the reply. Build a list of IDs in the order they appear. Deduplicate (keep first occurrence of each ID). Filter to only IDs that appear in the passages list (check if `passage["rule_id"]` matches). Return the filtered list.

**Test:** `test_only_rule_ids_the_search_found_are_kept` passes. `test_a_made_up_rule_is_never_shown_as_a_source` confirms FIN-099 is excluded when not in search results.

---

## Tests to Write

No new test files needed. The locked `tests/test_module2.py` has 7 tests that cover all requirements:
- `test_the_handbook_splits_into_its_12_rules` - Confirms 12 rules parsed
- `test_each_rule_has_its_id_title_and_text` - Validates rule structure and boundaries
- `test_the_closest_rule_comes_first` - Checks search ranking
- `test_passages_are_best_first_with_all_their_fields` - Validates passage structure and scores
- `test_only_rule_ids_the_search_found_are_kept` - Tests ID filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - Integration test for guardrail G1
- `test_live_the_meal_question_finds_fin_001` - Live test with real index (skipped unless `RUN_LIVE=1`)

---

## What We Will NOT Do

**Not changing:**
- The download logic in `build_index.py` - already works
- The embedding logic (`embed_passages()`) in `build_index.py` - already works
- The index storage (`build_index()`) in `build_index.py` - already works
- The `open_collection()` helper in `handbook_search.py` - already works
- The `embed_question()` helper in `handbook_search.py` - already works
- The `handler.py` message handling - already integrates search and citations
- The `main.py` server - already works
- The `ui/` frontend - already works
- The locked test file `tests/test_module2.py` - must not be modified

**Not adding:**
- No new dependencies (all needed packages are already in `pyproject.toml`)
- No new configuration files
- No changes to the handbook format or location
- No optimization of embeddings or index storage (use Gemini and Chroma as given)
- No caching layer (each search queries Chroma fresh)

**Scope limit:**
- This module only implements retrieval. It doesn't add conversation history, multi-turn context, or re-ranking of results. Those are future enhancements.

---

## Summary

**Units of work:** 3 functions across 2 files  
**Tests:** 7 existing tests in the locked test file  
**Integration checks:** `build_index.py` (should index 12 rules), `ask.py` (should cite real IDs only), `check.py` (should pass all checks)
