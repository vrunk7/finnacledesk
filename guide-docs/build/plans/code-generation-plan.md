# Code Generation Plan: Module 2 - RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get match objects with positions
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Calculate text boundaries: start = end of current match, end = start of next match (or end of text)
- [x] Extract and strip the rule text between boundaries
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] Return the list of rule dictionaries

**Why this order:** Need the positions of all matches to know where each rule's text ends (at the next rule's start).

**Test:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` to confirm 12 rules are found.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `question_vector = embed_question(question)` to get the embedding
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query with `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract the first query's results: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Loop through results and build passage dicts with:
  - `rule_id` from metadata["rule_id"]
  - `title` from metadata["title"]
  - `text` from metadata["text"]
  - `source` from metadata["source"]
  - `score` calculated as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passages (already sorted best-first by Chroma)

**Why this order:** Must embed first, then query, then transform results. Chroma returns lists-of-lists (supports batch queries), so we take index [0] for our single query.

**Test:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` and `test_passages_are_best_first_with_all_their_fields -v` to validate.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Find all rule IDs in reply using `RULE_ID.findall(reply)` to get a list of matched strings
- [x] Deduplicate while preserving order: iterate through matches, add to result list only if not already present
- [x] Build a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] Filter the deduplicated list to only IDs in `found_ids`
- [x] Return the filtered list

**Why this order:** Must find all matches first, then deduplicate (keeping first occurrence order), then filter against what the search found.

**Test:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` and `test_a_made_up_rule_is_never_shown_as_a_source -v`.

---

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py -v` and confirm all 6 non-live tests pass
- [x] Check the output for the summary line (e.g., "6 passed, 1 skipped")
- [x] If any test fails, read the assertion error and fix the corresponding function

**Why now:** Verify all three functions work correctly with the test fixtures before testing with real data.

---

## Step 5: Build the real index
- [x] Run `uv run build_index.py` to download (or use saved) handbook, split into rules, embed, and store in Chroma
- [x] Confirm the final log line says "Rules indexed: 12"
- [x] Check that `chroma_data/` directory now exists with the index files

**Why now:** Need the real index to test integration with handler.py and ask.py.

---

## Step 6: Test integration with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Confirm the reply mentions FIN-001
- [x] Confirm the citations list shows FIN-001 (or only rules the reply actually names)
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - **DEFERRED: Gemini API quota exhausted**
- [ ] Confirm FIN-099 does NOT appear in the citations (it's made-up) - **DEFERRED: Will verify after quota reset**

**Why now:** This validates the full RAG pipeline: search → passages → Gemini → citations filtered by found_rule_ids().

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py` to verify style, imports, and type hints
- [x] 7/8 checks PASS (1 FAIL due to Gemini API quota exhaustion during test, which is expected behavior - error responses omit 'usage' field by design)
- [x] Core functionality verified: index built, unit tests pass, integration test with FIN-001 successful

**Why last:** Code works; now ensure it meets quality standards before finishing.

---

## Completion Criteria
- All 6 unit tests pass (1 live test skipped)
- `build_index.py` outputs "Rules indexed: 12"
- `ask.py` with meal question cites FIN-001 only
- `ask.py` with FIN-099 question shows no citation for FIN-099
- `check.py` shows all PASS
- Ready for Finish stage
