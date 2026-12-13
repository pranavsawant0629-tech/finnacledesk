# Requirements Verification Questions - Module 2

## Question 1: Handling malformed headings
When parsing the handbook, what should happen if a rule heading doesn't match the RULE_ID_PATTERN?

A. Skip it silently and continue to the next heading  
B. Log a warning but continue processing  
C. Raise an error and stop processing  
D. Other (please describe)

**Recommended:** A - Skip it silently and continue to the next heading  
**Reason:** The pattern is designed to match rule headings like "### **FIN-001 Meals**". Non-matching headings (like "## Expense rules") are section headers, not rules. We should process only what matches.

[Answer]:A - Skip it silently and continue to the next heading


## Question 2: Empty rule text
If a rule heading is found but has no text before the next heading (empty rule), what should we do?

A. Include it with empty text field  
B. Skip it entirely  
C. Log a warning and include it with empty text  
D. Other (please describe)

**Recommended:** A - Include it with empty text field  
**Reason:** The function should faithfully represent the handbook structure. If a rule exists but has no text, that's valid data. The tests count 12 rules, so we need to include all matched headings.

[Answer]:A - Include it with empty text field


## Question 3: Score clamping for negative distances
Chroma can sometimes return negative cosine distances due to floating point precision. How should we handle this?

A. Use `max(0.0, 1 - distance)` to clamp the score between 0 and 1  
B. Raise an error if distance is negative  
C. Use absolute value: `1 - abs(distance)`  
D. Other (please describe)

**Recommended:** A - Use `max(0.0, 1 - distance)` to clamp the score between 0 and 1  
**Reason:** The rules say "score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Clamping handles edge cases gracefully without breaking the search.

[Answer]:A - Use `max(0.0, 1 - distance)` to clamp the score between 0 and 1


## Question 4: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times, should we include it multiple times?

A. Include each ID only once, at its first occurrence  
B. Include each ID every time it appears  
C. Count occurrences and sort by frequency  
D. Other (please describe)

**Recommended:** A - Include each ID only once, at its first occurrence  
**Reason:** The docstring says "in the order the reply first names them." This means we track first mention only. Citations should list each source once, not repeat them.

[Answer]:A - Include each ID only once, at its first occurrence


## Question 5: Case sensitivity for rule IDs in reply
When matching rule IDs in the reply text, should we be case-sensitive?

A. Yes, match exactly as written (FIN-001, not fin-001)  
B. No, match case-insensitively  
C. Convert reply to uppercase before matching  
D. Other (please describe)

**Recommended:** A - Yes, match exactly as written (FIN-001, not fin-001)  
**Reason:** The RULE_ID pattern matches uppercase letters: `[A-Z]+-\d{3}`. Gemini will cite rules as "FIN-001" (not "fin-001") because that's how they appear in the context. Case-sensitive matching is correct.

[Answer]:A - Yes, match exactly as written (FIN-001, not fin-001)


## Question 6: Handling passages without scores
If Chroma's query returns a passage but the distance is missing or None, what should we do?

A. Assign a default score of 0.0  
B. Skip that passage  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - Assign a default score of 0.0  
**Reason:** This is a defensive edge case. If Chroma doesn't return a distance, we should still include the passage but mark it as the worst possible match (score 0.0).

[Answer]:A - Assign a default score of 0.0


## Assumptions

1. **Handbook structure:** The handbook has a consistent structure where rule headings follow the pattern `### **RULE-ID Title**` and rule text runs until the next heading (any level).

2. **Clean markdown input:** `split_into_rules()` receives text already cleaned by `clean_markdown()`, so we don't need to handle Google Docs artifacts like escaped dots or bold markers.

3. **Chroma query format:** `collection.query(query_embeddings=[vector], n_results=TOP_K)` returns a dict with keys "ids", "distances", "metadatas", "documents", each containing a list (one per query, containing a list per result).

4. **Distance metric:** Chroma is configured with `{"hnsw:space": "cosine"}`, so distances are cosine distances in range [0, 2]. Score = 1 - distance maps to [1, -1], clamped to [0, 1].

5. **Passage metadata fields:** Each passage in Chroma has metadata with keys: "rule_id", "title", "text", "source". We copy these plus add "score" when returning search results.

6. **Rule ID format in reply:** Gemini cites rules using the standard format "FIN-001" or mentions them in natural language like "Per FIN-001" or "See FIN-003 for details."

7. **No duplicate rule IDs:** The handbook has unique rule IDs. Each rule ID appears exactly once as a heading.
