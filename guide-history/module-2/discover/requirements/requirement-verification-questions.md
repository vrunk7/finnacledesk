# Requirements Verification Questions: Module 2

## Question 1: Where does each rule's text end?
When extracting a rule's text from the handbook, the text should run:

A. From the end of its heading to the next rule heading, or to the end of the handbook  
B. From the end of its heading to any next heading (including non-rule sections)  
C. From the end of its heading to a blank line  
D. Other (please describe)

**Recommended:** A - From the end of its heading to the next rule heading, or to the end of the handbook.

**Reasoning:** This ensures each rule gets its own paragraph without swallowing the next rule, as the task states: "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one."

[Answer]: A

---

## Question 2: What about a section with no valid rule ID?
If the handbook has a section heading like "## How to claim" that doesn't match the RULE_ID_PATTERN, should it:

A. Be included as a rule with no ID  
B. Be skipped (not indexed)  
C. Raise an error  
D. Other (please describe)

**Recommended:** B - Skip it.

**Reasoning:** Only headings matching `### **[A-Z]+-\d{3} Title**` are rules. Non-rule sections like "How to claim" are instructions, not numbered rules to index.

[Answer]: B

---

## Question 3: How is Chroma's distance turned into a score?
The score should be calculated as:

A. 1 - cosine_distance  
B. 1 - cosine_distance, kept between 0 and 1  
C. cosine_distance directly  
D. Other (please describe)

**Recommended:** B - 1 minus the cosine distance, kept between 0 and 1.

**Reasoning:** The task explicitly states: "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Use `max(0.0, min(1.0, 1 - distance))` for safety.

[Answer]: B

---

## Question 4: What if the reply names the same rule ID twice?
When extracting rule IDs from the reply, if "FIN-001" appears multiple times, should the returned list:

A. Contain FIN-001 once, in the order it first appears  
B. Contain FIN-001 for every occurrence  
C. Contain only unique IDs, sorted alphabetically  
D. Other (please describe)

**Recommended:** A - Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

**Reasoning:** The docstring says "in the order the reply first names them", implying deduplication by first appearance. Citations list each source once.

[Answer]: A

---

## Question 5: Should rule IDs match case-sensitively?
When finding rule IDs in the reply, the matching should be:

A. Case-sensitive, exact match as the given RULE_ID pattern does  
B. Case-insensitive  
C. Fuzzy match (allow minor typos)  
D. Other (please describe)

**Recommended:** A - Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does.

**Reasoning:** The pattern `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` is already defined and matches uppercase letters. Gemini will use the correct case from the passages.

[Answer]: A

---

## Question 6: What if the search finds nothing, or the index is empty?
If the search returns no results, `search()` should:

A. Return an empty list  
B. Raise an exception  
C. Return a default passage  
D. Other (please describe)

**Recommended:** A - Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

**Reasoning:** The handler checks `if passages:` so it handles empty lists gracefully. The existing `open_collection()` already handles the missing index case.

[Answer]: B


---

## Assumptions

1. **Chroma query format**: The `collection.query()` method accepts `query_embeddings` as a list of one vector, `n_results=TOP_K`, and returns a dict with keys `ids`, `distances`, `metadatas`, `documents` - each a list of lists (one list per query). This is the standard ChromaDB 0.4+ API.

2. **Embedding dimensions match**: The embeddings from `embed_question()` have the same dimensions as those stored in the collection (Gemini embedding-2 uses 768 dimensions). No dimension mismatch handling is needed.

3. **Handler integration works**: The existing `handler.py` correctly calls `search()` and `found_rule_ids()`, passes the results to Gemini, and formats citations. We only implement the three functions as specified.

4. **Test validity**: The locked tests in `test_module2.py` correctly represent the expected behavior. If a test passes, the function is correct.

5. **Handbook format stability**: The handbook structure (headings with `### **RULE-ID Title**` or `### RULE-ID Title` after cleaning) remains stable. The `RULE_ID_PATTERN` in `build_index.py` will match all rule headings.

6. **No concurrency needed**: The search is called once per message, synchronously. No thread-safety or async handling is required.

7. **In what order should passages come back**: Best first, in the order Chroma returns them (Chroma sorts by distance ascending, so closest = best).
